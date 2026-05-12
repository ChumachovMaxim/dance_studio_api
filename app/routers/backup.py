"""Роутер резервного копирования БД (pg_dump / psql)."""
import asyncio
import gzip
import io
import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse

from app.core.config import settings
from app.core.security import require_roles

router = APIRouter(prefix="/api/backup", tags=["Backup"])

BACKUP_DIR = Path(os.environ.get("BACKUP_DIR", "/app/backups"))
BACKUP_DIR.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_MB = 500

_BACKUP_NAME_RE = re.compile(r'^dance_studio_[\w]+\.sql\.gz$')

# SET-параметры которые появились в PG17+ и не поддерживаются PG16
_PG17_PARAMS = {"transaction_timeout", "idle_in_transaction_session_timeout"}


def _parse_db_url(url: str) -> dict:
    clean = url.replace("+asyncpg", "")
    p = urlparse(clean)
    return {
        "host":     p.hostname or "localhost",
        "port":     str(p.port or 5432),
        "user":     p.username or "postgres",
        "password": p.password or "",
        "dbname":   p.path.lstrip("/"),
    }


def _pg_env(params: dict) -> dict:
    env = os.environ.copy()
    env["PGPASSWORD"] = params["password"]
    return env


def _find_bin(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    for prefix in ("/usr/bin", "/usr/local/bin",
                   "/usr/lib/postgresql/16/bin", "/usr/lib/postgresql/15/bin"):
        p = Path(prefix) / name
        if p.exists():
            return str(p)
    raise FileNotFoundError(
        f"\'{name}\' не найден. Установите postgresql-client в контейнере."
    )


def _filter_sql(sql_bytes: bytes) -> bytes:
    """Убирает SET-параметры которых нет в текущей версии PostgreSQL."""
    lines = sql_bytes.decode(errors="replace").splitlines(keepends=True)
    result = []
    for line in lines:
        low = line.strip().lower()
        if low.startswith("set "):
            param = low[4:].split("=")[0].strip().strip('"').strip("'")
            if param in _PG17_PARAMS:
                continue
        result.append(line)
    return "".join(result).encode("utf-8")


# ── Создать и скачать дамп ────────────────────────────────────────────────────


@router.get("/download", summary="Создать и скачать дамп БД (.sql.gz)")
async def download_backup(current_user=Depends(require_roles("admin", "director"))):
    try:
        pg_dump = _find_bin("pg_dump")
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))

    params = _parse_db_url(settings.DATABASE_URL)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"dance_studio_{timestamp}.sql.gz"

    cmd = [
        pg_dump,
        "-h", params["host"], "-p", params["port"],
        "-U", params["user"], "-d", params["dbname"],
        "--no-password", "--format=plain",
        "--encoding=UTF8", "--no-owner", "--no-acl",
        "--clean", "--if-exists",
    ]
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=_pg_env(params),
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=120)
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="pg_dump timed out")

    if proc.returncode != 0:
        err = stderr.decode(errors="replace")[:500]
        raise HTTPException(status_code=500, detail="pg_dump error: " + err)

    sql_clean = _filter_sql(stdout)
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=6) as gz:
        gz.write(sql_clean)
    compressed = buf.getvalue()
    (BACKUP_DIR / filename).write_bytes(compressed)

    return StreamingResponse(
        io.BytesIO(compressed),
        media_type="application/gzip",
        headers={
            "Content-Disposition": 'attachment; filename="' + filename + '"',
            "Content-Length": str(len(compressed)),
        },
    )


@router.get("/list", summary="Список бэкапов на сервере")
async def list_backups(current_user=Depends(require_roles("admin", "director"))):
    files = sorted(BACKUP_DIR.glob("*.sql.gz"), reverse=True)
    return [
        {
            "name":    f.name,
            "size_kb": round(f.stat().st_size / 1024, 1),
            "created": datetime.fromtimestamp(f.stat().st_mtime).strftime("%d.%m.%Y %H:%M:%S"),
        }
        for f in files
    ]


