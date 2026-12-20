// (2.10.0) The app's shell, laid out like an Adobe app: a menu bar with every command and its shortcut, a workspace switcher, the
// options bar (the most used commands), a tool bar beside the drawing canvas, panels that fold, and a Home screen (Chief 2026-12-19:
// "make all of fontkit more user friendly for average consumer. set it up like an adobe app (in terms of layout/options/settings/etc.)").
const click = id => () => { const e = $(id); if (e) e.click(); };
const MENUS = [
  ['File', [['Home', '', () => shellHome(true)], ['New font', '', click('b-new')], ['Open\u2026', 'Ctrl+O', click('b-open')], '-',
    ['Save project', 'Ctrl+S', click('b-save')], ['Export .ttf\u2026', 'Ctrl+E', click('b-export')], '-',
    ['Export specimen (full + zip copy)', '', () => { showTab('t-specimen'); setTimeout(() => spExport('both'), 50); }], ['Save preview picture', '', click('p-png')]]],
  ['Edit', [['Undo', 'Ctrl+Z', click('b-undo')], ['Redo', 'Ctrl+Y', click('b-redo')], '-', ['Copy shapes', 'Ctrl+C', click('e-copy')], ['Paste shapes', 'Ctrl+V', click('e-paste')],
    ['Delete points', 'Del', click('e-delpt')], '-', ['Flip left-right', 'H', click('e-fliph')], ['Flip top-bottom', '', click('e-flipv')], ['Reverse contour', '', click('e-rev')]]],
  ['Glyph', [['Add glyph\u2026', '', click('g-add')], ['Copy shape from\u2026', '', click('g-dup')], ['Delete glyph\u2026', '', click('g-del')], '-',
    ['Previous glyph', '[', click('e-prev')], ['Next glyph', ']', click('e-next')], ['Sit on its lines', '', click('e-lines')]]],
  ['Font', [['Font info', '', () => showTab('t-info')], ['Spacing and kerning', '', () => showTab('t-spacing')], ['Run checks', '', () => { showTab('t-checks'); }], '-', ['License', '', () => showTab('t-license')]]],
  ['Specimen', [['Specimen designer', '', () => showTab('t-specimen')], ['Export full + zip copy', '', () => { showTab('t-specimen'); setTimeout(() => spExport('both'), 50); }],
    ['Export full only', '', () => spExport('full')], ['Export zip copy only', '', () => spExport('min')], '-', ['Save design file', '', click('sp-json')], ['Reset design', '', click('sp-reset')]]],
  ['View', [['Fit in view', 'F', click('e-fit')], ['Light / dark mode', '', click('b-theme')], ['Fold all panels', '', () => foldAll(true)], ['Unfold all panels', '', () => foldAll(false)]]],
  ['Help', [['Getting started', '', () => showTab('t-help')], ['Home screen', '', () => shellHome(true)], ['Keyboard shortcuts', '', () => showTab('t-help')], ['About the kit', '', () => showTab('t-license')]]]];
function shellMenus() { const bar = $('menus'); bar.innerHTML = '';
  for (const [name, items] of MENUS) { const m = document.createElement('div'); m.className = 'menu'; const b = document.createElement('button'); b.textContent = name; m.appendChild(b);
    const d = document.createElement('div'); d.className = 'drop';
    for (const it of items) { if (it === '-') { d.appendChild(document.createElement('hr')); continue; } const [l, k, fn] = it, x = document.createElement('button'); x.innerHTML = '<span>' + l + '</span>' + (k ? '<kbd>' + k + '</kbd>' : ''); x.onclick = () => { closeMenus(); fn(); }; d.appendChild(x); }
    m.appendChild(d); b.onclick = e => { e.stopPropagation(); const open = m.classList.contains('open'); closeMenus(); if (!open) m.classList.add('open'); };
    b.onmouseenter = () => { if (document.querySelector('.menu.open') && !m.classList.contains('open')) { closeMenus(); m.classList.add('open'); } }; bar.appendChild(m); }
  document.addEventListener('click', closeMenus); document.addEventListener('keydown', e => { if (e.key === 'Escape') closeMenus(); }); }
function closeMenus() { document.querySelectorAll('.menu.open').forEach(m => m.classList.remove('open')); }
function shellWorkspaces() { const s = $('ws'); s.innerHTML = TABS.map(([id, l]) => '<option value="' + id + '">' + l + '</option>').join(''); s.onchange = () => showTab(s.value); }
function shellTab(id) { const s = $('ws'); if (s) s.value = id; }
function shellToolbar() { document.querySelectorAll('#toolbar button[data-tool]').forEach(b => b.onclick = () => { setTool(b.dataset.tool); });
  const act = { fit: 'e-fit', prev: 'e-prev', next: 'e-next', undo: 'b-undo', redo: 'b-redo' };
  document.querySelectorAll('#toolbar button[data-act]').forEach(b => b.onclick = click(act[b.dataset.act]));
  const orig = setTool; window.setTool = setTool = function (t) { orig(t); document.querySelectorAll('#toolbar button[data-tool]').forEach(b => b.classList.toggle('on', b.dataset.tool === t)); };
  setTool(tool); }
function foldAll(shut) { document.querySelectorAll('#side h3, .panel h3').forEach(h => { if (h.classList.contains('shut') !== shut) h.click(); }); }
function shellPanels() { document.querySelectorAll('#side h3, .panel h3').forEach(h => { h.title = 'Click to fold or unfold';
  h.onclick = () => { h.classList.toggle('shut'); let n = h.nextElementSibling; while (n && n.tagName !== 'H3') { n.style.display = h.classList.contains('shut') ? 'none' : ''; n = n.nextElementSibling; } }; }); }
function shellHome(show) { $('home').classList.toggle('show', !!show);
  let saved = null; try { saved = JSON.parse(localStorage.getItem(LS) || 'null'); } catch (e) { }
  $('h-cont').disabled = !(saved && saved.font); $('h-cont-s').textContent = saved && saved.font ? fullName(saved.font.info) + ' ' + saved.font.info.version : 'Nothing to continue yet.'; }
function shellInit() {
  init(); shellMenus(); shellWorkspaces(); shellToolbar(); spBuild(); shellPanels(); shellTab(showTab.cur || 't-glyphs');
  $('m-home').onclick = () => shellHome(true);
  $('h-new').onclick = () => { shellHome(false); click('b-new')(); }; $('h-open').onclick = () => { shellHome(false); click('b-open')(); };
  $('h-cont').onclick = () => { shellHome(false); showTab('t-glyphs'); }; $('h-spec').onclick = () => { shellHome(false); showTab('t-specimen'); };
  let first = true; try { first = !localStorage.getItem('nitecorp-fontkit-seen'); localStorage.setItem('nitecorp-fontkit-seen', '1'); } catch (e) { }
  shellHome(first);
}
shellInit();
