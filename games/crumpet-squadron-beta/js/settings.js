// Crumpet Squadron Beta. Produced by Jack Orville Rose Jr. Every setting: what it is called, what it can be, and what each graphics level picks.
const pct = v => Math.round(v * 100) + '%', times = v => v + '×';
const C = (id, name, opts, def, desc, o = {}) => ({ id, name, opts, def, desc, t: 'c', ...o }), R = (id, name, min, max, step, def, desc, o = {}) => ({ id, name, min, max, step, def, desc, t: 'r', fmt: pct, ...o }), B = (id, name, def, desc, o = {}) => ({ id, name, opts: [[false, 'Off'], [true, 'On']], def, desc, t: 'c', ...o }), ACT = (id, name, label, desc, o = {}) => ({ id, name, label, desc, t: 'a', ...o });
export const LEVELS = [['quick', 'Quick'], ['medium', 'Medium'], ['high', 'High'], ['ultra', '4K Ultra']];
/* what each level sets. The time of day, the colors and the places are the same on all of them */
export const PRESET = {
  quick: { scale: .75, maxPx: 1600, aa: 'fxaa', tex: 'half', aniso: 2, sharp: .5, grass: 'few', trees: 'few', life: 'few', view: 'near', shadow: 'small', ao: 'off', refl: 'sky', bloom: .7, rays: 'off', fog: 'plain', focus: 0, parts: 'few', wx: 'light', clouds: 'few' },
  medium: { scale: 1, maxPx: 1920, aa: 'ms2', tex: 'full', aniso: 4, sharp: .35, grass: 'normal', trees: 'normal', life: 'normal', view: 'normal', shadow: 'medium', ao: 'off', refl: 'sky', bloom: 1, rays: 'on', fog: 'plain', focus: 0, parts: 'normal', wx: 'normal', clouds: 'normal' },
  high: { scale: 1, maxPx: 2560, aa: 'ms4', tex: 'full', aniso: 8, sharp: .3, grass: 'thick', trees: 'thick', life: 'normal', view: 'far', shadow: 'high', ao: 'on', refl: 'half', bloom: 1, rays: 'on', fog: 'drift', focus: .7, parts: 'many', wx: 'normal', clouds: 'normal' },
  ultra: { scale: 1, maxPx: 3840, aa: 'ms4', tex: 'full', aniso: 16, sharp: .25, grass: 'lush', trees: 'lush', life: 'many', view: 'far', shadow: 'ultra', ao: 'fine', refl: 'fine', bloom: 1, rays: 'on', fog: 'drift', focus: .7, parts: 'many', wx: 'heavy', clouds: 'many' },
};
export const TABS = [
  { id: 'gfx', name: 'Graphics', groups: [
    ['Display', [
      C('level', 'Quality level', [['auto', 'Auto'], ...LEVELS, ['custom', 'Custom']], 'auto', 'Sets most of this page in one go. Auto watches the frame rate and changes level between missions.'),
      C('maxPx', 'Resolution', [[1280, '720p'], [1600, '900p'], [1920, '1080p'], [2560, '1440p'], [3840, '4K']], 2560, 'The sharpest the picture is allowed to be.', { p: 1 }),
      R('scale', 'Resolution scale', .5, 2, .05, 1, 'Draws the picture smaller or larger than your screen. Under 100% is faster, over 100% is smoother.', { p: 1 }),
      B('autoRes', 'Automatic resolution', true, 'Softens the picture a little when things get busy, and sharpens it again afterwards.'),
      C('fps', 'Frame rate limit', [[0, 'None'], [30, '30'], [40, '40'], [60, '60'], [90, '90'], [120, '120']], 0, 'A lower limit keeps laptops cool and phones charged.'),
      B('showFps', 'Show frame rate', false, 'A small number in the corner.'),
      B('full', 'Full screen', false, 'Fill the whole screen.', { need: 'full' }),
      B('ask', 'Ask for a level at the start', true, 'Shows the rack of goggles every time the game opens.') ]],
    ['Detail', [
      C('aa', 'Smooth edges', [['off', 'Off'], ['fxaa', 'Quick'], ['ms2', 'Good'], ['ms4', 'Best']], 'ms4', 'Takes the steps out of sloping lines, such as wings and rigging.', { p: 1 }),
      C('tex', 'Surface detail', [['half', 'Small'], ['full', 'Full']], 'full', 'The size of the pictures wrapped round everything. Takes effect when the game next loads.', { p: 1, reload: 1 }),
      C('aniso', 'Surfaces at an angle', [[1, 'Plain'], [2, '2×'], [4, '4×'], [8, '8×'], [16, '16×']], 8, 'Keeps the ground crisp as it runs away from you.', { p: 1 }),
      R('sharp', 'Sharpness', 0, 1, .05, .3, 'Crisps up fine detail in the finished picture.', { p: 1 }),
      C('grass', 'Grass', [['few', 'Mown'], ['normal', 'Normal'], ['thick', 'Thick'], ['lush', 'Lush']], 'thick', 'How much of it there is. Changes at the next take-off.', { p: 1, next: 1 }),
      C('trees', 'Trees and rocks', [['few', 'Few'], ['normal', 'Normal'], ['thick', 'Thick'], ['lush', 'Lush']], 'thick', 'How full the woods are. Changes at the next take-off.', { p: 1, next: 1 }),
      C('life', 'Crowds and animals', [['few', 'Few'], ['normal', 'Normal'], ['many', 'Many']], 'normal', 'Onlookers, herds and flocks. Changes at the next take-off.', { p: 1, next: 1 }),
      C('view', 'View distance', [['near', 'Near'], ['normal', 'Normal'], ['far', 'Far']], 'far', 'How far away the trees and houses are drawn.', { p: 1 }) ]],
    ['Light and effects', [
      C('shadow', 'Shadows', [['off', 'Off'], ['small', 'Small'], ['medium', 'Medium'], ['high', 'High'], ['ultra', 'Ultra']], 'high', 'High adds shade across the fields. Ultra reaches the hills.', { p: 1 }),
      C('ao', 'Shade in corners', [['off', 'Off'], ['on', 'On'], ['fine', 'Fine']], 'on', 'Soft darkness under eaves, wheels and wings.', { p: 1 }),
      C('refl', 'Water reflections', [['sky', 'Sky only'], ['half', 'Everything'], ['fine', 'Fine']], 'half', 'Whether the sea mirrors ships, islands and you.', { p: 1 }),
      R('bloom', 'Glow', 0, 1.5, .1, 1, 'Light spilling from explosions, lamps and the sun.', { p: 1 }),
      C('rays', 'Sunbeams', [['off', 'Off'], ['on', 'On']], 'on', 'Shafts of light when the sun is in the picture.', { p: 1 }),
      C('fog', 'Haze', [['thin', 'Thin'], ['plain', 'Normal'], ['drift', 'Drifting']], 'drift', 'The air between you and the hills.', { p: 1 }),
      R('focus', 'Tabletop focus', 0, 1, .1, .7, 'Softens the far hills, so the war looks like a model on a table. Whatever you can hit stays sharp.', { p: 1 }),
      C('parts', 'Smoke and sparks', [['few', 'Few'], ['normal', 'Normal'], ['many', 'Many']], 'many', 'How much comes out of each explosion.', { p: 1, next: 1 }),
      C('wx', 'Rain, snow and sand', [['light', 'Light'], ['normal', 'Normal'], ['heavy', 'Heavy']], 'normal', 'How much is in the air. It never changes how far you can see. Changes at the next take-off.', { p: 1, next: 1 }),
      C('clouds', 'Clouds', [['few', 'Few'], ['normal', 'Normal'], ['many', 'Many']], 'normal', 'Changes at the next take-off.', { p: 1, next: 1 }) ]],
    ['Picture', [
      R('bright', 'Brightness', .6, 1.6, .05, 1, 'Turn it until you can just make out the inside of the hangar.'),
      R('contrast', 'Contrast', .7, 1.4, .05, 1, 'The difference between light and shade.'),
      R('color', 'Color strength', 0, 1.6, .1, 1, 'From a newspaper photograph to a box of paints.'),
      R('vig', 'Dark corners', 0, 1, .1, .5, 'A slight shade round the edge of the picture.'),
      R('grain', 'Film grain', 0, 1, .1, .3, 'A little speckle, as if it had been filmed.'),
      C('old', 'Look', [[false, 'Beta'], [true, '1994']], false, 'The whole war, the way it would once have been drawn.') ]],
  ] },
  { id: 'snd', name: 'Sound', groups: [
    ['Volume', [
      R('vMaster', 'Everything', 0, 1, .05, 1, 'The big knob.'), R('music', 'Music', 0, 1, .05, .7, 'The band.'), R('sound', 'Effects', 0, 1, .05, .85, 'Guns, bangs, splashes and geese.'), R('vEngine', 'Engine', 0, 1, .05, .7, 'Your own engine and the wind in the wires.'), R('vAmb', 'Background', 0, 1, .05, .7, 'Birds, surf, factories and far-off guns.'), R('vVoice', 'Voices', 0, 1, .05, .8, 'Mumbling. Everybody here has a mouth full of stuffing.'), R('vUi', 'Menu sounds', 0, 1, .05, .7, 'Stamps, clicks and coins.'), R('vWarn', 'Warnings', .2, 1, .05, .9, 'Enemy aircraft, hot guns and low health. This one never goes all the way down.') ]],
    ['Muting', [ B('mute', 'Mute everything', false, 'Silence.'), B('muteBack', 'Mute in the background', true, 'Goes quiet when you look at something else.') ]],
    ['Music', [
      C('ost', 'Soundtrack', [['new', 'New'], ['classic', 'Classic']], 'new', 'New is a band recorded one note at a time. Classic is the four tunes and the sounds of version 1.0.'),
      B('adapt', 'Music follows the action', true, 'Drums and brass join in when there is trouble.'), C('pauseMus', 'Music while paused', [['off', 'Stop'], ['low', 'Quiet'], ['on', 'Carry on']], 'low', 'What the band does while you are away.') ]],
    ['Output', [
      C('chan', 'Speakers', [['stereo', 'Stereo'], ['mono', 'Mono']], 'stereo', 'Mono plays everything on both sides.'), R('bal', 'Balance', -1, 1, .1, 0, 'Left or right.', { fmt: v => Math.abs(v) < .05 ? 'Middle' : (v < 0 ? 'Left ' : 'Right ') + Math.round(Math.abs(v) * 100) }), R('width', 'Stereo width', 0, 1.5, .1, 1, 'How far apart left and right are.'), B('nightMode', 'Night mode', false, 'Evens out loud and quiet, so a gasholder does not wake the house.'), R('bass', 'Bass', -10, 10, 1, 0, 'The thump.', { fmt: v => (v > 0 ? '+' : '') + v + ' dB' }), R('treble', 'Treble', -10, 10, 1, 0, 'The fizz.', { fmt: v => (v > 0 ? '+' : '') + v + ' dB' }), R('echo', 'Echo', 0, 1, .1, .5, 'How big the sky sounds.') ]],
    ['Reading instead of listening', [
      B('subs', 'Subtitles', true, 'The Commander and the rivals, in words.'), B('caps', 'Sound captions', false, 'Writes down the important noises, with an arrow for the side they came from.'), B('cues', 'On-screen warnings', true, 'Shows big words for things that also make a noise.'), B('alarm', 'Low-health alarm', true, 'A kettle starts to sing when the plane is nearly finished.'), ACT('sndTest', 'Sound test', 'Open', 'Play every tune and every noise.') ]],
  ] },
  { id: 'ctl', name: 'Controls', groups: [
    ['Keyboard and mouse', [ C('steer', 'Steering', [['keys', 'Keyboard'], ['mouse', 'Mouse']], 'keys', 'With the mouse, the plane flies towards the pointer, the left button fires and the right one drops.'), ACT('keymap', 'Change keys', 'Open', 'Every key, with the original ones as the starting point.') ]],
    ['Controller', [
      ACT('padmap', 'Change buttons', 'Open', 'Press the button you want for each job. This also sets up controllers the browser does not recognize.'), ACT('padtest', 'Test the controller', 'Open', 'Shows every button and stick as the game reads them.'), C('stick', 'Steer with', [['left', 'Left stick'], ['right', 'Right stick']], 'left', 'The D-pad always works too.'), B('invert', 'Invert climb and dive', false, 'Push forward to dive, as in a real one.'), R('dead', 'Stick dead zone', .05, .6, .05, .35, 'Make it larger if the plane wanders by itself.'), R('sens', 'Stick reach for full speed', .5, 1, .05, .9, 'How far to push before the plane hurries.'), R('trig', 'Trigger point', .05, .9, .05, .3, 'How far to squeeze before the guns fire.'), R('rumble', 'Rumble', 0, 1, .1, .8, 'Shakes for hits, bangs and landings. 0% is off.'), C('glyph', 'Button pictures', [['auto', 'Automatic'], ['letters', 'A B X Y'], ['shapes', 'Shapes'], ['swap', 'B A Y X'], ['keys', 'Keys']], 'auto', 'If the wrong ones show, pick a set.') ]],
    ['Touch', [ R('tSize', 'Button size', .7, 1.5, .05, 1, 'Stick and buttons.'), R('tSee', 'Button strength', .2, 1, .05, .75, 'How solid they look.'), C('tHand', 'Hands', [['right', 'Stick on the left'], ['left', 'Stick on the right']], 'right', 'Swaps the two sides.'), R('tLift', 'Button height', 0, 1, .05, 0, 'Moves them up from the bottom of the screen.') ]],
    ['Flying', [ C('diff', 'Difficulty', [[0, 'Gentle'], [1, 'Normal'], [2, 'Ace']], 1, ''), B('hints', 'Hints', true, 'Help at the bottom of the screen.'), C('holdFire', 'Guns', [['hold', 'Hold to fire'], ['tap', 'Tap on, tap off']], 'hold', 'For tired thumbs.') ]],
  ] },
  { id: 'acc', name: 'Comfort', groups: [
    ['Seeing', [ C('cvd', 'Color vision', [[0, 'Standard'], [2, 'Red weak'], [1, 'Green weak'], [3, 'Blue weak']], 0, 'Shifts colors that are easily mixed up.'), R('cvk', 'Color shift', .2, 1.5, .1, 1, 'How strongly the setting above works.'), B('vis', 'High visibility', false, 'Bold edges round you, enemies and anything worth catching.'), C('textSize', 'Text size', [[1, 'Normal'], [1.15, 'Large'], [1.3, 'Largest']], 1, 'Menus and flying both.') ]],
    ['The view while flying', [ R('hudSize', 'Dial size', .8, 1.5, .05, 1, 'Bombs, health and orders.'), C('hud', 'Dials', [['all', 'Show'], ['less', 'Only what matters'], ['none', 'Hide']], 'all', 'Only what matters fades out the score and the rack until they change.') ]],
    ['Moving', [ R('shake', 'Camera shake', 0, 1, .1, 1, 'How much explosions rattle the picture.'), R('flash', 'Flash strength', 0, 1, .1, 1, 'Softens lightning, explosions and camera flashes. Lower is gentler.'), B('calmUi', 'Less movement in menus', false, 'Pages change without sliding or swinging.') ]],
    ['Saves', [ ACT('saveCode', 'Save code', 'Open', 'Copy your pilots to another browser, or put them back.'), ACT('reset', 'Put every setting back', 'Reset', 'Pilots, stars and planes are not touched.') ]],
  ] },
];
export const ALL = Object.fromEntries(TABS.flatMap(t => t.groups.flatMap(g => g[1])).map(s => [s.id, s]));
export const DEFAULTS = Object.fromEntries(Object.values(ALL).filter(s => s.t !== 'a').map(s => [s.id, s.def]));
export const count = tab => TABS.find(t => t.id === tab).groups.flatMap(g => g[1]).filter(s => s.t !== 'a').length;
export const SHADOW = { off: [0, 512], small: [1, 1024], medium: [1, 2048], high: [2, 3072], ultra: [3, 4096] }, GRASS = { few: .3, normal: .9, thick: 1.5, lush: 2.3 }, TREES = { few: .4, normal: .75, thick: 1.1, lush: 1.6 }, LIFE = { few: .5, normal: 1, many: 1.5 }, PARTS = { few: .5, normal: .8, many: 1 }, WX = { light: .5, normal: 1, heavy: 1.6 }, CLOUDS = { few: .5, normal: 1, many: 1.5 }, VIEW = { near: 420, normal: 900, far: 3200 };
export const say = (s, v) => s.t === 'r' ? s.fmt(v) : (s.opts.find(o => o[0] === v) || s.opts[0])[1];
export function step(s, v, d, wrap) { if (s.t === 'r') { const n = Math.round((v + d * s.step) / s.step) * s.step; return +Math.max(s.min, Math.min(s.max, n)).toFixed(4); } const L = s.opts.filter(o => o[0] !== 'custom'), i = L.findIndex(o => o[0] === v); let n = i + d; if (wrap) n = (n + L.length) % L.length; return L[Math.max(0, Math.min(L.length - 1, n))][0]; }
