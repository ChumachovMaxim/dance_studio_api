// ═══════════════════════════════════════════════════════════════════════════
//  DASHBOARD.JS  —  Dance Studio SPA
// ═══════════════════════════════════════════════════════════════════════════

if (!getToken()) window.location.href = '/';

// ── Init ─────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', async () => {
  const role  = getRole();
  const login = localStorage.getItem('login') || 'User #' + getUserId();

  document.getElementById('sidebar-role').textContent  = roleLabel(role);
  document.getElementById('sidebar-login').textContent = login;
  document.getElementById('sidebar-uid').textContent   = 'ID: ' + getUserId();
  document.getElementById('avatar').textContent        = (login[0] || '?').toUpperCase();

  buildNav(role);

  try {
    const me = await apiFetch('/api/auth/me');
    if (me) {
      localStorage.setItem('login', me.login);
      document.getElementById('sidebar-login').textContent = me.login;
      document.getElementById('avatar').textContent = me.login[0].toUpperCase();
    }
  } catch(_) {}

  const hash = location.hash.replace('#','') || defaultSection(role);
  navigate(hash);
});

function roleLabel(r) {
  return { student:'Ученик', teacher:'Преподаватель', admin:'Администратор', director:'Директор' }[r] || r;
}
function defaultSection(role) {
  return { student:'student-schedule', teacher:'teacher-schedule', admin:'admin-students', director:'director-revenue' }[role] || 'public-schedule';
}

// ── Navigation ────────────────────────────────────────────────────────────────
const NAV = {
  student: [
    { id:'student-schedule',     icon:'calendar', label:'Моё расписание',    sub:'Записанные занятия' },
    { id:'student-subscription', icon:'ticket',   label:'Абонемент',         sub:'Остаток и история' },
    { id:'student-visits',       icon:'check',    label:'Посещения',         sub:'История визитов' },
    { id:'public-schedule',      icon:'globe',    label:'Все занятия',       sub:'Записаться' },
  ],
  teacher: [
    { id:'teacher-schedule',     icon:'calendar', label:'Моё расписание',    sub:'Список занятий' },
    { id:'teacher-attendance',   icon:'users',    label:'Посещаемость',      sub:'Отметить учеников' },
  ],
  admin: [
    { id:'admin-students',       icon:'check',    label:'Ученики',           sub:'Список и управление' },
    { id:'admin-teachers',       icon:'star',     label:'Преподаватели',     sub:'Список и управление' },
    { id:'admin-users',          icon:'users',    label:'Пользователи',      sub:'Все аккаунты' },
    { id:'admin-schedules',      icon:'calendar', label:'Расписание',        sub:'Управление занятиями' },
    { id:'admin-studios',        icon:'building', label:'Залы',              sub:'Управление залами' },
    { id:'admin-sub-types',      icon:'tag',      label:'Типы абонементов',  sub:'Справочник' },
    { id:'admin-sell',           icon:'cart',     label:'Продать абонемент', sub:'Оформление продажи' },
    { id:'admin-discounts',      icon:'percent',  label:'Скидки',            sub:'Акции и скидки' },
    { id:'admin-backup',         icon:'download', label:'Резервные копии',   sub:'Бэкап и восстановление' },
  ],
  director: [
    { id:'director-revenue',     icon:'chart',    label:'Выручка',           sub:'Финансы' },
    { id:'director-hall-load',   icon:'bar',      label:'Загруженность',     sub:'Залы по часам' },
    { id:'director-teachers',    icon:'star',     label:'Тренеры',           sub:'Эффективность' },
    { id:'director-retention',   icon:'refresh',  label:'Retention',         sub:'Удержание клиентов' },
    { id:'director-export',      icon:'download', label:'Экспорт',           sub:'JSON / CSV' },
  ],
};

const ICONS = {
  calendar: '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z"/>',
  ticket:   '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z"/>',
  check:    '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"/>',
  globe:    '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 104 0 2 2 0 012-2h1.064M15 20.488V18a2 2 0 012-2h3.064"/>',
  users:    '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z"/>',
  building: '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4"/>',
  tag:      '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"/>',
  cart:     '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z"/>',
  percent:  '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 7h.01M17 17h.01M7 17L17 7M7 7a2 2 0 100 4 2 2 0 000-4zm10 10a2 2 0 100 4 2 2 0 000-4z"/>',
  chart:    '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"/>',
  bar:      '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 8v8m-4-5v5m-4-2v2m-2 4h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/>',
  star:     '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z"/>',
  refresh:  '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"/>',
  download: '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"/>',
};

function icon(name, size='w-4 h-4') {
  return `<svg class="${size}" fill="none" stroke="currentColor" viewBox="0 0 24 24">${ICONS[name]||''}</svg>`;
}

function buildNav(role) {
  const nav = document.getElementById('sidebar-nav');
  const items = NAV[role] || [];
  nav.innerHTML = items.map(item => `
    <a href="#${item.id}" onclick="navigate('${item.id}')" id="nav-${item.id}" class="sidebar-link">
      ${icon(item.icon)}
      <div style="min-width:0;">
        <div style="font-size:14px;font-weight:500;line-height:1.3;">${item.label}</div>
        <div style="font-size:11px;color:#4b5563;line-height:1.2;margin-top:1px;">${item.sub||''}</div>
      </div>
    </a>`).join('');
}

function navigate(section) {
  location.hash = section;
  document.querySelectorAll('.sidebar-link').forEach(el => el.classList.remove('active'));
  const link = document.getElementById('nav-' + section);
  if (link) link.classList.add('active');
  const renderer = SECTIONS[section];
  if (renderer) renderer();
  else setContent(`<div class="card" style="color:#6b7280;">Раздел не найден: ${section}</div>`);
}

// ── Modal ─────────────────────────────────────────────────────────────────────
function openModal(title, bodyHtml) {
  document.getElementById('modal-title').textContent = title;
  document.getElementById('modal-body').innerHTML = bodyHtml;
  document.getElementById('modal-overlay').classList.remove('hidden');
}
function closeModal(e) {
  if (!e || e.target === document.getElementById('modal-overlay'))
    document.getElementById('modal-overlay').classList.add('hidden');
}

// ── Content helpers ───────────────────────────────────────────────────────────
function setContent(html) {
  const c = document.getElementById('content');
  c.innerHTML = html;
  c.classList.remove('fade-in');
  void c.offsetWidth;
  c.classList.add('fade-in');
}
function setTitle(t, sub='') {
  document.getElementById('page-title').textContent = t;
  document.getElementById('page-sub').textContent = sub;
}

function loading() {
  setContent(`
    <div style="display:flex;align-items:center;justify-content:center;height:200px;color:#4b5563;gap:12px;">
      <svg style="width:20px;height:20px;animation:spin 1s linear infinite;" fill="none" viewBox="0 0 24 24">
        <style>@keyframes spin{to{transform:rotate(360deg)}}</style>
        <circle style="opacity:.25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
        <path style="opacity:.75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"/>
      </svg>
      <span style="font-size:15px;">Загрузка...</span>
    </div>`);
}

function emptyState(msg, emoji='📭') {
  return `<tr><td colspan="99">
    <div class="empty-state">
      <div style="font-size:40px;margin-bottom:12px;">${emoji}</div>
      <p>${msg}</p>
    </div>
  </td></tr>`;
}

function errCard(msg) {
  return `<div class="card" style="border-color:rgba(239,68,68,.3);color:#fca5a5;">
    <div style="display:flex;align-items:center;gap:10px;">
      <span style="font-size:20px;">⚠️</span>
      <span>${msg}</span>
    </div>
  </div>`;
}

function statCard(label, value, sub, color='brand') {
  const accents = {
    brand:  { top:'linear-gradient(90deg,#7c3aed,#a78bfa)', val:'#a78bfa' },
    green:  { top:'linear-gradient(90deg,#16a34a,#4ade80)', val:'#4ade80' },
    yellow: { top:'linear-gradient(90deg,#ca8a04,#fde047)', val:'#fde047' },
    red:    { top:'linear-gradient(90deg,#dc2626,#fca5a5)', val:'#fca5a5' },
  };
  const a = accents[color] || accents.brand;
  return `
    <div class="stat-card ${color}">
      <div style="font-size:12px;font-weight:600;letter-spacing:.05em;text-transform:uppercase;color:#6b7280;margin-bottom:10px;">${label}</div>
      <div style="font-size:32px;font-weight:800;color:${a.val};line-height:1;letter-spacing:-.02em;">${value}</div>
      ${sub ? `<div style="font-size:12px;color:#4b5563;margin-top:8px;">${sub}</div>` : ''}
    </div>`;
}

function pageHeader(title, sub, btnHtml='') {
  return `
    <div class="section-header">
      <div>
        <div class="section-title">${title}</div>
        ${sub ? `<div class="section-sub">${sub}</div>` : ''}
      </div>
      <div style="display:flex;gap:10px;align-items:center;">${btnHtml}</div>
    </div>`;
}

// ═══════════════════════════════════════════════════════════════════════════
//  STUDENT
// ═══════════════════════════════════════════════════════════════════════════

