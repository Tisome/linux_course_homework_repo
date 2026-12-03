/* 健康记录助手 — 迭代 2
 * 在迭代 1 上只加两件事：
 *   1. 补记昨天（日期一键回退一天）
 *   2. 与服务端同步：启动时拉全量，保存/删除后推给服务端
 * 服务端不可用时退化成纯本地模式，数据仍旧写 localStorage，不阻塞使用。
 * 规则见 AGENTS.md，需求见 docs/迭代-2-需求卡.md。
 */

const STORAGE_KEY = 'health-log:entries:v1';
const DATA_VERSION = 'v2';
const API = '/api/entries';

/* ---------- 存储层（本地兜底） ---------- */

function loadLocal() {
  const raw = localStorage.getItem(STORAGE_KEY);
  if (!raw) return [];
  try {
    const data = JSON.parse(raw);
    return Array.isArray(data) ? data : [];
  } catch (err) {
    console.warn('本地数据解析失败，按空列表处理', err);
    return [];
  }
}

function saveLocal(entries) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(entries));
}

/* ---------- 同步层 ---------- */

let online = false;

async function pullFromServer() {
  try {
    const res = await fetch(API, { headers: { Accept: 'application/json' } });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    online = true;
    setSyncState('已连接服务端');
    return Array.isArray(data.entries) ? data.entries : [];
  } catch (err) {
    online = false;
    setSyncState('离线模式（只存本机）', true);
    return null;
  }
}

async function pushToServer(entries) {
  if (!online) return;
  try {
    const res = await fetch(API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ entries }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    entries = Array.isArray(data.entries) ? data.entries : entries;
    saveLocal(entries);
    render(entries);
    setSyncState(`已同步（服务端 ${data.saved} 条变更）`);
  } catch (err) {
    online = false;
    setSyncState('推送失败，已退回本地', true);
  }
}

async function deleteOnServer(id) {
  if (!online) return;
  try {
    await fetch(`${API}/${encodeURIComponent(id)}`, { method: 'DELETE' });
  } catch (err) {
    console.warn('删除同步失败', err);
  }
}

/* ---------- 合并规则 ---------- */

function mergeByUpdatedAt(local, remote) {
  const map = new Map();
  for (const entry of local) map.set(entry.id, entry);
  for (const entry of remote) {
    const current = map.get(entry.id);
    if (!current || (entry.updatedAt || '') >= (current.updatedAt || '')) {
      map.set(entry.id, entry);
    }
  }
  return [...map.values()];
}

/* ---------- 校验 ---------- */

