// Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
// https://github.com/NEOWORLD-maker/portfolio
'use strict';

const $ = id => document.getElementById(id);
const thread = $('thread'), input = $('input'), dialog = $('dialog');

let app = null;            // modelos, ajustes y qué keys hay
let chat = null;           // conversación abierta (null = chat nuevo)
let files = [];            // adjuntos listos para enviar
let uploading = 0;
let live = null;           // respuesta que se está escribiendo
let opening = 0;           // descarta respuestas de chats que ya no están abiertos
let mode = localStorage.getItem('modo') || 'auto';
const picked = { claude: localStorage.getItem('claude'), gpt: localStorage.getItem('gpt'), doble: localStorage.getItem('pareja') };

// ── Utilidades ──────────────────────────────────────────────────────────────

// Crea elementos sin HTML: los textos nunca se interpretan como código.
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === 'class') node.className = v;
    else if (k.startsWith('aria-')) node.setAttribute(k, v);
    else node[k] = v;
  }
  node.append(...children.filter(c => c !== null && c !== undefined && c !== false));
  return node;
}

// Lo que escriben los modelos se limpia antes de mostrarlo: sin imágenes, formularios ni estilos.
const CLEAN = {
  FORBID_TAGS: ['img', 'style', 'form', 'input', 'button', 'iframe', 'video', 'audio', 'svg', 'math', 'select', 'textarea', 'dialog'],
  FORBID_ATTR: ['style', 'srcset', 'id', 'class', 'name'], ALLOWED_URI_REGEXP: /^(?:https?:|mailto:)/i,
};
function markdown(text) {
  const node = el('div', { class: 'md' });
  if (!window.marked || !window.DOMPurify) { node.textContent = text; return node; }
  node.innerHTML = DOMPurify.sanitize(marked.parse(text, { breaks: true, gfm: true }), CLEAN);
  for (const a of node.querySelectorAll('a')) { a.target = '_blank'; a.rel = 'noopener noreferrer'; }
  return node;
}

async function api(path, method = 'GET', data) {
  let res;
  try {
    res = await fetch(path, { method, ...(data ? { headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) } : {}) });
  } catch { throw new Error('NeoChat no responde. Comprueba que su ventana sigue abierta.'); }
  const out = await res.json().catch(() => ({}));
  if (!res.ok) throw Object.assign(new Error(out.error || 'Algo ha fallado. Repite la acción.'), { data: out });
  return out;
}

let toastTimer;
function toast(text) {
  $('toast').textContent = text;
  $('toast').hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { $('toast').hidden = true; }, 4500);
}
const money = n => (n > 0 && n < 0.01 ? 'menos de 0,01' : n.toFixed(2).replace('.', ',')) + ' $';
const spending = n => money(n) + (app.demo ? ' simulados' : '');
// En la demo, cada respuesta lleva su etiqueta: no la ha escrito ninguna IA.
const demoTag = () => (app.demo ? [el('span', { class: 'tag', textContent: 'Respuesta de ejemplo' })] : []);
const model = id => app.models.find(m => m.id === id) || { name: id, provider: '' };
const bothReady = () => app.ready.claude && app.ready.gpt;
const anyReady = () => app.ready.claude || app.ready.gpt;

// ── Ventanas ────────────────────────────────────────────────────────────────

function showDialog(title, ...content) {
  dialog.replaceChildren(el('h2', { textContent: title }), ...content.filter(Boolean));
  if (!dialog.open) dialog.showModal();
}
const closeButton = (text = 'Cerrar') => el('button', { type: 'button', textContent: text, onclick: () => dialog.close() });
function field(label, hint, control) { return el('label', {}, label, hint && el('small', { textContent: hint }), control); }

/** Formulario dentro de la ventana: muestra el error sin cerrarla. */
function form(fields, action, run) {
  const error = el('p', { class: 'error', hidden: true });
  const submit = el('button', { class: 'primary', textContent: action });
  return el('form', {
    onsubmit: async e => {
      e.preventDefault();
      submit.disabled = true; error.hidden = true;
      try { await run(); } catch (err) { error.textContent = err.message; error.hidden = false; }
      submit.disabled = false;
    },
  }, ...fields, error, el('div', { class: 'buttons' }, submit, closeButton('Cancelar')));
}
const numberInput = (value, min, max, step) => el('input', { type: 'number', value, min, max, step, required: true });