async function renderStudentSchedule() {
  setTitle('Моё расписание', 'Занятия, на которые вы записаны');
  loading();
  try {
    const [enrollments, allSchedules] = await Promise.all([
      apiFetch('/api/student/schedule'),
      apiFetch('/api/public/schedules'),
    ]);
    const schedMap = {};
    (allSchedules||[]).forEach(s => schedMap[s.id] = s);

    const active = (enrollments||[]).filter(e => e.status === 'active').length;

    const rows = (enrollments||[]).map(e => {
      const s = schedMap[e.schedule_id] || {};
      return `<tr>
        <td class="td-primary">${s.dance_style||'—'}</td>
        <td>${dayRu(s.day_of_week)}</td>
        <td>${s.time_slot ? s.time_slot.slice(0,5) : '—'}</td>
        <td>${s.location||'—'}</td>
        <td>${fmtDate(e.enrollment_date)}</td>
        <td>${badge(e.status)}</td>
        <td>${e.status==='active'
          ? `<button onclick="cancelEnrollment(${e.id})" class="btn-danger btn-sm">Отменить</button>`
          : ''}</td>
      </tr>`;
    }).join('') || emptyState('Вы пока не записаны ни на одно занятие', '📅');

    setContent(`
      ${pageHeader('Моё расписание', `Активных записей: ${active}`,
        `<button onclick="navigate('public-schedule')" class="btn-primary">${icon('calendar')} Записаться</button>`)}
      <div class="table-wrap">
        <table>
          <thead><tr>
            <th>Стиль</th><th>День</th><th>Время</th><th>Зал</th>
            <th>Дата записи</th><th>Статус</th><th></th>
          </tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

async function cancelEnrollment(id) {
  if (!confirm('Отменить запись на занятие?')) return;
  try {
    await apiFetch(`/api/student/enroll/${id}`, { method:'DELETE' });
    showToast('Запись отменена');
    renderStudentSchedule();
  } catch(e) { showToast(e.message, false); }
}

async function renderStudentSubscription() {
  setTitle('Абонемент', 'Ваши абонементы и остаток занятий');
  loading();
  try {
    const subs = await apiFetch('/api/student/subscriptions');
    const active = (subs||[]).find(s => s.status === 'active');

    let topCards = '';
    if (active) {
      const left = active.classes_left === null ? '∞' : active.classes_left;
      topCards = `<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-bottom:32px;">
        ${statCard('Осталось занятий', left, 'по активному абонементу', 'brand')}
        ${statCard('Действует до', fmtDate(active.end_date), 'дата окончания', 'green')}
        ${statCard('Оплачено', active.price_paid + ' ₽', 'стоимость абонемента', 'yellow')}
      </div>`;
    }

    const rows = (subs||[]).map(s => `<tr>
      <td class="td-primary">${s.id}</td>
      <td>${s.subscription_type_id}</td>
      <td style="font-size:18px;font-weight:700;color:#a78bfa;">${s.classes_left === null ? '∞' : s.classes_left}</td>
      <td>${fmtDate(s.start_date)}</td>
      <td>${fmtDate(s.end_date)}</td>
      <td>${badge(s.status)}</td>
      <td style="color:#fff;font-weight:600;">${s.price_paid} ₽</td>
    </tr>`).join('') || emptyState('Абонементов нет. Обратитесь к администратору.', '🎫');

    setContent(`
      ${pageHeader('Мои абонементы', '')}
      ${topCards}
      <div class="table-wrap">
        <table>
          <thead><tr><th>ID</th><th>Тип</th><th>Осталось</th><th>Начало</th><th>Конец</th><th>Статус</th><th>Цена</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

async function renderStudentVisits() {
  setTitle('История посещений', 'Все ваши визиты на занятия');
  loading();
  try {
    const visits = await apiFetch('/api/student/visits');
    const total   = (visits||[]).length;
    const present = (visits||[]).filter(v => v.status === 'present').length;
    const absent  = (visits||[]).filter(v => v.status === 'absent').length;

    const rows = (visits||[]).map(v => `<tr>
      <td class="td-primary">${fmtDate(v.visit_date)}</td>
      <td>${v.schedule_id}</td>
      <td>${visitBadge(v.status)}</td>
      <td>${v.subscription_id || '—'}</td>
    </tr>`).join('') || emptyState('Посещений пока нет', '📋');

    setContent(`
      ${pageHeader('История посещений', '')}
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin-bottom:32px;">
        ${statCard('Всего визитов', total, '', 'brand')}
        ${statCard('Присутствовал', present, `${total ? Math.round(present/total*100) : 0}% посещаемость`, 'green')}
        ${statCard('Пропустил', absent, 'занятий', 'red')}
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Дата</th><th>Занятие ID</th><th>Статус</th><th>Абонемент</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

function visitBadge(s) {
  const cfg = {
    present: { cls:'badge-active',   label:'Присутствовал' },
    absent:  { cls:'badge-blocked',  label:'Отсутствовал' },
    late:    { cls:'badge-expired',  label:'Опоздал' },
  };
  const c = cfg[s] || { cls:'badge-canceled', label: s };
  return `<span class="badge ${c.cls}">${c.label}</span>`;
}

async function renderPublicSchedule() {
  setTitle('Расписание занятий', 'Все доступные занятия студии');
  loading();
  try {
    const schedules = await apiFetch('/api/public/schedules');
    const role = getRole();

    const rows = (schedules||[]).map(s => {
      const pct = s.max_capacity ? Math.min(100, Math.round((s.enrolled_count||0)/s.max_capacity*100)) : 0;
      const full = (s.enrolled_count||0) >= s.max_capacity;
      const barColor = pct >= 80 ? '#ef4444' : pct >= 50 ? '#eab308' : '#22c55e';
      return `<tr>
        <td class="td-primary">${s.dance_style}</td>
        <td>${dayRu(s.day_of_week)}</td>
        <td style="font-weight:600;color:#a78bfa;">${s.time_slot ? s.time_slot.slice(0,5) : '—'}</td>
        <td>${s.location||'—'}</td>
        <td>
          <div style="display:flex;align-items:center;gap:10px;">
            <div class="progress-track" style="width:80px;flex-shrink:0;">
              <div class="progress-fill" style="width:${pct}%;background:${barColor};"></div>
            </div>
            <span style="font-size:12px;color:#6b7280;white-space:nowrap;">${s.enrolled_count||0} / ${s.max_capacity}</span>
          </div>
        </td>
        ${role==='student' ? `<td>
          <button onclick="enrollInClass(${s.id})" class="btn-primary btn-sm" ${full?'disabled':''}>
            ${full ? 'Мест нет' : 'Записаться'}
          </button>
        </td>` : '<td></td>'}
      </tr>`;
    }).join('') || emptyState('Занятий нет', '📅');

    setContent(`
      ${pageHeader('Расписание занятий', `Всего занятий: ${(schedules||[]).length}`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Стиль</th><th>День</th><th>Время</th><th>Зал</th><th>Заполненность</th><th></th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

async function enrollInClass(scheduleId) {
  try {
    await apiFetch('/api/student/enroll', { method:'POST', body: JSON.stringify({ schedule_id: scheduleId }) });
    showToast('Вы записаны на занятие!');
    renderPublicSchedule();
  } catch(e) { showToast(e.message, false); }
}

function dayRu(d) {
  return { Monday:'Понедельник', Tuesday:'Вторник', Wednesday:'Среда',
           Thursday:'Четверг', Friday:'Пятница', Saturday:'Суббота', Sunday:'Воскресенье' }[d] || d || '—';
}

// ═══════════════════════════════════════════════════════════════════════════
//  TEACHER
// ═══════════════════════════════════════════════════════════════════════════

async function renderTeacherSchedule() {
  setTitle('Моё расписание', 'Занятия, которые вы ведёте');
  loading();
  try {
    const schedules = await apiFetch('/api/teacher/schedule');
    const rows = (schedules||[]).map(s => `<tr>
      <td class="td-primary">${s.dance_style}</td>
      <td>${dayRu(s.day_of_week)}</td>
      <td style="font-weight:600;color:#a78bfa;">${s.time_slot ? s.time_slot.slice(0,5) : '—'}</td>
      <td>${s.location||'—'}</td>
      <td style="color:#fff;">${s.max_capacity}</td>
      <td>
        <button onclick="openAttendanceModal(${s.id}, '${s.dance_style} — ${dayRu(s.day_of_week)}')"
          class="btn-primary btn-sm">${icon('check')} Отметить</button>
      </td>
    </tr>`).join('') || emptyState('Занятий нет', '📅');

    setContent(`
      ${pageHeader('Моё расписание', `Занятий: ${(schedules||[]).length}`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Стиль</th><th>День</th><th>Время</th><th>Зал</th><th>Макс.</th><th></th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

async function openAttendanceModal(scheduleId, title) {
  let students = [];
  try { students = await apiFetch(`/api/teacher/schedule/${scheduleId}/students`); }
  catch(e) { showToast(e.message, false); return; }

  const today = new Date().toISOString().split('T')[0];
  const rows = (students||[]).map(e => `
    <div style="display:flex;align-items:center;justify-content:space-between;
      padding:14px 0;border-bottom:1px solid rgba(255,255,255,.06);" class="last:border-0">
      <span style="font-size:14px;color:#d1d5db;">Ученик #${e.student_id}</span>
      <div style="display:flex;gap:8px;">
        <button onclick="markOne(${scheduleId},${e.student_id},'${today}','present',this)"
          class="btn-primary btn-sm">✓ Присутствует</button>
        <button onclick="markOne(${scheduleId},${e.student_id},'${today}','absent',this)"
          class="btn-secondary btn-sm">✗ Отсутствует</button>
        <button onclick="markOne(${scheduleId},${e.student_id},'${today}','late',this)"
          class="btn-secondary btn-sm">⏱ Опоздал</button>
      </div>
    </div>`).join('') || '<p style="color:#6b7280;font-size:14px;padding:16px 0;">Нет записанных учеников</p>';

  openModal(`Посещаемость — ${title}`, `
    <div style="margin-bottom:20px;">
      <label class="label">Дата занятия</label>
      <input type="date" id="att-date" value="${today}" class="input"/>
    </div>
    <div style="max-height:320px;overflow-y:auto;">${rows}</div>
    <p style="font-size:12px;color:#4b5563;margin-top:16px;">Нажмите кнопку напротив каждого ученика.</p>`);
}

async function markOne(scheduleId, studentId, date, status, btn) {
  const dateVal = document.getElementById('att-date')?.value || date;
  try {
    await apiFetch('/api/teacher/attendance', {
      method:'POST',
      body: JSON.stringify({ schedule_id:scheduleId, student_id:studentId, visit_date:dateVal, status })
    });
    showToast('Отмечено: ' + status);
    btn.closest('div[style*="display:flex"]').querySelectorAll('button').forEach(b => {
      b.disabled = true; b.style.opacity = '.4';
    });
  } catch(e) { showToast(e.message, false); }
}

async function renderTeacherAttendance() {
  setTitle('Отметить посещаемость', 'Выберите занятие и дату');
  loading();
  try {
    const schedules = await apiFetch('/api/teacher/schedule');
    if (!schedules || schedules.length === 0) {
      setContent('<div class="card" style="color:#6b7280;">У вас нет занятий в расписании.</div>');
      return;
    }
    const options = schedules.map(s =>
      `<option value="${s.id}">${dayRu(s.day_of_week)} ${s.time_slot ? s.time_slot.slice(0,5) : ''} — ${s.dance_style}</option>`
    ).join('');
    const today = new Date().toISOString().split('T')[0];

    setContent(`
      ${pageHeader('Отметить посещаемость', '')}
      <div class="card" style="max-width:520px;margin-bottom:24px;">
        <div style="margin-bottom:18px;">
          <label class="label">Занятие</label>
          <select id="att-schedule" class="input">${options}</select>
        </div>
        <div style="margin-bottom:24px;">
          <label class="label">Дата</label>
          <input type="date" id="att-date-main" value="${today}" class="input"/>
        </div>
        <button onclick="loadAttendanceList()" class="btn-primary">
          ${icon('users')} Загрузить список учеников
        </button>
      </div>
      <div id="att-list"></div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

async function loadAttendanceList() {
  const scheduleId = document.getElementById('att-schedule').value;
  const date = document.getElementById('att-date-main').value;
  const container = document.getElementById('att-list');
  container.innerHTML = '<div style="color:#6b7280;font-size:14px;">Загрузка...</div>';
  try {
    const students = await apiFetch(`/api/teacher/schedule/${scheduleId}/students`);
    if (!students || students.length === 0) {
      container.innerHTML = '<div class="card" style="color:#6b7280;">Нет записанных учеников.</div>';
      return;
    }
    const rows = students.map(e => `
      <div style="display:flex;align-items:center;justify-content:space-between;
        padding:16px 0;border-bottom:1px solid rgba(255,255,255,.06);" id="row-${e.student_id}">
        <span style="font-size:14px;color:#d1d5db;font-weight:500;">Ученик #${e.student_id}</span>
        <div style="display:flex;gap:8px;">
          <button onclick="markAttRow(${scheduleId},${e.student_id},'${date}','present')"
            class="btn-primary btn-sm">✓ Присутствует</button>
          <button onclick="markAttRow(${scheduleId},${e.student_id},'${date}','absent')"
            class="btn-secondary btn-sm">✗ Отсутствует</button>
          <button onclick="markAttRow(${scheduleId},${e.student_id},'${date}','late')"
            class="btn-secondary btn-sm">⏱ Опоздал</button>
        </div>
      </div>`).join('');
    container.innerHTML = `<div class="card"><h3 style="font-weight:600;margin-bottom:4px;">Список учеников</h3>
      <p style="font-size:13px;color:#4b5563;margin-bottom:16px;">${students.length} чел. записано</p>${rows}</div>`;
  } catch(e) { container.innerHTML = errCard(e.message); }
}

async function markAttRow(scheduleId, studentId, date, status) {
  try {
    await apiFetch('/api/teacher/attendance', {
      method:'POST',
      body: JSON.stringify({ schedule_id:scheduleId, student_id:studentId, visit_date:date, status })
    });
    showToast('Отмечено: ' + status);
    const row = document.getElementById(`row-${studentId}`);
    if (row) {
      row.querySelectorAll('button').forEach(b => { b.disabled=true; b.style.opacity='.4'; });
      const labels = { present:'✓ Присутствует', absent:'✗ Отсутствует', late:'⏱ Опоздал' };
      row.innerHTML += `<span style="font-size:12px;color:#4ade80;margin-left:8px;">${labels[status]}</span>`;
    }
  } catch(e) { showToast(e.message, false); }
}

// ═══════════════════════════════════════════════════════════════════════════
//  ADMIN — УЧЕНИКИ
// ═══════════════════════════════════════════════════════════════════════════

async function renderAdminStudents() {
  setTitle('Ученики', 'Управление профилями учеников');
  loading();
  try {
    const students = await apiFetch('/api/admin/students');
    const rows = (students||[]).map(s => `<tr>
      <td style="color:#6b7280;font-size:13px;">#${s.id}</td>
      <td class="td-primary">${s.last_name} ${s.first_name}</td>
      <td>${s.email}</td>
      <td>${s.phone||'—'}</td>
      <td>${fmtDate(s.birth_date)}</td>
      <td>
        <div style="display:flex;gap:8px;">
          <button onclick='openEditStudent(${JSON.stringify(s).replace(/'/g,"&#39;")})' class="btn-secondary btn-sm">Изменить</button>
          <button onclick="deleteStudent(${s.id},'${s.last_name} ${s.first_name}')" class="btn-danger btn-sm">Удалить</button>
        </div>
      </td>
    </tr>`).join('') || emptyState('Учеников нет', '🧑‍🎓');

    setContent(`
      ${pageHeader('Ученики', `Всего: ${(students||[]).length}`,
        `<button onclick="openCreateStudent()" class="btn-primary">${icon('users')} Добавить ученика</button>`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>ID</th><th>ФИО</th><th>Email</th><th>Телефон</th><th>Дата рождения</th><th></th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

function studentFormHtml(s={}) {
  return `<div style="display:flex;flex-direction:column;gap:14px;">
    ${s.id ? '' : `
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
      <div><label class="label">Логин</label><input name="login" type="text" class="input" required/></div>
      <div><label class="label">Пароль</label><input name="password" type="password" class="input" placeholder="Минимум 6 символов" required/></div>
    </div>`}
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
      <div><label class="label">Имя</label><input name="first_name" type="text" class="input" value="${s.first_name||''}" required/></div>
      <div><label class="label">Фамилия</label><input name="last_name" type="text" class="input" value="${s.last_name||''}" required/></div>
    </div>
    <div><label class="label">Email</label><input name="email" type="email" class="input" value="${s.email||''}" required/></div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
      <div><label class="label">Телефон</label><input name="phone" type="text" class="input" value="${s.phone||''}"/></div>
      <div><label class="label">Дата рождения</label><input name="birth_date" type="date" class="input" value="${s.birth_date||''}"/></div>
    </div>
  </div>`;
}

function openCreateStudent() {
  openModal('Новый ученик', `<form id="stud-form" onsubmit="submitStudent(event)">
    ${studentFormHtml()}
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Создать</button>
    </div></form>`);
}

function openEditStudent(s) {
  openModal(`Редактировать: ${s.last_name} ${s.first_name}`,
    `<form id="stud-form" onsubmit="submitStudent(event,${s.id})">
    ${studentFormHtml(s)}
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Сохранить</button>
    </div></form>`);
}

async function submitStudent(e, id) {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  // Убираем пустые поля
  Object.keys(body).forEach(k => { if (body[k] === '') delete body[k]; });
  try {
    if (id) await apiFetch(`/api/admin/students/${id}`, {method:'PUT', body:JSON.stringify(body)});
    else     await apiFetch('/api/admin/students',       {method:'POST',body:JSON.stringify(body)});
    showToast(id ? 'Профиль обновлён' : 'Ученик создан');
    closeModal(); renderAdminStudents();
  } catch(e) { showToast(e.message, false); }
}

async function deleteStudent(id, name) {
  if (!confirm(`Удалить ученика "${name}"?\nЭто также удалит его аккаунт, записи и посещения.`)) return;
  try {
    await apiFetch(`/api/admin/students/${id}`, {method:'DELETE'});
    showToast('Ученик удалён');
    renderAdminStudents();
  } catch(e) { showToast(e.message, false); }
}

// ═══════════════════════════════════════════════════════════════════════════
//  ADMIN — ПРЕПОДАВАТЕЛИ
// ═══════════════════════════════════════════════════════════════════════════

async function renderAdminTeachers() {
  setTitle('Преподаватели', 'Управление профилями преподавателей');
  loading();
  try {
    const teachers = await apiFetch('/api/admin/teachers');
    const rows = (teachers||[]).map(t => `<tr>
      <td style="color:#6b7280;font-size:13px;">#${t.id}</td>
      <td class="td-primary">${t.last_name} ${t.first_name}</td>
      <td>${t.specialization}</td>
      <td>${t.experience_years} лет</td>
      <td style="max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${t.bio||'—'}</td>
      <td>
        <div style="display:flex;gap:8px;">
          <button onclick='openEditTeacher(${JSON.stringify(t).replace(/'/g,"&#39;")})' class="btn-secondary btn-sm">Изменить</button>
          <button onclick="deleteTeacher(${t.id},'${t.last_name} ${t.first_name}')" class="btn-danger btn-sm">Удалить</button>
        </div>
      </td>
    </tr>`).join('') || emptyState('Преподавателей нет', '👨‍🏫');

    setContent(`
      ${pageHeader('Преподаватели', `Всего: ${(teachers||[]).length}`,
        `<button onclick="openCreateTeacher()" class="btn-primary">${icon('star')} Добавить преподавателя</button>`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>ID</th><th>ФИО</th><th>Специализация</th><th>Опыт</th><th>О себе</th><th></th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

function teacherFormHtml(t={}) {
  return `<div style="display:flex;flex-direction:column;gap:14px;">
    ${t.id ? '' : `
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
      <div><label class="label">Логин</label><input name="login" type="text" class="input" required/></div>
      <div><label class="label">Пароль</label><input name="password" type="password" class="input" placeholder="Минимум 6 символов" required/></div>
    </div>`}
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
      <div><label class="label">Имя</label><input name="first_name" type="text" class="input" value="${t.first_name||''}" required/></div>
      <div><label class="label">Фамилия</label><input name="last_name" type="text" class="input" value="${t.last_name||''}" required/></div>
    </div>
    <div><label class="label">Специализация</label><input name="specialization" type="text" class="input" value="${t.specialization||''}" placeholder="Сальса, Хип-хоп..." required/></div>
    <div><label class="label">Опыт (лет)</label><input name="experience_years" type="number" min="0" class="input" value="${t.experience_years||0}"/></div>
    <div><label class="label">О себе</label><textarea name="bio" class="input" style="height:80px;resize:none;">${t.bio||''}</textarea></div>
  </div>`;
}

function openCreateTeacher() {
  openModal('Новый преподаватель', `<form id="teach-form" onsubmit="submitTeacher(event)">
    ${teacherFormHtml()}
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Создать</button>
    </div></form>`);
}

function openEditTeacher(t) {
  openModal(`Редактировать: ${t.last_name} ${t.first_name}`,
    `<form id="teach-form" onsubmit="submitTeacher(event,${t.id})">
    ${teacherFormHtml(t)}
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Сохранить</button>
    </div></form>`);
}

async function submitTeacher(e, id) {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  Object.keys(body).forEach(k => { if (body[k] === '') delete body[k]; });
  if (body.experience_years) body.experience_years = parseInt(body.experience_years);
  try {
    if (id) await apiFetch(`/api/admin/teachers/${id}`, {method:'PUT', body:JSON.stringify(body)});
    else     await apiFetch('/api/admin/teachers',       {method:'POST',body:JSON.stringify(body)});
    showToast(id ? 'Профиль обновлён' : 'Преподаватель создан');
    closeModal(); renderAdminTeachers();
  } catch(e) { showToast(e.message, false); }
}

async function deleteTeacher(id, name) {
  if (!confirm(`Удалить преподавателя "${name}"?\nЭто также удалит его аккаунт.`)) return;
  try {
    await apiFetch(`/api/admin/teachers/${id}`, {method:'DELETE'});
    showToast('Преподаватель удалён');
    renderAdminTeachers();
  } catch(e) { showToast(e.message, false); }
}

// ═══════════════════════════════════════════════════════════════════════════
//  ADMIN — ПОЛЬЗОВАТЕЛИ (обновлённая версия с CRUD)
// ═══════════════════════════════════════════════════════════════════════════

async function renderAdminSchedules() {
  setTitle('Расписание', 'Управление занятиями студии');
  loading();
  try {
    const schedules = await apiFetch('/api/admin/schedules');
    const rows = (schedules||[]).map(s => `<tr>
      <td class="td-primary">${s.dance_style}</td>
      <td>${dayRu(s.day_of_week)}</td>
      <td style="color:#a78bfa;font-weight:600;">${s.time_slot ? s.time_slot.slice(0,5) : '—'}</td>
      <td>${s.location||'—'}</td>
      <td>
        <div style="display:flex;align-items:center;gap:8px;">
          <div class="progress-track" style="width:60px;">
            <div class="progress-fill" style="width:${s.max_capacity?Math.min(100,Math.round((s.enrolled_count||0)/s.max_capacity*100)):0}%;
              background:${(s.enrolled_count||0)>=s.max_capacity?'#ef4444':'#7c3aed'};"></div>
          </div>
          <span style="font-size:12px;color:#6b7280;">${s.enrolled_count||0}/${s.max_capacity}</span>
        </div>
      </td>
      <td>
        <div style="display:flex;gap:8px;">
          <button onclick='openEditSchedule(${JSON.stringify(s).replace(/'/g,"&#39;")})' class="btn-secondary btn-sm">Изменить</button>
          <button onclick="deleteSchedule(${s.id})" class="btn-danger btn-sm">Удалить</button>
        </div>
      </td>
    </tr>`).join('') || emptyState('Занятий нет', '📅');

    setContent(`
      ${pageHeader('Расписание', `Занятий: ${(schedules||[]).length}`,
        `<button onclick="openCreateSchedule()" class="btn-primary">${icon('calendar')} Добавить занятие</button>`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Стиль</th><th>День</th><th>Время</th><th>Зал</th><th>Записано</th><th></th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

function scheduleFormHtml(s={}) {
  const days = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
  const dayOpts = days.map(d => `<option value="${d}" ${s.day_of_week===d?'selected':''}>${dayRu(d)}</option>`).join('');
  return `<div style="display:flex;flex-direction:column;gap:16px;">
    <div><label class="label">День недели</label><select name="day_of_week" class="input">${dayOpts}</select></div>
    <div><label class="label">Время</label><input name="time_slot" type="time" class="input" value="${s.time_slot||''}" required/></div>
    <div><label class="label">Стиль танца</label><input name="dance_style" type="text" class="input" value="${s.dance_style||''}" placeholder="Сальса, Хип-хоп..." required/></div>
    <div><label class="label">Макс. вместимость</label><input name="max_capacity" type="number" min="1" class="input" value="${s.max_capacity||10}" required/></div>
    <div><label class="label">Зал / Локация</label><input name="location" type="text" class="input" value="${s.location||''}" placeholder="Зал 1"/></div>
    <div><label class="label">ID преподавателя (необязательно)</label><input name="teacher_id" type="number" class="input" value="${s.teacher_id||''}"/></div>
  </div>`;
}
function openCreateSchedule() {
  openModal('Новое занятие', `<form id="sf" onsubmit="submitSchedule(event)">${scheduleFormHtml()}
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Создать</button>
    </div></form>`);
}
function openEditSchedule(s) {
  openModal('Редактировать занятие', `<form id="sf" onsubmit="submitSchedule(event,${s.id})">${scheduleFormHtml(s)}
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Сохранить</button>
    </div></form>`);
}
async function submitSchedule(e, id) {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  body.max_capacity = parseInt(body.max_capacity);
  if (body.teacher_id) body.teacher_id = parseInt(body.teacher_id); else delete body.teacher_id;
  try {
    if (id) await apiFetch(`/api/admin/schedules/${id}`, {method:'PUT', body:JSON.stringify(body)});
    else     await apiFetch('/api/admin/schedules',       {method:'POST',body:JSON.stringify(body)});
    showToast(id ? 'Занятие обновлено' : 'Занятие создано');
    closeModal(); renderAdminSchedules();
  } catch(e) { showToast(e.message, false); }
}
async function deleteSchedule(id) {
  if (!confirm('Удалить занятие?')) return;
  try { await apiFetch(`/api/admin/schedules/${id}`,{method:'DELETE'}); showToast('Удалено'); renderAdminSchedules(); }
  catch(e) { showToast(e.message, false); }
}

async function renderAdminStudios() {
  setTitle('Залы', 'Управление залами студии');
  loading();
  try {
    const studios = await apiFetch('/api/admin/studios');
    const rows = (studios||[]).map(s => `<tr>
      <td class="td-primary">${s.address}</td>
      <td>${s.phone||'—'}</td>
      <td style="color:#a78bfa;font-weight:600;">${s.capacity||'—'}</td>
      <td style="max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${s.description||'—'}</td>
      <td><div style="display:flex;gap:8px;">
        <button onclick='openEditStudio(${JSON.stringify(s).replace(/'/g,"&#39;")})' class="btn-secondary btn-sm">Изменить</button>
        <button onclick="deleteStudio(${s.id})" class="btn-danger btn-sm">Удалить</button>
      </div></td>
    </tr>`).join('') || emptyState('Залов нет', '🏢');

    setContent(`
      ${pageHeader('Залы', `Залов: ${(studios||[]).length}`,
        `<button onclick="openCreateStudio()" class="btn-primary">${icon('building')} Добавить зал</button>`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Адрес</th><th>Телефон</th><th>Вместимость</th><th>Описание</th><th></th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}
function studioFormHtml(s={}) {
  return `<div style="display:flex;flex-direction:column;gap:16px;">
    <div><label class="label">Адрес</label><input name="address" type="text" class="input" value="${s.address||''}" required/></div>
    <div><label class="label">Телефон</label><input name="phone" type="text" class="input" value="${s.phone||''}"/></div>
    <div><label class="label">Вместимость</label><input name="capacity" type="number" min="1" class="input" value="${s.capacity||''}"/></div>
    <div><label class="label">Описание</label><textarea name="description" class="input" style="height:80px;resize:none;">${s.description||''}</textarea></div>
  </div>`;
}
function openCreateStudio() {
  openModal('Новый зал', `<form id="stf" onsubmit="submitStudio(event)">${studioFormHtml()}
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Создать</button>
    </div></form>`);
}
function openEditStudio(s) {
  openModal('Редактировать зал', `<form id="stf" onsubmit="submitStudio(event,${s.id})">${studioFormHtml(s)}
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Сохранить</button>
    </div></form>`);
}
async function submitStudio(e, id) {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  if (body.capacity) body.capacity = parseInt(body.capacity);
  try {
    if (id) await apiFetch(`/api/admin/studios/${id}`,{method:'PUT', body:JSON.stringify(body)});
    else     await apiFetch('/api/admin/studios',      {method:'POST',body:JSON.stringify(body)});
    showToast(id ? 'Зал обновлён' : 'Зал создан');
    closeModal(); renderAdminStudios();
  } catch(e) { showToast(e.message, false); }
}
async function deleteStudio(id) {
  if (!confirm('Удалить зал?')) return;
  try { await apiFetch(`/api/admin/studios/${id}`,{method:'DELETE'}); showToast('Удалено'); renderAdminStudios(); }
  catch(e) { showToast(e.message, false); }
}

async function renderAdminSubTypes() {
  setTitle('Типы абонементов', 'Справочник абонементов');
  loading();
  try {
    const types = await apiFetch('/api/admin/subscription-types');
    const rows = (types||[]).map(t => `<tr>
      <td class="td-primary">${t.name}</td>
      <td style="font-size:18px;font-weight:700;color:#a78bfa;">${t.total_classes===null?'∞':t.total_classes}</td>
      <td>${t.validity_days} дн.</td>
      <td style="color:#4ade80;font-weight:600;">${t.price} ₽</td>
    </tr>`).join('') || emptyState('Типов нет', '🎫');

    setContent(`
      ${pageHeader('Типы абонементов', `Типов: ${(types||[]).length}`,
        `<button onclick="openCreateSubType()" class="btn-primary">${icon('tag')} Добавить тип</button>`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Название</th><th>Занятий</th><th>Срок</th><th>Цена</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}
function openCreateSubType() {
  openModal('Новый тип абонемента', `<form id="stf" onsubmit="submitSubType(event)">
    <div style="display:flex;flex-direction:column;gap:16px;">
      <div><label class="label">Название</label><input name="name" type="text" class="input" placeholder="8 занятий" required/></div>
      <div><label class="label">Количество занятий (пусто = безлимит)</label><input name="total_classes" type="number" min="1" class="input" placeholder="8"/></div>
      <div><label class="label">Срок действия (дней)</label><input name="validity_days" type="number" min="1" class="input" value="30" required/></div>
      <div><label class="label">Цена (₽)</label><input name="price" type="number" step="0.01" min="0" class="input" required/></div>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Создать</button>
    </div></form>`);
}
async function submitSubType(e) {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  if (body.total_classes) body.total_classes = parseInt(body.total_classes); else delete body.total_classes;
  body.validity_days = parseInt(body.validity_days);
  try {
    await apiFetch('/api/admin/subscription-types',{method:'POST',body:JSON.stringify(body)});
    showToast('Тип создан'); closeModal(); renderAdminSubTypes();
  } catch(e) { showToast(e.message, false); }
}

async function renderAdminSell() {
  setTitle('Продать абонемент', 'Оформление продажи');
  loading();
  try {
    const [types, discounts] = await Promise.all([
      apiFetch('/api/admin/subscription-types'),
      apiFetch('/api/admin/discounts'),
    ]);
    const typeOpts = (types||[]).map(t => `<option value="${t.id}">${t.name} — ${t.price} ₽ / ${t.validity_days} дн.</option>`).join('');
    const discOpts = '<option value="">Без скидки</option>' +
      (discounts||[]).map(d => `<option value="${d.id}">${d.name} (−${d.discount_percent}%)</option>`).join('');
    const today = new Date().toISOString().split('T')[0];

    setContent(`
      ${pageHeader('Продать абонемент', 'Оформление продажи ученику')}
      <div class="card" style="max-width:520px;">
        <form id="sell-form" onsubmit="submitSell(event)">
          <div style="display:flex;flex-direction:column;gap:18px;">
            <div><label class="label">ID ученика</label><input name="student_id" type="number" min="1" class="input" required/></div>
            <div><label class="label">Тип абонемента</label><select name="subscription_type_id" class="input">${typeOpts}</select></div>
            <div><label class="label">Дата начала</label><input name="start_date" type="date" class="input" value="${today}" required/></div>
            <div><label class="label">Скидка</label><select name="discount_id" class="input">${discOpts}</select></div>
          </div>
          <div style="margin-top:28px;">
            <button type="submit" class="btn-primary" style="width:100%;justify-content:center;padding:13px;">
              ${icon('cart')} Оформить продажу
            </button>
          </div>
        </form>
      </div>
      <div id="sell-result" style="margin-top:20px;max-width:520px;"></div>`);
  } catch(e) { setContent(errCard(e.message)); }
}
async function submitSell(e) {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  body.student_id = parseInt(body.student_id);
  body.subscription_type_id = parseInt(body.subscription_type_id);
  if (!body.discount_id) delete body.discount_id; else body.discount_id = parseInt(body.discount_id);
  try {
    const r = await apiFetch('/api/admin/subscriptions/sell',{method:'POST',body:JSON.stringify(body)});
    showToast('Абонемент продан!');
    document.getElementById('sell-result').innerHTML = `
      <div class="card" style="border-color:rgba(74,222,128,.3);">
        <div style="color:#4ade80;font-weight:600;font-size:16px;margin-bottom:16px;">✓ Абонемент оформлен</div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
          ${infoRow('ID абонемента', r.id)}
          ${infoRow('Ученик', '#' + r.student_id)}
          ${infoRow('Осталось занятий', r.classes_left===null?'∞':r.classes_left)}
          ${infoRow('Оплачено', r.price_paid + ' ₽')}
          ${infoRow('Начало', fmtDate(r.start_date))}
          ${infoRow('Конец', fmtDate(r.end_date))}
        </div>
      </div>`;
  } catch(e) { showToast(e.message, false); }
}
function infoRow(label, val) {
  return `<div style="background:rgba(255,255,255,.04);border-radius:10px;padding:12px 14px;">
    <div style="font-size:11px;color:#6b7280;text-transform:uppercase;letter-spacing:.05em;margin-bottom:4px;">${label}</div>
    <div style="font-size:15px;font-weight:600;color:#fff;">${val}</div>
  </div>`;
}

async function renderAdminDiscounts() {
  setTitle('Скидки', 'Акции и специальные предложения');
  loading();
  try {
    const discounts = await apiFetch('/api/admin/discounts');
    const rows = (discounts||[]).map(d => `<tr>
      <td class="td-primary">${d.name}</td>
      <td style="font-size:20px;font-weight:800;color:#fde047;">${d.discount_percent}%</td>
      <td>${fmtDate(d.valid_from)} — ${fmtDate(d.valid_until)}</td>
      <td>${{all:'Всем',students:'Ученикам',new_users:'Новым'}[d.applies_to]||d.applies_to}</td>
      <td><button onclick="deleteDiscount(${d.id})" class="btn-danger btn-sm">Удалить</button></td>
    </tr>`).join('') || emptyState('Скидок нет', '💸');

    setContent(`
      ${pageHeader('Скидки', `Активных: ${(discounts||[]).length}`,
        `<button onclick="openCreateDiscount()" class="btn-primary">${icon('percent')} Добавить скидку</button>`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Название</th><th>Скидка</th><th>Период</th><th>Для кого</th><th></th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}
function openCreateDiscount() {
  const today = new Date().toISOString().split('T')[0];
  openModal('Новая скидка', `<form id="df" onsubmit="submitDiscount(event)">
    <div style="display:flex;flex-direction:column;gap:16px;">
      <div><label class="label">Название</label><input name="name" type="text" class="input" required/></div>
      <div><label class="label">Процент скидки</label><input name="discount_percent" type="number" step="0.01" min="0" max="100" class="input" required/></div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
        <div><label class="label">Начало</label><input name="valid_from" type="date" class="input" value="${today}" required/></div>
        <div><label class="label">Конец</label><input name="valid_until" type="date" class="input" value="${today}" required/></div>
      </div>
      <div><label class="label">Применяется к</label>
        <select name="applies_to" class="input">
          <option value="all">Всем</option>
          <option value="students">Ученикам</option>
          <option value="new_users">Новым пользователям</option>
        </select></div>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:24px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Создать</button>
    </div></form>`);
}
async function submitDiscount(e) {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  try {
    await apiFetch('/api/admin/discounts',{method:'POST',body:JSON.stringify(body)});
    showToast('Скидка создана'); closeModal(); renderAdminDiscounts();
  } catch(e) { showToast(e.message, false); }
}
async function deleteDiscount(id) {
  if (!confirm('Удалить скидку?')) return;
  try { await apiFetch(`/api/admin/discounts/${id}`,{method:'DELETE'}); showToast('Удалено'); renderAdminDiscounts(); }
  catch(e) { showToast(e.message, false); }
}

async function renderAdminUsers() {
  setTitle('Пользователи', 'Все аккаунты системы');
  loading();
  try {
    const users = await apiFetch('/api/admin/users');
    const roleCfg = {
      student:  { label:'Ученик',         cls:'badge-active' },
      teacher:  { label:'Преподаватель',  cls:'badge-expired' },
      admin:    { label:'Администратор',  cls:'badge-blocked' },
      director: { label:'Директор',       cls:'', style:'background:rgba(124,58,237,.2);color:#c4b5fd;border:1px solid rgba(124,58,237,.3);' },
    };
    const roleBadge = r => {
      const c = roleCfg[r] || { label:r, cls:'badge-canceled' };
      return `<span class="badge ${c.cls}" ${c.style?`style="${c.style}"`:''}>${c.label}</span>`;
    };
    const rows = (users||[]).map(u => `<tr>
      <td style="color:#6b7280;font-size:13px;">#${u.id}</td>
      <td class="td-primary">${u.login}</td>
      <td>${roleBadge(u.role)}</td>
      <td>
        <div style="display:flex;gap:8px;">
          <button onclick='openEditUser(${JSON.stringify(u).replace(/'/g,"&#39;")})' class="btn-secondary btn-sm">Изменить</button>
          <button onclick="deleteUser(${u.id},'${u.login}')" class="btn-danger btn-sm">Удалить</button>
        </div>
      </td>
    </tr>`).join('') || emptyState('Пользователей нет', '👤');

    setContent(`
      ${pageHeader('Пользователи', `Всего: ${(users||[]).length}`,
        `<button onclick="openCreateUser()" class="btn-primary">${icon('users')} Добавить пользователя</button>`)}
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:32px;">
        ${['student','teacher','admin','director'].map(r => {
          const cnt = (users||[]).filter(u=>u.role===r).length;
          const labels = {student:'Ученики',teacher:'Преподаватели',admin:'Администраторы',director:'Директора'};
          return statCard(labels[r], cnt, '', 'brand');
        }).join('')}
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>ID</th><th>Логин</th><th>Роль</th><th></th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

function openCreateUser() {
  openModal('Новый пользователь', `<form id="user-form" onsubmit="submitUser(event)">
    <div style="display:flex;flex-direction:column;gap:14px;">
      <div><label class="label">Логин</label><input name="login" type="text" class="input" required/></div>
      <div><label class="label">Пароль</label><input name="password" type="password" class="input" placeholder="Минимум 6 символов" required/></div>
      <div><label class="label">Роль</label>
        <select name="role" class="input">
          <option value="student">Ученик</option>
          <option value="teacher">Преподаватель</option>
          <option value="admin">Администратор</option>
          <option value="director">Директор</option>
        </select>
      </div>
    </div>
    <p style="font-size:12px;color:#6b7280;margin-top:12px;">
      Для создания ученика или преподавателя с полным профилем используйте разделы «Ученики» или «Преподаватели».
    </p>
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:20px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Создать</button>
    </div></form>`);
}

function openEditUser(u) {
  openModal(`Редактировать: ${u.login}`, `<form id="user-form" onsubmit="submitUser(event,${u.id})">
    <div style="display:flex;flex-direction:column;gap:14px;">
      <div><label class="label">Логин</label><input name="login" type="text" class="input" value="${u.login}" required/></div>
      <div><label class="label">Новый пароль (оставьте пустым, чтобы не менять)</label>
        <input name="password" type="password" class="input" placeholder="Новый пароль"/></div>
      <div><label class="label">Роль</label>
        <select name="role" class="input">
          <option value="student"  ${u.role==='student' ?'selected':''}>Ученик</option>
          <option value="teacher"  ${u.role==='teacher' ?'selected':''}>Преподаватель</option>
          <option value="admin"    ${u.role==='admin'   ?'selected':''}>Администратор</option>
          <option value="director" ${u.role==='director'?'selected':''}>Директор</option>
        </select>
      </div>
    </div>
    <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:20px;">
      <button type="button" onclick="closeModal()" class="btn-secondary">Отмена</button>
      <button type="submit" class="btn-primary">Сохранить</button>
    </div></form>`);
}

async function submitUser(e, id) {
  e.preventDefault();
  const body = Object.fromEntries(new FormData(e.target));
  // Не отправляем пустой пароль при редактировании
  if (!body.password) delete body.password;
  try {
    if (id) await apiFetch(`/api/admin/users/${id}`, {method:'PUT', body:JSON.stringify(body)});
    else     await apiFetch('/api/admin/users',       {method:'POST',body:JSON.stringify(body)});
    showToast(id ? 'Пользователь обновлён' : 'Пользователь создан');
    closeModal(); renderAdminUsers();
  } catch(e) { showToast(e.message, false); }
}

async function deleteUser(id, login) {
  if (!confirm(`Удалить пользователя "${login}"?\nЭто действие необратимо.`)) return;
  try {
    await apiFetch(`/api/admin/users/${id}`, {method:'DELETE'});
    showToast('Пользователь удалён');
    renderAdminUsers();
  } catch(e) { showToast(e.message, false); }
}

// ═══════════════════════════════════════════════════════════════════════════
//  DIRECTOR
// ═══════════════════════════════════════════════════════════════════════════

async function renderDirectorRevenue() {
  setTitle('Выручка', 'Финансовая аналитика');
  const now = new Date();
  setContent(`
    ${pageHeader('Выручка', 'Финансовый отчёт за период')}
    <div class="card" style="max-width:420px;margin-bottom:28px;">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:20px;">
        <div><label class="label">Год</label><input id="rev-year" type="number" class="input" value="${now.getFullYear()}" min="2020" max="2100"/></div>
        <div><label class="label">Месяц</label><input id="rev-month" type="number" class="input" value="${now.getMonth()+1}" min="1" max="12"/></div>
      </div>
      <button onclick="loadRevenue()" class="btn-primary" style="width:100%;justify-content:center;">
        ${icon('chart')} Загрузить отчёт
      </button>
    </div>
    <div id="rev-result"></div>`);
}
async function loadRevenue() {
  const year = document.getElementById('rev-year').value;
  const month = document.getElementById('rev-month').value;
  const c = document.getElementById('rev-result');
  c.innerHTML = '<div style="color:#6b7280;font-size:14px;">Загрузка...</div>';
  try {
    const d = await apiFetch(`/api/director/analytics/revenue?year=${year}&month=${month}`);
    c.innerHTML = `
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px;">
        ${statCard('Выручка', d.total_revenue + ' ₽', d.period, 'green')}
        ${statCard('Продано абонементов', d.subscriptions_sold, d.period, 'brand')}
      </div>
      <div style="display:flex;gap:10px;">
        <a href="/api/director/export/revenue/json?year=${year}&month=${month}" target="_blank" class="btn-secondary btn-sm">${icon('download')} JSON</a>
        <a href="/api/director/export/revenue/csv?year=${year}&month=${month}" class="btn-secondary btn-sm">${icon('download')} CSV</a>
      </div>`;
  } catch(e) { c.innerHTML = errCard(e.message); }
}

async function renderDirectorHallLoad() {
  setTitle('Загруженность залов', 'Заполненность занятий');
  loading();
  try {
    const data = await apiFetch('/api/director/analytics/hall-load');
    const rows = (data||[]).map(r => {
      const pct = r.load_percent;
      const barColor = pct>=80?'#ef4444':pct>=50?'#eab308':'#22c55e';
      const textColor = pct>=80?'#fca5a5':pct>=50?'#fde047':'#4ade80';
      return `<tr>
        <td class="td-primary">${r.dance_style}</td>
        <td>${dayRu(r.day_of_week)}</td>
        <td style="color:#a78bfa;font-weight:600;">${r.time_slot ? r.time_slot.slice(0,5) : r.time_slot}</td>
        <td>${r.enrolled} / ${r.max_capacity}</td>
        <td>
          <div style="display:flex;align-items:center;gap:10px;">
            <div class="progress-track" style="width:100px;">
              <div class="progress-fill" style="width:${pct}%;background:${barColor};"></div>
            </div>
            <span style="font-size:13px;font-weight:600;color:${textColor};width:40px;">${pct}%</span>
          </div>
        </td>
      </tr>`;
    }).join('') || emptyState('Данных нет', '📊');

    setContent(`
      ${pageHeader('Загруженность залов', `Занятий: ${(data||[]).length}`,
        `<div style="display:flex;gap:10px;">
          <a href="/api/director/export/hall-load/json" target="_blank" class="btn-secondary btn-sm">${icon('download')} JSON</a>
          <a href="/api/director/export/hall-load/csv" class="btn-secondary btn-sm">${icon('download')} CSV</a>
        </div>`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Стиль</th><th>День</th><th>Время</th><th>Записано</th><th>Загруженность</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

async function renderDirectorTeachers() {
  setTitle('Эффективность тренеров', 'Статистика по преподавателям');
  loading();
  try {
    const data = await apiFetch('/api/director/analytics/teacher-efficiency');
    const rows = (data||[]).map(t => {
      const rate = t.avg_attendance_rate;
      const color = rate>=70?'#4ade80':rate>=40?'#fde047':'#fca5a5';
      return `<tr>
        <td class="td-primary">${t.teacher_name}</td>
        <td style="color:#a78bfa;font-weight:600;">${t.total_classes}</td>
        <td style="color:#fff;font-weight:600;">${t.total_students}</td>
        <td>
          <div style="display:flex;align-items:center;gap:10px;">
            <div class="progress-track" style="width:80px;">
              <div class="progress-fill" style="width:${rate}%;background:${color};"></div>
            </div>
            <span style="font-size:14px;font-weight:700;color:${color};">${rate}%</span>
          </div>
        </td>
      </tr>`;
    }).join('') || emptyState('Данных нет', '👨‍🏫');

    setContent(`
      ${pageHeader('Эффективность тренеров', `Тренеров: ${(data||[]).length}`,
        `<a href="/api/director/export/teachers/csv" class="btn-secondary btn-sm">${icon('download')} CSV</a>`)}
      <div class="table-wrap">
        <table>
          <thead><tr><th>Тренер</th><th>Занятий</th><th>Учеников</th><th>Посещаемость</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>
      </div>`);
  } catch(e) { setContent(errCard(e.message)); }
}

async function renderDirectorRetention() {
  setTitle('Retention', 'Удержание клиентов');
  const now = new Date();
  setContent(`
    ${pageHeader('Удержание клиентов', 'Retention Rate по месяцам')}
    <div class="card" style="max-width:420px;margin-bottom:28px;">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:20px;">
        <div><label class="label">Год</label><input id="ret-year" type="number" class="input" value="${now.getFullYear()}" min="2020" max="2100"/></div>
        <div><label class="label">Месяц</label><input id="ret-month" type="number" class="input" value="${now.getMonth()+1}" min="1" max="12"/></div>
      </div>
      <button onclick="loadRetention()" class="btn-primary" style="width:100%;justify-content:center;">
        ${icon('refresh')} Загрузить
      </button>
    </div>
    <div id="ret-result"></div>`);
}
async function loadRetention() {
  const year = document.getElementById('ret-year').value;
  const month = document.getElementById('ret-month').value;
  const c = document.getElementById('ret-result');
  c.innerHTML = '<div style="color:#6b7280;font-size:14px;">Загрузка...</div>';
  try {
    const d = await apiFetch(`/api/director/analytics/retention?year=${year}&month=${month}`);
    c.innerHTML = `<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:20px;">
      ${statCard('Новые клиенты', d.new_students, d.month, 'brand')}
      ${statCard('Вернувшиеся', d.returning_students, d.month, 'green')}
      ${statCard('Ушедшие', d.churned_students, d.month, 'red')}
      ${statCard('Retention Rate', d.retention_rate + '%', d.month, 'yellow')}
    </div>`;
  } catch(e) { c.innerHTML = errCard(e.message); }
}

// ── Вспомогательная функция скачивания с токеном ─────────────────────────────
async function downloadWithToken(url, filename) {
  try {
    const blob = await apiFetch(url);
    if (!blob) return;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    URL.revokeObjectURL(a.href);
  } catch(e) { showToast(e.message, false); }
}

// ── Карточка отчёта ───────────────────────────────────────────────────────────
function exportCard(emoji, title, desc, periodInputsId, buttons) {
  const periodHtml = periodInputsId ? `
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:16px;">
      <div><label class="label">Год</label>
        <input id="${periodInputsId}-year" type="number" class="input" value="${new Date().getFullYear()}"/></div>
      <div><label class="label">Месяц</label>
        <input id="${periodInputsId}-month" type="number" class="input"
          value="${new Date().getMonth()+1}" min="1" max="12"/></div>
    </div>` : '';
  return `
    <div class="card" style="display:flex;flex-direction:column;">
      <div style="font-size:28px;margin-bottom:10px;">${emoji}</div>
      <div style="font-size:16px;font-weight:700;color:#fff;margin-bottom:4px;">${title}</div>
      <div style="font-size:13px;color:#6b7280;margin-bottom:18px;flex:1;">${desc}</div>
      ${periodHtml}
      <div style="display:flex;flex-wrap:wrap;gap:8px;">${buttons}</div>
    </div>`;
}

function fmtBtn(label, color, onclick) {
  const colors = {
    gray:   'background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.1);color:#d1d5db;',
    green:  'background:rgba(22,163,74,.15);border:1px solid rgba(22,163,74,.3);color:#86efac;',
    purple: 'background:rgba(124,58,237,.2);border:1px solid rgba(124,58,237,.4);color:#c4b5fd;',
    orange: 'background:rgba(234,88,12,.15);border:1px solid rgba(234,88,12,.3);color:#fdba74;',
  };
  return `<button onclick="${onclick}"
    style="display:inline-flex;align-items:center;gap:6px;padding:7px 14px;border-radius:8px;
      font-size:12px;font-weight:600;cursor:pointer;transition:opacity .15s;${colors[color]||colors.gray}"
    onmouseover="this.style.opacity='.8'" onmouseout="this.style.opacity='1'">
    ${label}
  </button>`;
}

async function renderDirectorExport() {
  setTitle('Экспорт отчётов', 'JSON · CSV · Excel · PDF');

  setContent(`
    ${pageHeader('Экспорт отчётов', 'Скачайте любой отчёт в удобном формате')}
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;">

      ${exportCard('💰', 'Выручка', 'Финансовый отчёт за выбранный месяц', 'exp-rev',
        fmtBtn('JSON',  'gray',   "exportRevenue('json')") +
        fmtBtn('CSV',   'gray',   "exportRevenue('csv')") +
        fmtBtn('Excel', 'green',  "exportRevenue('excel')") +
        fmtBtn('PDF',   'orange', "exportRevenue('pdf')")
      )}

      ${exportCard('🏢', 'Загруженность залов', 'Текущая заполненность всех занятий', null,
        fmtBtn('JSON',  'gray',   "dlAuth('/api/director/export/hall-load/json','hall_load.json')") +
        fmtBtn('CSV',   'gray',   "dlAuth('/api/director/export/hall-load/csv','hall_load.csv')") +
        fmtBtn('Excel', 'green',  "dlAuth('/api/director/export/hall-load/excel','hall_load.xlsx')") +
        fmtBtn('PDF',   'orange', "dlAuth('/api/director/export/hall-load/pdf','hall_load.pdf')")
      )}

      ${exportCard('👨‍🏫', 'Эффективность тренеров', 'Статистика посещаемости по преподавателям', null,
        fmtBtn('CSV',   'gray',   "dlAuth('/api/director/export/teachers/csv','teachers.csv')") +
        fmtBtn('Excel', 'green',  "dlAuth('/api/director/export/teachers/excel','teachers.xlsx')") +
        fmtBtn('PDF',   'orange', "dlAuth('/api/director/export/teachers/pdf','teachers.pdf')")
      )}

      ${exportCard('📈', 'Retention', 'Удержание клиентов за выбранный месяц', 'exp-ret',
        fmtBtn('Excel', 'green',  "exportRetention('excel')") +
        fmtBtn('PDF',   'orange', "exportRetention('pdf')")
      )}

    </div>`);
}

function exportRevenue(fmt) {
  const y = document.getElementById('exp-rev-year').value;
  const m = document.getElementById('exp-rev-month').value;
  const url = `/api/director/export/revenue/${fmt}?year=${y}&month=${m}`;
  const name = `revenue_${y}_${String(m).padStart(2,'0')}.${fmt === 'excel' ? 'xlsx' : fmt}`;
  if (fmt === 'json') dlAuth(url, name);
  else dlAuth(url, name);
}

function exportRetention(fmt) {
  const y = document.getElementById('exp-ret-year').value;
  const m = document.getElementById('exp-ret-month').value;
  const url = `/api/director/export/retention/${fmt}?year=${y}&month=${m}`;
  const name = `retention_${y}_${String(m).padStart(2,'0')}.${fmt === 'excel' ? 'xlsx' : fmt}`;
  dlAuth(url, name);
}

function dlAuth(url, filename) {
  // Скачивание с Bearer-токеном через fetch → blob
  const token = getToken();
  fetch(url, { headers: { 'Authorization': 'Bearer ' + token } })
    .then(r => {
      if (!r.ok) return r.json().then(e => { throw new Error(e.detail || r.statusText); });
      return r.blob();
    })
    .then(blob => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = filename;
      a.click();
      URL.revokeObjectURL(a.href);
      showToast('Файл скачан: ' + filename);
    })
    .catch(e => showToast(e.message, false));
}

// ═══════════════════════════════════════════════════════════════════════════
//  ADMIN — РЕЗЕРВНЫЕ КОПИИ
// ═══════════════════════════════════════════════════════════════════════════

async function renderAdminBackup() {
  setTitle('Резервные копии', 'Бэкап и восстановление базы данных');

  setContent(`
    ${pageHeader('Резервные копии', 'Управление дампами базы данных')}

    <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:28px;">

      <!-- Создать бэкап -->
      <div class="card">
        <div style="font-size:28px;margin-bottom:12px;">💾</div>
        <div style="font-size:16px;font-weight:700;color:#fff;margin-bottom:6px;">Создать резервную копию</div>
        <div style="font-size:13px;color:#6b7280;margin-bottom:20px;">
          Создаёт полный дамп базы данных в формате <code style="color:#a78bfa;">.sql.gz</code>.
          Файл сохраняется на сервере и скачивается на ваш компьютер.
        </div>
        <button onclick="createBackup()" id="btn-backup" class="btn-primary" style="width:100%;justify-content:center;">
          ${icon('download')} Создать и скачать бэкап
        </button>
        <div id="backup-progress" style="display:none;margin-top:14px;font-size:13px;color:#6b7280;text-align:center;">
          <svg style="width:16px;height:16px;animation:spin 1s linear infinite;display:inline;margin-right:6px;" fill="none" viewBox="0 0 24 24">
            <style>@keyframes spin{to{transform:rotate(360deg)}}</style>
            <circle style="opacity:.25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"/>
            <path style="opacity:.75" fill="currentColor" d="M4 12a8 8 0 018-8v8z"/>
          </svg>
          Создаём дамп, подождите...
        </div>
      </div>

      <!-- Восстановить -->
      <div class="card">
        <div style="font-size:28px;margin-bottom:12px;">📤</div>
        <div style="font-size:16px;font-weight:700;color:#fff;margin-bottom:6px;">Восстановить из файла</div>
        <div style="font-size:13px;color:#6b7280;margin-bottom:12px;">
          Поддерживаются файлы <code style="color:#a78bfa;">.sql</code> и <code style="color:#a78bfa;">.sql.gz</code>
        </div>

        <div style="padding:10px 12px;border-radius:10px;background:rgba(239,68,68,.1);
          border:1px solid rgba(239,68,68,.25);margin-bottom:16px;">
          <div style="font-size:12px;color:#fca5a5;font-weight:600;">⚠️ Внимание</div>
          <div style="font-size:12px;color:#fca5a5;margin-top:3px;">
            Восстановление заменит все текущие данные. Сначала создайте бэкап.
          </div>
        </div>

        <!-- Зона drag-and-drop + обычный input -->
        <label id="drop-zone" for="restore-file-input"
          style="display:flex;flex-direction:column;align-items:center;justify-content:center;
            gap:8px;padding:24px 16px;border-radius:12px;cursor:pointer;
            border:2px dashed rgba(124,58,237,.4);background:rgba(124,58,237,.06);
            transition:all .2s;min-height:100px;"
          ondragover="event.preventDefault();this.style.borderColor='#a78bfa';this.style.background='rgba(124,58,237,.15)'"
          ondragleave="this.style.borderColor='rgba(124,58,237,.4)';this.style.background='rgba(124,58,237,.06)'"
          ondrop="handleDrop(event)">
          <svg style="width:28px;height:28px;color:#7c3aed;" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"/>
          </svg>
          <div style="font-size:13px;color:#9ca3af;text-align:center;">
            Перетащите файл сюда<br>
            <span style="color:#7c3aed;font-weight:600;">или нажмите для выбора</span>
          </div>
          <input type="file" id="restore-file-input" accept=".sql,.sql.gz"
            style="position:absolute;width:1px;height:1px;opacity:0;pointer-events:none;"
            onchange="handleRestoreFileInput(this)"/>
        </label>

        <div id="restore-filename" style="font-size:13px;color:#a78bfa;margin-top:10px;
          text-align:center;font-weight:500;min-height:20px;"></div>

        <button id="btn-restore" onclick="doRestore()" class="btn-danger"
          style="width:100%;justify-content:center;margin-top:12px;display:none;padding:11px;">
          🔄 Восстановить базу данных
        </button>
      </div>
    </div>

    <!-- Список бэкапов на сервере -->
    <div class="card">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;">
        <div>
          <div style="font-size:16px;font-weight:700;color:#fff;">Бэкапы на сервере</div>
          <div style="font-size:13px;color:#6b7280;margin-top:2px;">Автоматически сохраняются при каждом создании</div>
        </div>
        <button onclick="loadBackupList()" class="btn-secondary btn-sm">${icon('refresh')} Обновить</button>
      </div>
      <div id="backup-list">
        <div style="color:#6b7280;font-size:14px;">Загрузка...</div>
      </div>
    </div>`);

  loadBackupList();
}

// Хранилище выбранного файла (не зависит от DOM)
let _restoreFile = null;

async function createBackup() {
  const btn      = document.getElementById('btn-backup');
  const progress = document.getElementById('backup-progress');
  if (!btn) return;
  btn.disabled = true;
  if (progress) progress.style.display = 'block';

  try {
    const res = await fetch('/api/backup/download', {
      headers: { 'Authorization': 'Bearer ' + getToken() }
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || res.statusText);
    }
    const blob = await res.blob();
    const cd   = res.headers.get('Content-Disposition') || '';
    const match = cd.match(/filename="([^"]+)"/);
    const filename = match ? match[1] : 'backup.sql.gz';

    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(a.href);

    showToast('Бэкап создан и скачан: ' + filename);
    loadBackupList();
  } catch(e) {
    showToast(e.message, false);
  } finally {
    btn.disabled = false;
    if (progress) progress.style.display = 'none';
  }
}

function handleDrop(event) {
  event.preventDefault();
  const zone = document.getElementById('drop-zone');
  zone.style.borderColor = 'rgba(124,58,237,.4)';
  zone.style.background  = 'rgba(124,58,237,.06)';
  const file = event.dataTransfer.files[0];
  if (file) _setRestoreFile(file);
}

function handleRestoreFileInput(input) {
  const file = input.files[0];
  if (file) _setRestoreFile(file);
}

function _setRestoreFile(file) {
  if (!file.name.endsWith('.sql') && !file.name.endsWith('.sql.gz')) {
    showToast('Поддерживаются только .sql и .sql.gz файлы', false);
    return;
  }
  _restoreFile = file;
  document.getElementById('restore-filename').textContent =
    `📄 ${file.name}  (${(file.size / 1024).toFixed(1)} КБ)`;
  document.getElementById('btn-restore').style.display = 'block';

  // Подсвечиваем зону
  const zone = document.getElementById('drop-zone');
  zone.style.borderColor = '#4ade80';
  zone.style.background  = 'rgba(74,222,128,.06)';
}

async function doRestore() {
  const file = _restoreFile;
  if (!file) { showToast('Сначала выберите файл', false); return; }

  if (!confirm(
    `Восстановить базу данных из файла "${file.name}"?\n\n` +
    `⚠️ ВСЕ ТЕКУЩИЕ ДАННЫЕ БУДУТ ЗАМЕНЕНЫ.\n\n` +
    `Убедитесь, что у вас есть свежий бэкап.`
  )) return;

  const btn = document.getElementById('btn-restore');
  btn.disabled = true;
  btn.textContent = '⏳ Восстанавливаем...';

  try {
    const fd = new FormData();
    fd.append('file', file);
    const token = getToken();
    const res = await fetch('/api/backup/restore', {
      method: 'POST',
      headers: { 'Authorization': 'Bearer ' + token },
      body: fd,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || res.statusText);

    showToast(`✓ Восстановлено из ${data.file} (${data.size_kb} КБ)`);
    _restoreFile = null;
    document.getElementById('restore-filename').textContent = '';
    btn.style.display = 'none';
    // Сбрасываем зону
    const zone = document.getElementById('drop-zone');
    if (zone) {
      zone.style.borderColor = 'rgba(124,58,237,.4)';
      zone.style.background  = 'rgba(124,58,237,.06)';
    }
    loadBackupList();
  } catch(e) {
    showToast(e.message, false);
  } finally {
    btn.disabled = false;
    btn.textContent = '🔄 Восстановить базу данных';
  }
}

async function loadBackupList() {
  const container = document.getElementById('backup-list');
  if (!container) return;
  try {
    const backups = await apiFetch('/api/backup/list');
    if (!backups || backups.length === 0) {
      container.innerHTML = '<div style="color:#6b7280;font-size:14px;padding:12px 0;">Бэкапов нет</div>';
      return;
    }
    container.innerHTML = `
      <div class="table-wrap">
        <table>
          <thead><tr><th>Файл</th><th>Размер</th><th>Создан</th><th></th></tr></thead>
          <tbody>
            ${backups.map(b => `<tr>
              <td class="td-primary" style="font-family:monospace;font-size:13px;">${b.name}</td>
              <td style="color:#a78bfa;">${b.size_kb} КБ</td>
              <td>${b.created}</td>
              <td>
                <div style="display:flex;gap:8px;">
                  <button onclick="downloadSavedBackup('${b.name}')" class="btn-secondary btn-sm">
                    ${icon('download')} Скачать
                  </button>
                  <button onclick="deleteSavedBackup('${b.name}')" class="btn-danger btn-sm">
                    Удалить
                  </button>
                </div>
              </td>
            </tr>`).join('')}
          </tbody>
        </table>
      </div>`;
  } catch(e) {
    container.innerHTML = errCard(e.message);
  }
}

function downloadSavedBackup(name) {
  const token = getToken();
  fetch(`/api/backup/download/${name}`, {
    headers: { 'Authorization': 'Bearer ' + token }
  }).then(r => r.blob()).then(blob => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    a.click();
    URL.revokeObjectURL(a.href);
    showToast('Скачан: ' + name);
  }).catch(e => showToast(e.message, false));
}

async function deleteSavedBackup(name) {
  if (!confirm(`Удалить бэкап "${name}"?`)) return;
  try {
    await apiFetch(`/api/backup/${name}`, { method: 'DELETE' });
    showToast('Бэкап удалён');
    loadBackupList();
  } catch(e) { showToast(e.message, false); }
}

// ═══════════════════════════════════════════════════════════════════════════
//  SECTIONS REGISTRY
// ═══════════════════════════════════════════════════════════════════════════
const SECTIONS = {
  'student-schedule':     renderStudentSchedule,
  'student-subscription': renderStudentSubscription,
  'student-visits':       renderStudentVisits,
  'public-schedule':      renderPublicSchedule,
  'teacher-schedule':     renderTeacherSchedule,
  'teacher-attendance':   renderTeacherAttendance,
  'admin-schedules':      renderAdminSchedules,
  'admin-studios':        renderAdminStudios,
  'admin-sub-types':      renderAdminSubTypes,
  'admin-sell':           renderAdminSell,
  'admin-discounts':      renderAdminDiscounts,
  'admin-students':       renderAdminStudents,
  'admin-teachers':       renderAdminTeachers,
  'admin-users':          renderAdminUsers,
  'admin-backup':         renderAdminBackup,
  'director-revenue':     renderDirectorRevenue,
  'director-hall-load':   renderDirectorHallLoad,
  'director-teachers':    renderDirectorTeachers,
  'director-retention':   renderDirectorRetention,
  'director-export':      renderDirectorExport,
};