function newId() {
  // crypto.randomUUID 只在安全上下文可用（https 或 localhost），
  // 直接用 file:// 打开页面时它不存在，所以留一条退路。
  if (window.crypto && typeof crypto.randomUUID === 'function') {
    return crypto.randomUUID();
  }
  return `e-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}

function parseNumberField(raw, label, { allowEmpty = false, integer = false }) {
  const text = (raw || '').trim();
  if (text === '') {
    return allowEmpty ? { ok: true, value: null } : { ok: false, message: `${label}要填数字` };
  }
  if (!/^\d+(\.\d+)?$/.test(text)) {
    return { ok: false, message: `${label}要填数字` };
  }
  const value = Number(text);
  if (integer && !Number.isInteger(value)) {
    return { ok: false, message: `${label}要填整数` };
  }
  return { ok: true, value };
}

function buildEntry(form) {
  const date = form.date.value;
  if (!date) return { ok: false, message: '日期要填' };

  const weight = parseNumberField(form.weight.value, '体重', { allowEmpty: true });
  if (!weight.ok) return weight;

  const sleep = parseNumberField(form.sleep.value, '睡眠', { allowEmpty: true });
  if (!sleep.ok) return sleep;

  const sportMin = parseNumberField(form.sportMin.value, '运动时长', { allowEmpty: true, integer: true });
  if (!sportMin.ok) return sportMin;

  return {
    ok: true,
    entry: {
      id: newId(),
      date,
      weight: weight.value,
      sleep: sleep.value,
      sport: form.sport.value,
      sportMin: sportMin.value,
      note: form.note.value.trim(),
      updatedAt: new Date().toISOString(),
    },
  };
}

/* ---------- 迭代 4：最近 7 天图表 ---------- */

const SVG_NS = 'http://www.w3.org/2000/svg';
const CHART = { width: 680, height: 220, left: 44, right: 16, top: 16, bottom: 28 };

function lastSevenDays(today = new Date()) {
  const days = [];
  for (let i = 6; i >= 0; i -= 1) {
    const d = new Date(today.getFullYear(), today.getMonth(), today.getDate() - i);
    const iso = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    days.push(iso);
  }
  return days;
}

function svgEl(name, attrs = {}, text) {
  const el = document.createElementNS(SVG_NS, name);
  for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, value);
  if (text !== undefined) el.textContent = text;
  return el;
}

function renderChart(entries) {
  const host = document.getElementById('chart');
  const emptyHint = document.getElementById('chart-empty');
  const days = lastSevenDays();

  // 同一天有多条时，取最后写入的那条
  const byDate = new Map();
  for (const entry of entries) {
    const current = byDate.get(entry.date);
    if (!current || (entry.updatedAt || '') >= (current.updatedAt || '')) byDate.set(entry.date, entry);
  }

  const points = days.map((date) => ({ date, entry: byDate.get(date) || null }));
  const hasData = points.some((p) => p.entry);
  host.innerHTML = '';
  emptyHint.hidden = hasData;
  if (!hasData) return;

  const innerW = CHART.width - CHART.left - CHART.right;
  const innerH = CHART.height - CHART.top - CHART.bottom;
  const slot = innerW / days.length;

  const svg = svgEl('svg', {
    viewBox: `0 0 ${CHART.width} ${CHART.height}`,
    role: 'img',
    'aria-label': '最近 7 天的体重与睡眠',
  });

  const weights = points.map((p) => p.entry && p.entry.weight).filter((v) => typeof v === 'number');
  const sleeps = points.map((p) => p.entry && p.entry.sleep).filter((v) => typeof v === 'number');

  const wMin = weights.length ? Math.min(...weights) - 0.5 : 0;
  const wMax = weights.length ? Math.max(...weights) + 0.5 : 1;
  const sMax = sleeps.length ? Math.max(4, Math.ceil(Math.max(...sleeps))) : 8;

  const yForWeight = (value) => CHART.top + innerH - ((value - wMin) / (wMax - wMin)) * innerH;
  const yForSleep = (value) => CHART.top + innerH - (value / sMax) * innerH;
  const xFor = (index) => CHART.left + slot * index + slot / 2;

  // 底座：横轴与刻度
  svg.append(svgEl('line', {
    x1: CHART.left, y1: CHART.top + innerH, x2: CHART.width - CHART.right, y2: CHART.top + innerH,
    stroke: '#e5e7eb',
  }));
  svg.append(svgEl('text', {
    x: 8, y: CHART.top + 10, fill: '#6b7280', 'font-size': 11,
  }, `体重 ${wMin.toFixed(1)}~${wMax.toFixed(1)}kg`));

  // 睡眠柱子（浅色，垫在下面）
  points.forEach((point, index) => {
    const sleep = point.entry && point.entry.sleep;
    if (typeof sleep !== 'number') return;
    const y = yForSleep(sleep);
    svg.append(svgEl('rect', {
      x: xFor(index) - slot * 0.28,
      y,
      width: slot * 0.56,
      height: CHART.top + innerH - y,
      fill: '#d9e7f5',
      rx: 3,
    }));
    svg.append(svgEl('text', {
      x: xFor(index), y: y - 4, 'font-size': 10, fill: '#6b7280', 'text-anchor': 'middle',
    }, `${sleep}`));
  });

  // 体重折线
  const weightPoints = points
    .map((point, index) => ({ index, weight: point.entry && point.entry.weight }))
    .filter((p) => typeof p.weight === 'number');

  if (weightPoints.length >= 2) {
    const d = weightPoints
      .map((p, i) => `${i === 0 ? 'M' : 'L'}${xFor(p.index)},${yForWeight(p.weight)}`)
      .join(' ');
    svg.append(svgEl('path', { d, fill: 'none', stroke: '#1a7f5a', 'stroke-width': 2, 'stroke-linecap': 'round' }));
  }
  for (const p of weightPoints) {
    svg.append(svgEl('circle', { cx: xFor(p.index), cy: yForWeight(p.weight), r: 3.5, fill: '#1a7f5a' }));
  }

  // 日期标签：只写"月-日"，今天是"今天"
  const todayIso = days[days.length - 1];
  points.forEach((point, index) => {
    const label = point.date === todayIso ? '今天' : point.date.slice(5).replace('-', '/');
    svg.append(svgEl('text', {
      x: xFor(index), y: CHART.height - 8, 'font-size': 11, fill: '#6b7280', 'text-anchor': 'middle',
    }, label));
  });

  host.append(svg);
}

/* ---------- 视图 ---------- */

function formatNumbers(entry) {
  const parts = [];
  if (entry.weight !== null && entry.weight !== undefined) parts.push(`${entry.weight} kg`);
  if (entry.sleep !== null && entry.sleep !== undefined) parts.push(`睡 ${entry.sleep} h`);
  if (entry.sport) parts.push(`${entry.sport}${entry.sportMin != null ? ` ${entry.sportMin} min` : ''}`);
  return parts.join(' · ');
}

function render(entries) {
  const list = document.getElementById('list');
  const empty = document.getElementById('empty');
  const count = document.getElementById('count');

  list.innerHTML = '';
  count.textContent = `${entries.length} 条`;
  empty.hidden = entries.length > 0;

  const sorted = [...entries].sort((a, b) => (a.date < b.date ? 1 : a.date > b.date ? -1 : 0));

  for (const entry of sorted) {
    const li = document.createElement('li');

    const date = document.createElement('span');
    date.className = 'date';
    date.textContent = entry.date;

    const nums = document.createElement('span');
    nums.className = 'nums';
    nums.textContent = formatNumbers(entry) || '（只有一条备注）';

    const del = document.createElement('button');
    del.className = 'del';
    del.type = 'button';
    del.textContent = '删除';
    del.addEventListener('click', () => removeEntry(entry.id));

    li.append(date, nums);
    if (entry.note) {
      const note = document.createElement('span');
      note.className = 'note';
      note.textContent = entry.note;
      li.append(note);
    }
    li.append(del);
    list.append(li);
  }

  document.getElementById('storage-version').textContent = `数据版本 ${DATA_VERSION}`;
  renderChart(entries);
}

function showHint(message, ok = false) {
  const hint = document.getElementById('hint');
  hint.textContent = message;
  hint.className = ok ? 'hint ok' : 'hint';
}

function setSyncState(text, warn = false) {
  const el = document.getElementById('sync-state');
  if (!el) return;
  el.textContent = text;
  el.className = warn ? 'sync warn' : 'sync';
}

/* ---------- 动作 ---------- */

let entries = loadLocal();

async function removeEntry(id) {
  entries = entries.filter((e) => e.id !== id);
  saveLocal(entries);
  render(entries);
  await deleteOnServer(id);
  showHint('已删除', true);
}

async function handleSubmit(event) {
  event.preventDefault();
  const form = event.target;
  try {
    const result = buildEntry(form);
    if (!result.ok) {
      showHint(result.message);
      return;
    }
    entries.push(result.entry);
    saveLocal(entries);
    render(entries);
    showHint('已保存', true);
    form.note.value = '';
    await pushToServer(entries);
  } catch (err) {
    showHint(`保存失败：${err.message}`);
    console.error(err);
  }
}

function shiftDate(days) {
  const input = document.getElementById('f-date');
  const base = input.value ? new Date(`${input.value}T00:00:00`) : new Date();
  base.setDate(base.getDate() + days);
  const iso = new Date(base.getTime() - base.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 10);
  input.value = iso;
}

/* ---------- 启动 ---------- */

document.addEventListener('DOMContentLoaded', async () => {
  const today = new Date();
  const iso = new Date(today.getTime() - today.getTimezoneOffset() * 60000)
    .toISOString()
    .slice(0, 10);
  document.getElementById('f-date').value = iso;

  document.getElementById('entry-form').addEventListener('submit', handleSubmit);
  document.getElementById('btn-yesterday').addEventListener('click', () => shiftDate(-1));

  render(entries);

  const remote = await pullFromServer();
  if (remote) {
    entries = mergeByUpdatedAt(entries, remote);
    saveLocal(entries);
    render(entries);
  }
});