function keyFields() {
  const make = (p, name, url) => {
    const box = el('input', { type: 'password', autocomplete: 'off', spellcheck: false,
      placeholder: app.ready[p] ? 'Guardada. Pega otra para cambiarla' : p === 'claude' ? 'sk-ant-…' : 'sk-…' });
    const label = field(name, '', box);
    label.insertBefore(el('small', {}, 'Créala en ', el('a', { href: 'https://' + url, target: '_blank', rel: 'noopener noreferrer', textContent: url })), box);
    return [box, label];
  };
  const [claude, l1] = make('claude', 'API key de Anthropic, para Claude', 'platform.claude.com');
  const [gpt, l2] = make('gpt', 'API key de OpenAI, para GPT', 'platform.openai.com/api-keys');
  return { labels: [l1, l2], values: () => ({ claude: claude.value, gpt: gpt.value }), any: () => claude.value || gpt.value };
}

function openSetup() {
  const keys = keyFields();
  showDialog('Conecta tus modelos',
    el('p', { textContent: 'Pega una API key o las dos. Con las dos puedes usar el chat doble y el automático elige entre todos los modelos. Se guardan en tu ordenador, en el archivo .env.' }),
    el('p', { textContent: 'Usar la API se paga aparte de las suscripciones a Claude o ChatGPT. Comprobar la key es gratis.' }),
    form(keys.labels, 'Guardar', async () => {
      await api('/keys', 'POST', keys.values());
      await loadState(); dialog.close(); drawThread(); input.focus();
    }));
}

function openSettings() {
  const s = app.settings, keys = keyFields();
  const compressAt = numberInput(s.compress_at, 8000, 800000, 1000);
  const context = numberInput(s.max_context, 8000, 800000, 1000);
  const cap = numberInput(s.default_cap, 0.05, 1000, 0.05);
  const warn = numberInput(s.warn_step, 0, 1000, 0.5);
  showDialog('Ajustes', form([
    field('Comprimir a partir de, en tokens', 'Al llegar aquí, lo antiguo se resume y NeoChat busca en ello cuando haga falta. Un número más alto conserva más detalle y cuesta más. 30.000 tokens son unas 45 páginas.', compressAt),
    field('Máximo por mensaje, en tokens', 'Lo más que se envía de una vez, aunque adjuntes algo grande.', context),
    field('Tope de gasto de cada chat nuevo, en $', 'Al alcanzarlo, el chat se para. Puedes cambiar el de un chat concreto pulsando su gasto, arriba.', cap),
    field('Pedir permiso para seguir cada, en $', 'Escribe 0 si no quieres este aviso.', warn),
    ...(app.demo ? [] : keys.labels),
  ], 'Guardar', async () => {
    if (keys.any()) await api('/keys', 'POST', keys.values());
    await api('/settings', 'POST', { compress_at: +compressAt.value, max_context: +context.value, default_cap: +cap.value, warn_step: +warn.value });
    await loadState(); dialog.close(); toast('Ajustes guardados');
  }));
}

function costHistory(messages) {
  const panel = el('details');
  panel.append(el('summary', { textContent: 'Costes por modelo y decisiones de selección' }));
  const totals = new Map();
  for (const [i, m] of messages.entries()) {
    if (m.role === 'user') continue;
    const label = m.mode === 'doble' ? 'Doble (conjunto)' : m.served || m.model || 'Otro';
    const value = Number.isFinite(m.cost) ? m.cost : 0;
    totals.set(label, (totals.get(label) || 0) + value);
    panel.append(el('p', { textContent: '#' + (i+1) + ' · ' + label + ' · ' + money(value) + (m.reason ? ' · ' + m.reason : '') }));
  }
  for (const [name, total] of totals) panel.append(el('p', { textContent: name + ' · ' + money(total) }));
  panel.append(el('small', { textContent: 'Solo respuestas actuales. El total del chat puede incluir versiones anteriores y tareas auxiliares.' }));
  return panel;
}

function openCap(reason) {
  const spent = chat ? chat.spent : 0;
  const box = numberInput(chat ? chat.cap : app.settings.default_cap, 0.05, 1000, 0.05);
  return new Promise(done => {
    showDialog(reason || 'Tope de gasto de este chat',
      el('p', { textContent: app.demo ? `Llevas ${spending(spent)} en este chat. En la demo no se paga nada: sirve para ver cómo funciona el tope.`
        : `Llevas ${money(spent)} en este chat. El gasto es una estimación con los precios públicos; la factura exacta está en la web de cada proveedor.` }),
      costHistory(chat ? chat.messages : []),
      form([field('Tope, en $', '', box)], 'Guardar', async () => {
        if (chat) Object.assign(chat, await api('/conversations/' + chat.id, 'PATCH', { cap: +box.value }));
        else { await api('/settings', 'POST', { default_cap: +box.value }); await loadState(); }
        drawMeters(); done(true); dialog.close();
      }));
    dialog.addEventListener('close', () => done(false), { once: true });
  });
}

