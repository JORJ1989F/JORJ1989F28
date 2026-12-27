// Crumpet Squadron Beta. Produced by Jack Orville Rose Jr. The barracks ledger, kept in this browser under its own name.
import { TOUR, RIVALS } from './data.js'; import { DEFAULTS, PRESET } from './settings.js';
export const KEY = 'crumpet-squadron-beta-1', WAS = 'crumpet-squadron-1';
export const fresh = (name, face, old) => ({ name, face, old: !!old, coins: 120, plane: 'teacake', paint: { barnaby: 'marrow', dot: 'custard', pemberton: 'mint', sparks: 'marmalade' }[face] || 'marrow', own: ['teacake'], upg: {}, stars: {}, best: {}, medals: [], n: {}, score: 0, wins: 0, flights: 0, crashes: 0, lost: false });
export const D = { v: 1, pilots: [], cur: -1, fame: [], opt: { ...DEFAULTS }, keys: null, pads: {}, ask: true, seen: {} };
const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } } };
export let blocked = false;
const okPilot = p => p && typeof p === 'object' && typeof p.name === 'string' && p.stars && Array.isArray(p.own);
export function load() {
  let j = null; try { j = JSON.parse(store.get(KEY) || 'null'); } catch (e) { console.warn('The save could not be read, so it is kept aside.'); store.set(KEY + '-unreadable', store.get(KEY) || ''); }
  if (j) { Object.assign(D, j); D.opt = { ...DEFAULTS, ...j.opt }; }
  else { // first start: bring pilots over from version 1.0 and leave that save as it is
    let o = null; try { o = JSON.parse(store.get(WAS) || 'null'); } catch (e) { } if (o && Array.isArray(o.pilots)) { D.pilots = o.pilots.filter(okPilot).map(p => JSON.parse(JSON.stringify(p))); D.cur = Math.min(o.cur ?? -1, D.pilots.length - 1); D.fame = Array.isArray(o.fame) ? o.fame.slice(0, 10) : []; const q = o.opt || {}; for (const k of ['music', 'sound', 'diff', 'steer', 'hints', 'old']) if (q[k] !== undefined && typeof q[k] === typeof DEFAULTS[k]) D.opt[k] = q[k]; if (q.calm) D.opt.shake = .2; D.moved = D.pilots.length; } }
  blocked = !store.set(KEY + '-t', '1'); return D;
}
export function save() { return store.set(KEY, JSON.stringify(D)); }
/* a save as a line of text */
const sum = s => { let h = 7; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619) >>> 0; return h.toString(36); };
export function toCode() { const s = JSON.stringify({ p: D.pilots, c: D.cur, f: D.fame }), b = btoa(unescape(encodeURIComponent(s))); return `CRUMPET1.${sum(b)}.${b}`; }
export function fromCode(t) { const m = /^\s*CRUMPET1\.([a-z0-9]+)\.([A-Za-z0-9+/=]+)\s*$/.exec(t.replace(/\s+/g, '')); if (!m || sum(m[2]) !== m[1]) return null; try { const j = JSON.parse(decodeURIComponent(escape(atob(m[2])))); if (!Array.isArray(j.p) || !j.p.every(okPilot)) return null; return j; } catch (e) { return null; } }
export function useCode(j) { D.pilots = j.p; D.cur = Math.min(j.c ?? 0, j.p.length - 1); D.fame = j.f || []; save(); }
export const preset = l => Object.assign(D.opt, PRESET[l]);
export const me = () => D.pilots[D.cur];
export const key = (r, i) => r + i, stars = p => Object.values(p.stars).reduce((a, s) => a + s.filter(Boolean).length, 0), done = (p, r) => TOUR[r].filter((_, i) => p.stars[key(r, i)]).length;
export const open = (p, r) => { const i = RIVALS.findIndex(q => q.id === r); return i === 0 || window.GK_ALL || done(p, RIVALS[i - 1].id) >= 5; }, ready = (p, r, i) => open(p, r) && (i === 0 || window.GK_ALL || !!p.stars[key(r, i - 1)] || (i > 1 && !!p.stars[key(r, i - 2)] && i < 7));
const c = (n, k) => (n[k] || 0);
export const MEDALS = [
  ['first', 'First Crumb', 'Finish a mission', p => p.wins >= 1, '#c3271f', '#f6d46b'], ['butter', 'Butter Cross', 'Make five soft landings', p => c(p.n, 'soft') >= 5, '#f6d46b', '#17335c'], ['pop', 'Poppers\' Ribbon', 'Pop ten balloons', p => c(p.n, 'balloon') >= 10, '#e07a2a', '#f4f1e6'], ['loop', 'Order of the Loop', 'Fly fifty loops', p => c(p.n, 'loop') >= 50, '#1f5a49', '#f6d46b'], ['ace', 'Five and Alive', 'Bring down five fighters', p => c(p.n, 'fighter') >= 5, '#17335c', '#c3271f'], ['fifty', 'Half a Hundred', 'Bring down fifty fighters', p => c(p.n, 'fighter') >= 50, '#17335c', '#f6d46b'],
  ['goose', 'Goose Garter', 'Send Gertrude home five times', p => c(p.n, 'gertie') >= 5, '#8d99a5', '#f4f1e6'], ['zep', 'Sausage Star', 'Bring down five zeppelins', p => c(p.n, 'zep') >= 5, '#7b1a22', '#f4f1e6'], ['low', 'Daisy Chain', 'Cut thirty daisies', p => c(p.n, 'low') >= 30, '#5a8a3a', '#f4f1e6'], ['clean', 'Clean Apron', 'Ten missions without losing a plane', p => c(p.n, 'clean') >= 10, '#f4f1e6', '#c3271f'], ['rivals', 'The Baker\'s Dozen', 'Beat all twelve rivals', p => RIVALS.every(r => p.stars[r.id + 7]), '#5c3a72', '#f6d46b'], ['pot', 'The Golden Teapot', 'Finish all 96 missions', p => RIVALS.every(r => done(p, r.id) === 8), '#d2a24c', '#17335c'],
  ['six', 'Half Baked', 'Beat six rivals', p => RIVALS.filter(r => p.stars[r.id + 7]).length >= 6, '#c98a48', '#f4f1e6'], ['chain', 'Chain Gang', 'Set off a chain of eight bangs', p => c(p.n, 'chain') >= 8, '#3a3a40', '#ff8a30'], ['bang', 'Loud Neighbour', 'Wreck two hundred things on the ground', p => c(p.n, 'ground') >= 200, '#b5461c', '#f6d46b'], ['post', 'Second Class Stamp', 'Catch or deliver twenty letters and parcels', p => c(p.n, 'mail') >= 20, '#bf261d', '#f4f1e6'], ['fort', 'Pantry Raider', 'Bring down the flying fortress', p => c(p.n, 'fort') >= 1, '#5a2448', '#e6b648'], ['mine', 'Mind Out', 'Shoot twenty five flying mines', p => c(p.n, 'mine') >= 25, '#33363a', '#d8402c'],
  ['fire', 'Damp Tea Towel', 'Put out eight fires', p => c(p.n, 'doused') >= 8, '#2f7fae', '#f4f1e6'], ['custard', 'Order of the Custard', 'Improve three statues', p => c(p.n, 'custard') >= 3, '#f4c63a', '#7b1a22'], ['gold', 'Gilt Complex', 'Bring down ten golden aces', p => c(p.n, 'vet') >= 10, '#e0b040', '#7b1a22'], ['shed', 'Full Shed', 'Own every aeroplane', p => p.own.length >= 10, '#7a3b24', '#d8b04a'], ['twoh', 'Two Hundred', 'Bring down two hundred fighters', p => c(p.n, 'fighter') >= 200, '#17335c', '#f4f1e6'], ['every', 'The Whole Plate', 'Earn every star', p => stars(p) >= 288, '#f6d46b', '#bf261d'],
];
