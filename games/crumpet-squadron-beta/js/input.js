// Crumpet Squadron Beta. Produced by Jack Orville Rose Jr. Hands: keyboard, mouse, any controller, and touch. Nothing here knows the rules.
import { D, save } from './save.js'; const O = D.opt;
export const ACTIONS = [ // id, name, keys in version 1.0, controller buttons in version 1.0
  ['up', 'Climb and loop', ['ArrowUp', 'KeyW'], ['b12']], ['dn', 'Dive', ['ArrowDown', 'KeyS'], ['b13']], ['lf', 'Left: faster, or turn round', ['ArrowLeft', 'KeyA'], ['b14']], ['rt', 'Right: faster, or turn round', ['ArrowRight', 'KeyD'], ['b15']],
  ['fire', 'Guns', ['Space', 'KeyJ', 'KeyZ'], ['b0', 'b7']], ['bomb', 'Bomb', ['Enter', 'KeyB', 'KeyK', 'KeyX'], ['b2', 'b1']], ['slow', 'Slow down', ['ShiftLeft', 'ShiftRight'], ['b6', 'b4']],
  ['skip', 'Finish here, once the orders are done', ['KeyH'], ['b8']], ['look', '1994 look', ['KeyV'], ['b3']], ['pause', 'Pause', ['Escape', 'KeyP'], ['b9']],
];
export const MENU = [['ok', 'Choose', ['b0']], ['back', 'Back', ['b1']], ['prev', 'Page left', ['b4']], ['next', 'Page right', ['b5']]];
export const keysOf = a => (D.keys && D.keys[a]) || ACTIONS.find(q => q[0] === a)[2];
let padId = ''; const padDef = a => (ACTIONS.find(q => q[0] === a) || MENU.find(q => q[0] === a)).at(-1); export const padOf = a => (D.pads[padId] && D.pads[padId][a]) || padDef(a);
export const setKey = (a, i, code) => { D.keys ||= {}; for (const q of ACTIONS) { const L = keysOf(q[0]); if (L.includes(code) && q[0] !== a) D.keys[q[0]] = L.filter(c => c !== code); } const L = [...keysOf(a)]; L[i] = code; D.keys[a] = [...new Set(L.filter(Boolean))]; save(); };
export const clearKeys = () => { D.keys = null; save(); }, setPad = (a, L) => { (D.pads[padId] ||= {})[a] = L; save(); }, clearPad = () => { delete D.pads[padId]; save(); };
/* what the player is holding */
export const H = { dev: matchMedia('(pointer:coarse)').matches && !matchMedia('(any-pointer:fine)').matches ? 'touch' : 'keys', pad: null, padName: '', raw: null };
const K = new Set(); let tap = {}; export const ptr = { x: 0, y: 0, l: 0, on: 0 }, tc = { x: 0, y: 0, on: 0, fire: 0 }; let firing = false; const subs = []; export const onDev = f => subs.push(f);
export function dev(d) { if (H.dev === d) return; H.dev = d; document.body.classList.toggle('touch', d === 'touch'); document.body.dataset.dev = d; subs.forEach(f => f(d)); }
document.body.classList.toggle('touch', H.dev === 'touch'); document.body.dataset.dev = H.dev;
export const clear = () => { K.clear(); tap = {}; ptr.l = 0; tc.fire = 0; tc.on = 0; firing = false; stale = true; };
export const is = (a, code) => keysOf(a).includes(code); const held = a => keysOf(a).some(c => K.has(c));
export const down = code => { K.add(code); if (is('bomb', code)) tap.bomb = 1; if (is('fire', code)) tap.fire = 1; }, upKey = code => K.delete(code), press = a => { tap[a] = 1; };
/* controllers: standard ones by number, anything else by what the player showed us */
let stale = false, prev = {}, best = null; const ZONE = .5;
const raw = g => { const o = {}; g.buttons.forEach((b, i) => { o['b' + i] = typeof b === 'object' ? Math.max(b.value, b.pressed ? 1 : 0) : b; }); g.axes.forEach((v, i) => { if (Math.abs(v) <= 1.01) { o['a' + i + '+'] = Math.max(0, v); o['a' + i + '-'] = Math.max(0, -v); } }); return o; };
export function family(id = padId) { if (/sony|playstation|dualshock|dualsense|054c/i.test(id)) return 'shapes'; if (/nintendo|switch|joy-?con|pro controller|057e/i.test(id)) return 'swap'; return 'letters'; }
export const glyphs = () => O.glyph === 'auto' ? (H.dev === 'pad' ? family() : 'keys') : O.glyph;
export function poll() { // returns null, or { x, y, m, on(a), hit(a), any }
  let L = []; try { L = [...(navigator.getGamepads ? navigator.getGamepads() : [])].filter(g => g && g.connected && (g.buttons.length > 3 || g.axes.length > 1)); } catch (e) { } if (window.CSPAD) L.push(window.CSPAD);
  if (!L.length) { if (H.pad) { H.pad = null; H.raw = null; best = null; H.lost = true; } return null; }
  for (const g of L) if (g !== best && raw(g) && g.buttons.some(b => b.pressed)) { if (!best || best.id !== g.id || best.index !== g.index) prev = {}; best = g; } if (!best || !L.some(g => g.index === best.index && g.id === best.id)) best = L[0]; else best = L.find(g => g.index === best.index && g.id === best.id);
  const g = best; H.pad = g; H.lost = false; if (padId !== g.id) { padId = g.id; H.padName = g.id; prev = {}; stale = true; } const r = H.raw = raw(g), v = a => Math.max(0, ...padOf(a).map(c => r[c] || 0)), lim = a => padOf(a).some(c => c === 'b6' || c === 'b7') ? O.trig : ZONE; const ax = O.stick === 'right' ? [2, 3] : [0, 1], sx = g.axes[ax[0]] || 0, sy = g.axes[ax[1]] || 0, m0 = Math.hypot(sx, sy), z = O.dead, m = m0 < z ? 0 : Math.min(1, (m0 - z) / Math.max(.05, O.sens - z)), x = m ? sx / m0 : 0, y = m ? -sy / m0 : 0;
  const now = {}; for (const [a] of [...ACTIONS, ...MENU]) now[a] = v(a) >= lim(a); const P = prev, was = stale; if (stale && !Object.values(now).some(Boolean) && m < .2) stale = false; prev = now; const live = !was || !stale;
  const any = Object.entries(r).some(([k, q]) => k[0] === 'b' && q > .5); if ((any && !P.any) || m > .5) dev('pad'); now.any = any; now.stick = m > .5;
  return { x, y, m: live ? m : 0, on: a => live && now[a], hit: a => live && now[a] && !P[a], any: live && any && !P.any, menuDir: now.up || y > .6 && m > .5 ? 'up' : now.dn || y < -.6 && m > .5 ? 'down' : now.lf || x < -.6 && m > .5 ? 'left' : now.rt || x > .6 && m > .5 ? 'right' : '', live };
}
export function rumble(k, ms) {window.Rumble&&Rumble.phone(k,ms); if (H.dev !== 'pad' || !O.rumble) return; const g = H.pad, a = g && (g.vibrationActuator || (g.hapticActuators && g.hapticActuators[0])); if (!a) return; try { if (a.playEffect) a.playEffect('dual-rumble', { duration: ms, strongMagnitude: Math.min(1, k * O.rumble), weakMagnitude: Math.min(1, k * .6 * O.rumble) }); else a.pulse(k * O.rumble, ms); } catch (e) { } }
/* one frame of flying. The numbers handed to the rules are the same ones version 1.0 used */
export function flyInput(g, project, P) {
  const inv = O.invert ? -1 : 1, I = { pitch: 0, dir: 0, fire: held('fire') || !!(ptr.l && O.steer === 'mouse') || !!tc.fire, bomb: !!tap.bomb || held('bomb'), slow: held('slow'), aim: null, skip: !!tap.skip };
  I.pitch = (held('up') ? 1 : 0) - (held('dn') ? 1 : 0); I.dir = (held('rt') ? 1 : 0) - (held('lf') ? 1 : 0); let fireTap = tap.fire; tap = {};
  if (g) { if (g.on('fire')) I.fire = true; if (g.hit('fire')) fireTap = 1; if (g.on('slow')) I.slow = true; if (g.hit('bomb')) I.bomb = true; I.pitch += (g.on('up') ? 1 : 0) - (g.on('dn') ? 1 : 0); I.dir += (g.on('rt') ? 1 : 0) - (g.on('lf') ? 1 : 0); if (g.m > 0 && !g.on('up') && !g.on('dn')) { I.aim = Math.atan2(g.y * inv, g.x); I.gas = g.m >= 1 ? 1 : 0; } }
  if (tc.on) { I.aim = Math.atan2(tc.y * inv, tc.x); I.gas = Math.hypot(tc.x, tc.y) > .9 ? 1 : 0; } if (tc.fireTap) { fireTap = 1; tc.fireTap = 0; }
  if (O.steer === 'mouse' && ptr.on && H.dev === 'mouse') { const [x, y] = project(P.x, P.y), dx = ptr.x - x, dy = y - ptr.y, d = Math.hypot(dx, dy); if (d > 40) { I.aim = Math.atan2(dy, dx); I.gas = d > innerWidth * .28 ? 1 : 0; } }
  if (O.holdFire === 'tap') { if (fireTap) firing = !firing; I.fire = firing; } else firing = false;
  I.pitch = Math.max(-1, Math.min(1, I.pitch)) * inv; I.dir = Math.max(-1, Math.min(1, I.dir)); I.bombHeld = held('bomb'); return I;
}
/* ---- pictures of buttons, drawn here ---- */
const kn = { ArrowUp: '&#9650;', ArrowDown: '&#9660;', ArrowLeft: '&#9664;', ArrowRight: '&#9654;', Space: 'Space', Enter: 'Enter', ShiftLeft: 'Shift', ShiftRight: 'Shift', Escape: 'Esc', Backspace: 'Back', ControlLeft: 'Ctrl', ControlRight: 'Ctrl', AltLeft: 'Alt', AltRight: 'Alt', Tab: 'Tab', Comma: ',', Period: '.', Slash: '/', Semicolon: ';', Quote: "'", BracketLeft: '[', BracketRight: ']', Minus: '-', Equal: '=', Backquote: '`', Backslash: '\\' };
export const keyName = c => kn[c] || c.replace(/^Key|^Digit/, '').replace(/^Numpad/, 'Pad ');
const FACE = { letters: ['A', 'B', 'X', 'Y'], swap: ['B', 'A', 'Y', 'X'] }, HUE = ['#3f7a3a', '#a8332a', '#2f5f9a', '#c08a1e'];
const SH = ['<path d="M9 9l10 10M19 9L9 19" stroke-width="2.800"/>', '<circle cx="14" cy="14" r="5.800" stroke-width="2.600"/>', '<path d="M8.700 8.700h10.600v10.600H8.700z" stroke-width="2.600"/>', '<path d="M14 7.600l6.200 11H7.800z" stroke-width="2.600"/>'];
export function padPic(c, set = glyphs()) {
  if (set === 'keys') set = 'letters'; const m = /^b(\d+)$/.exec(c); if (!m) { const a = /^a(\d+)([+-])$/.exec(c); return `<i class="gp wide">Stick ${a ? (a[1] < 2 ? 'L' : 'R') + (a[1] % 2 ? (a[2] === '-' ? ' up' : ' down') : (a[2] === '-' ? ' left' : ' right')) : c}</i>`; } const n = +m[1];
  if (n < 4) return `<i class="gp round" style="--h:${HUE[n]}">${set === 'shapes' ? `<svg viewBox="0 0 28 28" fill="none" stroke="#fff" stroke-linecap="round" stroke-linejoin="round">${SH[n]}</svg>` : FACE[set === 'swap' ? 'swap' : 'letters'][n]}</i>`;
  if (n > 11 && n < 16) return `<i class="gp cross"><svg viewBox="0 0 28 28"><path d="M10 3h8v7h7v8h-7v7h-8v-7H3v-8h7z" fill="#4a3a2c" stroke="#fff6df" stroke-width="1"/><path d="${['M10 3h8v7l-4 3-4-3z', 'M10 25h8v-7l-4-3-4 3z', 'M3 10v8h7l3-4-3-4z', 'M25 10v8h-7l-3-4 3-4z'][n - 12]}" fill="#ffcf4a"/></svg></i>`;
  const N = { shapes: ['L1', 'R1', 'L2', 'R2', 'Create', 'Options', 'L3', 'R3'], swap: ['L', 'R', 'ZL', 'ZR', '&minus;', '+', 'LS', 'RS'], letters: ['LB', 'RB', 'LT', 'RT', 'View', 'Menu', 'LS', 'RS'] }[set] || []; return `<i class="gp wide">${N[n - 4] || n + 1}</i>`;
}
const kbd = c => `<kbd>${keyName(c)}</kbd>`;
export function pic(a) { // the picture for an action on whatever is in the player's hands
  const pad = H.dev === 'pad' ? O.glyph !== 'keys' : false; if (a === 'ok') return pad ? padPic(padOf('ok')[0]) : kbd('Enter'); if (a === 'back') return pad ? padPic(padOf('back')[0]) : kbd('Escape'); if (a === 'prev' || a === 'next') return pad ? padPic(padOf(a)[0]) : `<kbd>${a === 'prev' ? 'Q' : 'E'}</kbd>`; if (a === 'move') return pad ? '<i class="gp wide">Stick</i>' : kbd('ArrowUp') + kbd('ArrowDown');
  return pad ? padPic(padOf(a)[0]) : kbd(keysOf(a)[0] || 'Space');
}