function askToContinue(data) {
  return new Promise(done => {
    showDialog('¿Sigues con este chat?',
      el('p', { textContent: `Ya has gastado unos ${spending(data.spent)} de un tope de ${money(data.cap)}.` }),
      el('div', { class: 'buttons' },
        el('button', { class: 'primary', textContent: 'Seguir', onclick: () => { done(true); dialog.close(); } }), closeButton('Parar aquí')));
    dialog.addEventListener('close', () => done(false), { once: true });
  });
}

// ── Memoria ─────────────────────────────────────────────────────────────────

const MEMORY_MODES = { preguntar: 'Preguntarme antes de guardar', automatica: 'Guardar sola y avisarme', apagada: 'Apagada: ni guarda ni usa recuerdos' };

async function openMemory() {
  let data;
  try { data = await api('/memory'); } catch (e) { return toast(e.message); }
  drawPending(data);
  const error = el('p', { class: 'error', hidden: true });
  const act = (path, method, body) => async () => {
    try { await api(path, method, body && body()); openMemory(); } catch (e) { error.textContent = e.message; error.hidden = false; }
  };
  const row = (item, pending) => {
    const box = el('input', { value: item.text, maxLength: 300, 'aria-label': 'Recuerdo' });
    if (!pending) box.onchange = act('/memory/' + item.id, 'PATCH', () => ({ text: box.value }));
    const accept = async () => {
      try {
        if (box.value !== item.text) await api('/memory/' + item.id, 'PATCH', { text: box.value });
        await api('/memory/' + item.id, 'POST'); openMemory();
      } catch (e) { error.textContent = e.message; error.hidden = false; }
    };
    return el('li', {}, box, pending && el('button', { textContent: 'Guardar', onclick: accept }),
      el('button', { textContent: pending ? 'Descartar' : 'Borrar', onclick: act('/memory/' + item.id, 'DELETE') }));
  };
  const how = el('select', { onchange: async () => { await api('/settings', 'POST', { memory_mode: how.value }); await loadState(); toast('Memoria: ' + MEMORY_MODES[how.value].toLowerCase()); } },
    ...Object.entries(MEMORY_MODES).map(([value, textContent]) => el('option', { value, textContent, selected: value === app.settings.memory_mode })));
  const add = el('input', { placeholder: 'Por ejemplo: prefiero respuestas cortas', maxLength: 300, 'aria-label': 'Añadir un recuerdo' });
  const clear = el('button', { textContent: 'Borrar todo', onclick: () => clear.dataset.sure ? act('/memory', 'DELETE')() : (clear.dataset.sure = '1', clear.textContent = 'Pulsa otra vez para borrar todo') });
  showDialog('Memoria',
    el('p', { textContent: 'Lo que NeoChat recuerda de ti en todos los chats. Se guarda en tu ordenador y se envía al modelo con cada mensaje.' }),
    field('Cuando detecte algo útil', '', how),
    data.pending.length > 0 && el('h3', { textContent: 'Por aprobar' }),
    data.pending.length > 0 && el('ul', { class: 'memory' }, ...data.pending.map(i => row(i, true))),
    el('h3', { textContent: 'Guardado' }),
    data.items.length ? el('ul', { class: 'memory' }, ...data.items.map(i => row(i, false))) : el('p', { textContent: 'Todavía no hay nada.' }),
    el('form', { class: 'memory', onsubmit: e => { e.preventDefault(); act('/memory', 'POST', () => ({ text: add.value }))(); } },
      el('ul', { class: 'memory' }, el('li', {}, add, el('button', { textContent: 'Añadir' })))),
    error, el('div', { class: 'buttons' }, closeButton(), data.items.length + data.pending.length > 0 && clear));
}

function drawPending(data) {
  $('pendingCount').hidden = !data.pending.length;
  $('pendingCount').textContent = data.pending.length;
}

function memoryCard(ev) {
  if (!ev.pending) {
    const card = el('div', { class: 'warning' }, 'He recordado: ' + ev.items.map(i => i.text).join(' '));
    card.append(el('div', {}, el('button', { textContent: 'Olvidar', onclick: async () => {
      for (const i of ev.items) await api('/memory/' + i.id, 'DELETE');
      card.remove(); toast('Olvidado');
    } })));
    return card;
  }
  return el('div', {}, ...ev.items.map(item => {
    const decide = method => async () => {
      try { drawPending(await api('/memory/' + item.id, method)); card.remove(); toast(method === 'POST' ? 'Guardado en la memoria' : 'Descartado'); }
      catch (e) { toast(e.message); }
    };
    const card = el('div', { class: 'warning' }, '¿Lo recuerdo para otros chats? ' + item.text,
      el('div', {}, el('button', { textContent: 'Guardar', onclick: decide('POST') }), el('button', { textContent: 'Descartar', onclick: decide('DELETE') })));
    return card;
  }));
}