@router.get("/download/{name}", summary="Скачать сохранённый бэкап")
async def download_saved(name: str, current_user=Depends(require_roles("admin", "director"))):
    if not _BACKUP_NAME_RE.match(name):
        raise HTTPException(status_code=400, detail="Недопустимое имя файла")
    path = BACKUP_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Бэкап не найден")
    data = path.read_bytes()
    return StreamingResponse(
        io.BytesIO(data), media_type="application/gzip",
        headers={
            "Content-Disposition": 'attachment; filename="' + name + '"',
            "Content-Length": str(len(data)),
        },
    )


@router.delete("/{name}", summary="Удалить бэкап с сервера")
async def delete_backup(name: str, current_user=Depends(require_roles("admin", "director"))):
    if not _BACKUP_NAME_RE.match(name):
        raise HTTPException(status_code=400, detail="Недопустимое имя файла")
    path = BACKUP_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Бэкап не найден")
    path.unlink()
    return {"detail": name + " удалён"}


@router.post("/restore", summary="Восстановить БД из дампа (.sql или .sql.gz)")
async def restore_backup(
    file: UploadFile = File(...),
    current_user=Depends(require_roles("admin", "director")),
):
    try:
        psql_bin = _find_bin("psql")
    except FileNotFoundError as e:
        raise HTTPException(status_code=500, detail=str(e))

    fname = file.filename or ""
    if not (fname.endswith(".sql") or fname.endswith(".sql.gz")):
        raise HTTPException(status_code=400, detail="Только .sql и .sql.gz файлы")

    content = await file.read()
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Файл > " + str(MAX_UPLOAD_MB) + " МБ")

    if fname.endswith(".gz"):
        try:
            sql_bytes = gzip.decompress(content)
        except Exception as e:
            raise HTTPException(status_code=400, detail="Ошибка распаковки: " + str(e))
    else:
        sql_bytes = content

    preview = sql_bytes[:300].decode(errors="replace").lower()
    if not any(kw in preview for kw in ("--", "set ", "create ", "insert ", "copy ", "pg_dump")):
        raise HTTPException(status_code=400, detail="Файл не похож на SQL-дамп PostgreSQL")

    # Фильтруем PG17+ параметры
    sql_bytes = _filter_sql(sql_bytes)

    params = _parse_db_url(settings.DATABASE_URL)

    # Сохраняем загруженный файл
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved_name = "dance_studio_" + ts + "_uploaded.sql.gz"
    (BACKUP_DIR / saved_name).write_bytes(gzip.compress(sql_bytes, compresslevel=6))

    # Завершаем активные соединения чтобы DROP TABLE не завис
    dbname = params["dbname"]
    terminate_sql = (
        "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
        "WHERE datname = '" + dbname + "' AND pid <> pg_backend_pid();"
    )
    term_cmd = [
        psql_bin,
        "-h", params["host"], "-p", params["port"],
        "-U", params["user"], "-d", params["dbname"],
        "--no-password", "-c", terminate_sql,
    ]
    try:
        tp = await asyncio.create_subprocess_exec(
            *term_cmd,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            env=_pg_env(params),
        )
        await asyncio.wait_for(tp.communicate(), timeout=10)
    except Exception:
        pass  # не критично

    # Восстанавливаем — ON_ERROR_STOP=0 чтобы не падать на DROP IF NOT EXISTS
    cmd = [
        psql_bin,
        "-h", params["host"], "-p", params["port"],
        "-U", params["user"], "-d", params["dbname"],
        "--no-password",
        "-v", "ON_ERROR_STOP=0",
    ]
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=_pg_env(params),
        )
        stdout, stderr = await asyncio.wait_for(
            proc.communicate(input=sql_bytes), timeout=300
        )
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="psql timed out (>300s)")

    err_text = stderr.decode(errors="replace")
    # Считаем критическими только ошибки которые не связаны с уже существующими/отсутствующими объектами
    critical = [
        ln for ln in err_text.splitlines()
        if "error:" in ln.lower()
        and "does not exist" not in ln.lower()
        and "already exists" not in ln.lower()
        and "unrecognized configuration" not in ln.lower()
    ]
    if critical:
        raise HTTPException(
            status_code=500,
            detail="psql error: " + "\n".join(critical[:5])
        )

    return {
        "detail":   "База данных успешно восстановлена",
        "file":     fname,
        "size_kb":  round(len(sql_bytes) / 1024, 1),
        "saved_as": saved_name,
    }