// ── Lista de chats ──────────────────────────────────────────────────────────

async function loadList() {
  const { conversations } = await api('/conversations');
  $('chatList').replaceChildren(...conversations.map(c => {
    const remove = el('button', { class: 'remove', textContent: 'Borrar', 'aria-label': `Borrar ${c.title}`, onclick: async () => {
      if (!remove.classList.contains('sure')) {
        remove.classList.add('sure'); remove.textContent = '¿Seguro?';
        return setTimeout(() => { remove.classList.remove('sure'); remove.textContent = 'Borrar'; }, 3000);
      }
      try { await api('/conversations/' + c.id, 'DELETE'); if (chat && chat.id === c.id) newChat(); await loadList(); }
      catch (e) { toast(e.message); }
    } });
    return el('div', { class: 'chat' + (chat && chat.id === c.id ? ' active' : '') },
      el('button', { class: 'open', textContent: c.title, title: c.title, onclick: () => openChat(c.id) }), remove);
  }));
  if (!conversations.length) $('chatList').append(el('p', { textContent: 'Tus chats aparecerán aquí.' }));
  $('openMerge').disabled = conversations.length < 2;
  return conversations;
}

async function openChat(id) {
  const ticket = ++opening;
  try {
    const data = await api('/conversations/' + id);
    if (ticket !== opening) return;
    chat = data; live = null; closeMenu(); drawThread(); loadList();
    if (data.busy) {           // sigue respondiendo en segundo plano: se vuelve a mirar hasta que acabe
      live = { box: el('div', { class: 'answer' }, el('div', { class: 'waiting', textContent: 'Terminando la respuesta' })), background: true };
      thread.append(live.box); drawSend();
      setTimeout(() => ticket === opening && openChat(id), 2500);
    }
  } catch (e) { toast(e.message); }
}

function newChat() { opening++; chat = null; live = null; closeMenu(); drawThread(); loadList(); input.focus(); }

async function openMerge() {
  const list = await loadList();
  const pick = i => el('select', {}, ...list.map((c, n) => el('option', { value: c.id, textContent: c.title, selected: n === i })));
  const a = pick(0), b = pick(1);
  const who = el('select', {}, ...app.models.filter(m => app.ready[m.provider]).map(m => el('option', { value: m.id, textContent: m.name, selected: m.id === app.defaults[m.provider] })));
  showDialog('Fusionar dos chats',
    el('p', { textContent: 'Un modelo junta lo mejor de los dos en un chat nuevo y puedes seguir desde ahí. Los originales no cambian.' }),
    form([field('Primer chat', '', a), field('Segundo chat', '', b), field('Modelo que los junta', '', who)], 'Fusionar', async () => {
      if (a.value === b.value) throw new Error('Elige dos chats distintos.');
      dialog.close(); newChat();
      run({ merge: [a.value, b.value], mode: 'manual', model: who.value });
    }));
}

// ── Dibujar la conversación ─────────────────────────────────────────────────

function fileLinks(list) {
  return list && list.length ? el('div', { class: 'files' }, ...list.map(f => el('a', { href: '/file/' + f.id, textContent: f.name, download: f.name }))) : null;
}

const userNode = m => el('div', { class: 'user' }, el('div', {}, m.text, fileLinks(m.files)));

function answerNode(m, { last = false, nested = false } = {}) {
  const info = model(m.model), double = Boolean(m.originals) && m.note == null;
  const who = double ? el('b', { textContent: 'Claude y GPT' }) : el('b', { textContent: info.name });
  const detail = double ? `, juntado por ${info.name}` : m.served ? `, respondido por ${m.served}` : m.reason ? `. ${m.reason}` : '';
  const node = el('article', { class: 'answer ' + (double ? 'doble' : info.provider) },
    el('div', { class: 'by' }, ...demoTag(), who, detail),
    m.note && el('div', { class: 'warning', textContent: m.note }),
    m.text && markdown(m.text), !nested && fileLinks(m.files),
    m.cut && el('div', { class: 'warning', textContent: 'Respuesta cortada por longitud o por el tope de gasto. Escribe «continúa» para seguir.' }),
    m.stopped && !m.originals && el('div', { class: 'by', textContent: 'Respuesta detenida.' }));
  if (m.sources && m.sources.length) {
    node.append(el('details', {}, el('summary', { textContent: `Fuentes (${m.sources.length})` }),
      el('ol', {}, ...m.sources.filter(s => /^https?:\/\//i.test(s.url)).map(s => el('li', {}, el('a', { href: s.url, textContent: s.title, target: '_blank', rel: 'noopener noreferrer' }))))));
  }
  if (nested) return node;
  if (m.recalled && m.recalled.length) {
    node.append(el('details', {}, el('summary', { textContent: `Detalles recuperados del chat (${m.recalled.length})${m.recalled[0].by === 'palabras' ? ', solo por palabras' : ''}` }),
      el('ol', {}, ...m.recalled.map(r => el('li', { textContent: `Mensaje ${r.message}, ${r.who}: «${r.text}»` })))));
  }
  if (m.originals) {
    node.append(el('details', {}, el('summary', { textContent: 'Ver qué dijo cada uno' }), ...m.originals.map(o => answerNode(o, { nested: true }))));
  }
  if (m.previous) {
    node.append(el('details', {}, el('summary', { textContent: `Respuestas anteriores (${m.previous.length})` }), ...m.previous.map(o => answerNode(o, { nested: true }))));
  }
  const actions = el('div', { class: 'actions' }, el('button', { textContent: 'Copiar', onclick: async () => {
    try { await navigator.clipboard.writeText(m.text); toast('Copiado'); } catch { toast('El navegador no deja copiar. Selecciona el texto.'); }
  } }));
  if (last) actions.append(redoSelect());
  actions.append(el('span', { textContent: spending(m.cost || 0) }));
  node.append(actions);
  return node;
}

function redoSelect() {
  const select = el('select', { 'aria-label': 'Repetir la respuesta con otro modelo' }, el('option', { value: '', textContent: 'Repetir con…' }),
    ...app.models.filter(m => app.ready[m.provider]).map(m => el('option', { value: m.id, textContent: m.name })),
    bothReady() && el('option', { value: 'doble', textContent: 'Los dos a la vez' }));
  select.onchange = () => run(select.value === 'doble' ? { redo: true, ...currentMode('doble') } : { redo: true, mode: 'manual', model: select.value });
  return select;
}

function drawThread() {
  const nodes = [], messages = chat ? chat.messages : [];
  messages.forEach((m, i) => {
    if (chat.summary && chat.summary.count === i) nodes.push(summaryNode(chat.summary));
    nodes.push(m.role === 'user' ? userNode(m) : answerNode(m, { last: i === messages.length - 1 }));
  });
  if (messages.length && messages.at(-1).role === 'user' && !chat.busy) nodes.push(retryNode('Este mensaje se quedó sin respuesta.'));
  if (!messages.length) nodes.push(startNode());
  thread.replaceChildren(...nodes);
  $('title').textContent = chat ? chat.title : 'Chat nuevo';
  $('title').disabled = !chat;
  drawMeters(); drawSend();
  thread.scrollTop = messages.length ? thread.scrollHeight : 0;
}

const summaryNode = s => el('details', { class: 'divider' }, el('summary', { textContent: 'Lo de arriba está comprimido: los modelos reciben este resumen' }), markdown(s.text));

function retryNode(text, needs) {
  const again = () => run({ redo: true, ...currentMode() });
  return el('div', { class: 'warning bad' }, text, el('div', {}, el('button', { textContent: 'Repetir', onclick: again }),
    needs === 'cap' && el('button', { textContent: 'Cambiar el tope', onclick: async () => { if (await openCap()) again(); } })));
}

function startNode() {
  const rows = [['Automático', 'Elige el modelo más adecuado para cada mensaje y te dice por qué.'],
    ['Doble', 'Claude y GPT responden a la vez y recibes una sola respuesta con lo mejor de las dos.'],
    ['Claude o GPT', 'Hablas con el modelo que tú elijas.']];
  return el('div', { class: 'start' }, el('h2', { textContent: 'Una conversación, dos modelos' }),
    el('dl', {}, ...rows.flatMap(([a, b]) => [el('dt', { textContent: a }), el('dd', { textContent: b })])),
    app.demo && el('div', { class: 'examples' }, el('h3', { textContent: 'Prueba con un ejemplo' }), ...app.demo.map(d =>
      el('button', { onclick: () => { setMode(d.mode); run({ text: d.text, files: [], ...currentMode() }); } }, d.title, el('small', { textContent: d.text })))),
    !anyReady() && el('div', { class: 'buttons' }, el('button', { class: 'primary', textContent: 'Conectar mis modelos', onclick: openSetup })));
}

function drawMeters() {
  const used = chat ? chat.context || 0 : 0, max = app.settings.compress_at, part = Math.min(100, Math.round(used / max * 100));
  $('contextText').textContent = `Contexto ${part} %`;
  $('contextBar').style.width = part + '%';
  $('contextMeter').disabled = !chat || Boolean(live);
  const cap = chat ? chat.cap : app.settings.default_cap;
  $('costText').textContent = `${money(chat ? chat.spent : 0)} de ${money(cap)}`;
}

function drawSend() {
  $('send').textContent = live ? 'Detener' : 'Enviar';
  $('send').disabled = live ? Boolean(live.stopping) : uploading > 0;
  for (const s of thread.querySelectorAll('.actions select, .warning.bad button')) s.disabled = Boolean(live);
}

// ── Quién responde ──────────────────────────────────────────────────────────

function drawMode() {
  if ((mode === 'doble' && !bothReady()) || (app.ready[mode] === false && anyReady())) mode = 'auto';
  for (const b of document.querySelectorAll('[data-mode]')) {
    const m = b.dataset.mode, off = m === 'doble' ? !bothReady() : m !== 'auto' && !app.ready[m];
    b.setAttribute('aria-checked', m === mode);
    b.tabIndex = m === mode ? 0 : -1;
    b.disabled = anyReady() && off;
    b.title = off ? 'Añade la API key que falta en Ajustes' : '';
  }
  const select = $('model');
  select.hidden = mode === 'auto';
  if (mode === 'doble') {
    select.replaceChildren(...Object.entries(app.pairs).map(([value, p]) => el('option', { value, textContent: p.name, selected: value === (picked.doble || 'equilibrado') })));
  } else if (mode !== 'auto') {
    select.replaceChildren(...app.models.filter(m => m.provider === mode).map(m => el('option', { value: m.id, textContent: m.name, selected: m.id === (picked[mode] || app.defaults[mode]) })));
  }
  const pair = app.pairs[select.value];
  $('modeHint').textContent = mode === 'auto' ? 'Elige el modelo por ti' : mode === 'doble' ? 'Tarda y cuesta unas 3 o 4 veces más' : '';
  select.title = mode === 'doble' && pair ? `${model(pair.claude).name} y ${model(pair.gpt).name}` : mode !== 'auto' ? 'Bueno para ' + model(select.value).for : '';
}

function setMode(next) { mode = next; localStorage.setItem('modo', mode); drawMode(); }

function currentMode(which = mode) {
  if (which === 'auto') return { mode: 'auto' };
  if (which === 'doble') return { mode: 'doble', pair: picked.doble || 'equilibrado' };
  return { mode: 'manual', model: picked[which] || app.defaults[which] };
}

// ── Enviar y recibir ────────────────────────────────────────────────────────

async function send() {
  const text = input.value.trim();
  if (live || uploading || (!text && !files.length)) return;
  if (!anyReady()) return openSetup();
  const sent = files;
  const ok = await run({ text, files: sent.map(f => f.id), ...currentMode() }, () => {
    input.value = ''; files = []; drawChips(); grow();
  });
  if (!ok) input.focus();
}

/** Pide una respuesta. Devuelve false si el servidor no la ha aceptado. */
async function run(request, accepted = () => {}) {
  if (live) return false;
  const ticket = opening;
  const tools = { web: $('web').ariaPressed === 'true', docs: $('docs').ariaPressed === 'true' };
  const payload = { conversation_id: chat ? chat.id : null, ...tools, ...request };
  live = { stopping: false }; drawSend();
  let res;
  try {
    for (;;) {
      res = await fetch('/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
      if (res.ok) break;
      const err = await res.json().catch(() => ({}));
      if (err.needs === 'ack' && await askToContinue(err)) { payload.ack = true; continue; }
      if (err.needs === 'cap' && await openCap('Este chat ha llegado a su tope')) continue;
      live = null; drawThread();
      if (!err.needs) toast(err.error || 'No se ha podido enviar. Repite.');
      return false;
    }
  } catch {
    live = null; drawThread(); toast('NeoChat no responde. Comprueba que su ventana sigue abierta.');
    return false;
  }
  accepted();
  await receive(res, ticket, Boolean(request.redo));
  return true;
}

async function receive(res, ticket, redo) {
  const view = liveView();
  live = { ...live, ...view };
  const mine = live;
  let error = null, needs = null;
  const extras = [];
  const here = () => ticket === opening;    // si has cambiado de chat, sigue sin dibujarse
  const handle = ev => {
    if (ev.type === 'start') {
      mine.id = ev.conversation_id;
      if (!here()) return;
      if (!chat) chat = { id: ev.conversation_id, title: ev.title, messages: [], spent: 0, cap: app.settings.default_cap, context: 0, summary: null };
      if (ev.message) chat.messages.push(ev.message);
      if (redo && chat.messages.at(-1).role === 'assistant') thread.lastElementChild.remove();
      chat.busy = true; if (!redo) drawThread(); else thread.querySelector('.warning.bad')?.remove();
      thread.append(view.box); drawSend(); thread.scrollTop = thread.scrollHeight; loadList();
    } else if (!here()) { /* nada que dibujar */ }
    else if (ev.type === 'compressed') { chat.summary = { text: ev.summary, count: ev.count }; chat.context = ev.context; drawMeters(); extras.push(() => toast('Conversación comprimida. El chat completo sigue guardado.')); }
    else if (ev.type === 'answer') {
      if (redo && chat.messages.at(-1).role === 'assistant') chat.messages.pop();
      chat.messages.push(ev.message); chat.spent = ev.spent; chat.context = ev.context;
      view.finish(answerNode(ev.message, { last: true })); drawMeters();
    } else if (ev.type === 'memory') { extras.push(() => { thread.append(memoryCard(ev)); refreshPending(); }); }
    else if (ev.type === 'error') { error = ev.message; needs = ev.needs; }
    else if (ev.type === 'done') { chat.spent = ev.spent; }
    else view.handle(ev);
  };
  try {
    const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = '';
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += value;
      const parts = buffer.split('\n\n');
      buffer = parts.pop();
      for (const part of parts) if (part.startsWith('data: ')) handle(JSON.parse(part.slice(6)));
    }
  } catch (e) { console.error(e); error = 'Se ha perdido la conexión con NeoChat. Vuelve a abrir el chat para ver si la respuesta se guardó.'; }
  if (!here()) { loadList(); return; }
  live = null;
  if (chat) { chat.busy = false; }
  drawThread();
  if (error) {
    thread.querySelector('.warning.bad')?.remove();
    thread.append(chat && chat.messages.at(-1)?.role === 'user' ? retryNode(error, needs) : el('div', { class: 'warning bad', textContent: error }));
  }
  extras.forEach(f => f());
  thread.scrollTop = thread.scrollHeight;
  loadList();
}

/** Lo que se ve mientras se escribe la respuesta. */
function liveView() {
  const status = el('div', { class: 'waiting', textContent: 'Pensando' });
  const by = el('div', { class: 'by' }), body = el('div'), halves = {};
  const box = el('article', { class: 'answer' }, by, status, body);
  const texts = { final: '' }, dirty = new Set();
  let frame = 0;
  const paint = () => {
    frame = 0;
    const stick = thread.scrollHeight - thread.scrollTop - thread.clientHeight < 90;
    for (const who of dirty) (who === 'final' ? body : halves[who].body).replaceChildren(markdown(texts[who]));
    dirty.clear();
    if (stick) thread.scrollTop = thread.scrollHeight;
  };
  return {
    box,
    finish: node => { cancelAnimationFrame(frame); box.replaceWith(node); },
    handle(ev) {
      if (ev.who === 'summary') return;
      const half = halves[ev.who];
      if (ev.type === 'text') {
        if (!half && ev.who !== 'final') return;
        texts[ev.who] = (texts[ev.who] || '') + ev.text;
        if (half) half.status.textContent = 'Escribiendo'; else status.hidden = true;
        dirty.add(ev.who);
        if (!frame) frame = requestAnimationFrame(paint);
      } else if (ev.type === 'status') {
        (half ? half.status : status).textContent = ev.text;
        if (!half) status.hidden = false;
      } else if (ev.type === 'model') {
        const m = model(ev.model);
        if (Object.keys(halves).length) status.textContent = `${m.name} está juntando las dos respuestas`;
        else {
          box.className = 'answer ' + m.provider;
          by.replaceChildren(...demoTag(), el('b', { textContent: m.name }), ev.reason ? `. ${ev.reason}` : '');
          status.textContent = 'Pensando';
        }
        status.hidden = false;
      } else if (ev.type === 'double') {
        box.className = 'answer doble';
        by.replaceChildren(...demoTag(), el('b', { textContent: 'Claude y GPT' }));
        status.textContent = 'Responden los dos a la vez';
        const list = Object.entries(ev.models).map(([who, id]) => {
          halves[who] = { status: el('span', { class: 'waiting', textContent: 'Pensando' }), body: el('div') };
          return el('details', {}, el('summary', {}, model(id).name + ': ', halves[who].status), el('div', { class: 'answer ' + who }, halves[who].body));
        });
        box.append(...list);
      } else if (ev.type === 'half' && half) {
        half.status.className = ''; half.status.textContent = ev.problem || 'listo';
      }
    },
  };
}

async function refreshPending() { try { drawPending(await api('/memory')); } catch { /* se verá al abrir la memoria */ } }

async function stop() {
  const id = live.id || (chat && chat.id);
  if (!id) return;
  live.stopping = true; drawSend();
  try { await api('/stop/' + id, 'POST'); } catch { /* ya había terminado */ }
}

async function compress() {
  if (!chat || live) return;
  live = { stopping: false }; drawSend(); drawMeters();
  let res;
  try {
    res = await fetch('/compress/' + chat.id, { method: 'POST' });
    if (!res.ok) throw new Error((await res.json()).error);
  } catch (e) { live = null; drawSend(); drawMeters(); return toast(e.message); }
  await receive(res, opening, false);
}

// ── Adjuntos ────────────────────────────────────────────────────────────────

function drawChips() {
  $('chips').hidden = !files.length && !uploading;
  $('chips').replaceChildren(...files.map(f => el('span', { class: 'chip' }, f.name,
    el('button', { type: 'button', textContent: '×', 'aria-label': `Quitar ${f.name}`, onclick: () => { files = files.filter(x => x !== f); drawChips(); } }))),
  uploading > 0 && el('span', { class: 'chip' }, 'Adjuntando…') || '');
  drawSend();
}

async function attach(list) {
  for (const file of list) {
    if (files.length + uploading >= 10) { toast('Puedes adjuntar 10 archivos por mensaje.'); break; }
    uploading++; drawChips();
    const data = new FormData();
    data.append('file', file);
    try {
      const res = await fetch('/upload', { method: 'POST', body: data });
      const out = await res.json();
      if (res.ok) files.push(out); else toast(out.error);
    } catch { toast(`No se ha podido adjuntar «${file.name}».`); }
    uploading--; drawChips();
  }
}

// ── Arranque ────────────────────────────────────────────────────────────────

function grow() { input.style.height = 'auto'; input.style.height = input.scrollHeight + 'px'; }
function closeMenu() { document.body.classList.remove('menu-open'); $('veil').hidden = true; }
async function loadState() { app = await api('/state'); $('demo').hidden = !app.demo; drawMode(); drawMeters(); }

$('composer').onsubmit = e => { e.preventDefault(); live ? stop() : send(); };
input.oninput = grow;
input.onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(); } };
input.onpaste = e => { if (e.clipboardData.files.length) { e.preventDefault(); attach(e.clipboardData.files); } };
$('attach').onclick = () => $('fileInput').click();
$('fileInput').onchange = e => { attach([...e.target.files]); e.target.value = ''; };
const box = document.querySelector('.box');
document.ondragover = e => { e.preventDefault(); box.classList.add('drop'); };
document.ondragleave = e => { if (!e.relatedTarget) box.classList.remove('drop'); };
document.ondrop = e => { e.preventDefault(); box.classList.remove('drop'); attach(e.dataTransfer.files); };
for (const id of ['web', 'docs']) $(id).onclick = () => { $(id).ariaPressed = $(id).ariaPressed === 'true' ? 'false' : 'true'; };
document.querySelectorAll('[data-mode]').forEach(b => { b.onclick = () => setMode(b.dataset.mode); });
document.querySelector('.modes').onkeydown = e => {
  const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key], all = [...document.querySelectorAll('[data-mode]:not(:disabled)')];
  if (!step || !all.includes(document.activeElement)) return;
  const next = all[(all.indexOf(document.activeElement) + step + all.length) % all.length];
  setMode(next.dataset.mode); next.focus();
};
$('model').onchange = e => {
  picked[mode] = e.target.value;
  localStorage.setItem(mode === 'doble' ? 'pareja' : mode, e.target.value); drawMode();
};
$('newChat').onclick = newChat;
$('openMerge').onclick = openMerge;
$('openMemory').onclick = openMemory;
$('openSettings').onclick = openSettings;
$('contextMeter').onclick = compress;
$('costMeter').onclick = () => openCap();
$('menu').onclick = () => { document.body.classList.add('menu-open'); $('veil').hidden = false; };
$('veil').onclick = closeMenu;
$('title').onclick = () => {
  const name = el('input', { value: chat.title, maxLength: 60, required: true });
  showDialog('Cambiar el nombre', form([field('Nombre del chat', '', name)], 'Guardar', async () => {
    chat.title = (await api('/conversations/' + chat.id, 'PATCH', { title: name.value })).title;
    $('title').textContent = chat.title; dialog.close(); loadList();
  }));
};

(async () => {
  try {
    await loadState(); drawThread(); await loadList(); refreshPending();
    if (!anyReady()) openSetup();
  } catch (e) { thread.textContent = e.message; }
})();
