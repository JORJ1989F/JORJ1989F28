// Crumpet Squadron Beta. Produced by Jack Orville Rose Jr. Light, haze, surfaces and the camera's darkroom.
import * as THREE from 'three'; import { PLAN } from './light.js';
// see-through cloth is drawn once, not back then front, which also stops its shader being looked up again every frame
Object.defineProperty(THREE.Material.prototype, 'forceSinglePass', { get() { return true; }, set() {} });
// plainer shadows for modest graphics chips: four blended samples instead of seventeen
{ const C = THREE.ShaderChunk, s = C.shadowmap_pars_fragment, a = s.indexOf('#if defined( SHADOWMAP_TYPE_PCF )'), b = s.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )'); if (a > 0 && b > a) C.shadowmap_pars_fragment = s.slice(0, a) + `#if defined( SHADOWMAP_TYPE_PCF )
vec2 ts=1./shadowMapSize,su=shadowCoord.xy*shadowMapSize-.5,sf=fract(su);su=(floor(su)+.5)*ts;
shadow=mix(mix(texture2DCompare(shadowMap,su,shadowCoord.z),texture2DCompare(shadowMap,su+vec2(ts.x,0.),shadowCoord.z),sf.x),mix(texture2DCompare(shadowMap,su+vec2(0.,ts.y),shadowCoord.z),texture2DCompare(shadowMap,su+ts,shadowCoord.z),sf.x),sf.y);
` + s.slice(b); }

/* ---- the sun's shadow in up to three rings: sharp near the flight line, wide for the fields, widest for the hills ---- */
{ const C = THREE.ShaderChunk, k = 'lights_fragment_begin', s = C[k], a = s.indexOf('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )'), e = s.indexOf('#if ( NUM_RECT_AREA_LIGHTS > 0 )'); if (a < 0 || e < 0) console.warn('shadow rings: three.js has changed'); else {
  const q = i => `getShadow(directionalShadowMap[${i}],directionalLightShadows[${i}].shadowMapSize,directionalLightShadows[${i}].shadowBias,directionalLightShadows[${i}].shadowRadius,vDirectionalShadowCoord[${i}])`, w = i => `ringIn(vDirectionalShadowCoord[${i}])`;
  C[k] = s.slice(0, a) + `#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct ) && defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
{ DirectionalLight directionalLight = directionalLights[0]; getDirectionalLightInfo( directionalLight, directLight );
if ( receiveShadow ) { float r0 = ${w(0)}, sh = 1.; if ( r0 < 1. ) { float r1 = ${w(1)};
#if NUM_DIR_LIGHT_SHADOWS > 2
if ( r1 < 1. ) sh = ${q(2)};
#endif
if ( r1 > 0. ) sh = mix( sh, ${q(1)}, r1 ); }
if ( r0 > 0. ) sh = mix( sh, ${q(0)}, r0 ); directLight.color *= sh; }
RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight ); }
#elif` + s.slice(a + 3, e) + s.slice(e);
  C.shadowmap_pars_fragment = C.shadowmap_pars_fragment.replace('float texture2DCompare(', 'float ringIn(vec4 c){vec3 p=c.xyz/c.w;vec2 e=abs(p.xy-.5)*2.;return p.z>1.?0.:smoothstep(1.,.88,max(e.x,e.y));}\n\tfloat texture2DCompare(');
} }
export const LITE = { on: false }; let DRESSED = [];
export function setLite(on) { if (LITE.on === on) return; LITE.on = on; DRESSED = DRESSED.filter(r => { const m = r.deref(); if (m) { coat(m); m.needsUpdate = true; } return m; }); }
function coat(m) { if (m.isShaderMaterial) { if (LITE.on) m.defines.LITE = 1; else delete m.defines.LITE; } else if (m.isMeshPhysicalMaterial) { m.userData.coat ??= m.clearcoat; m.clearcoat = LITE.on ? 0 : m.userData.coat; } }
export const V3 = (x, y, z) => new THREE.Vector3(x, y, z), col = c => new THREE.Color(c);
export const U = { time: { value: 0 }, sunDir: { value: V3(0, 1, 0) }, sunCol: { value: col(0xffffff) }, hazeA: { value: col(0x9fb8d0) }, hazeB: { value: col(0xffe0b0) }, fogD: { value: .0011 }, fogH: { value: .012 }, wind: { value: 1 }, shade: { value: .35 }, wet: { value: 0 }, snowy: { value: 0 }, flash: { value: 0 }, night: { value: 0 }, bounce: { value: col(0) }, refl: { value: null }, reflM: { value: new THREE.Matrix4() }, reflK: { value: 0 }, drift: { value: 0 }, soft: { value: 1 }, vis: { value: 0 } };
const NOISE = `float hh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float v=0.;
#ifdef LITE
float a=.625;for(int i=0;i<2;i++){
#else
float a=.5;for(int i=0;i<4;i++){
#endif
v+=a*vn(p);p=p*2.03+vec2(3.1,1.7);a*=.5;}return v;}`;
export { NOISE };
export const HAZE = `vec3 haze(vec3 c,vec3 v){float d=length(v);vec3 w=transpose(mat3(viewMatrix))*(v/max(d,.001));float h0=cameraPosition.y,h1=h0+w.y*d;float k=fogH;float t=abs(h1-h0)<.01?exp(-h0*k):(exp(-min(h0,h1)*k)-exp(-max(h0,h1)*k))/(k*abs(h1-h0));float f=1.-exp(-max(0.,d-60.)*fogD*t);
#ifndef LITE
if(drift>0.){vec3 hp=cameraPosition+w*min(d,520.);f*=1.+drift*.55*(fb(hp.xz*.006+vec2(time*.03,hp.y*.02))-.45)*smoothstep(80.,260.,d)*exp(-max(hp.y,0.)*.012);f=clamp(f,0.,1.);}
#endif
float s=pow(max(dot(w,sunDir),0.),5.);return mix(c,mix(hazeA,hazeB,s*.85),clamp(f,0.,1.));}`;
export const HAZE_U = 'uniform vec3 sunDir,sunCol,hazeA,hazeB;uniform float fogD,fogH,time,wind,shade,wet,snowy,flash,night,drift;';
// every surface goes through here so haze, cloud shadow, wind and snow agree with each other
export function dress(m, o = {}) {
  const key = JSON.stringify(o, (k, v) => typeof v === 'function' ? v.toString() : v); DRESSED.push(new WeakRef(m)); if (LITE.on) coat(m);
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, o.uniforms || {}); const ins = o.shadow ? 1 : 0;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${HAZE_U.replace('sunDir,sunCol,hazeA,hazeB', 'sunDir')}varying vec3 vHz;varying vec3 vW;\n${o.vpars || ''}`).replace('#include <fog_vertex>', `vHz=mvPosition.xyz;{vec4 q=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;\n#endif\nvW=(modelMatrix*q).xyz;}${o.vend || ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>\n${o.vert || ''}`).replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n${o.vnorm || ''}`);
    if (LITE.on) s.vertexShader = '#define LITE\n' + s.vertexShader; let f = (LITE.on ? '#define LITE\n' : '') + s.fragmentShader.replace('#include <common>', `#include <common>\n${HAZE_U}varying vec3 vHz;varying vec3 vW;\n${NOISE}\n${HAZE}\n${o.fpars || ''}`).replace('#include <fog_fragment>', `gl_FragColor.rgb+=flash*diffuseColor.rgb*.35;gl_FragColor.rgb=haze(gl_FragColor.rgb,vHz);${o.fend || ''}`);
    if (o.map) f = f.replace('#include <map_fragment>', o.map); else f = f.replace('#include <map_fragment>', `#include <map_fragment>\n${o.albedo || ''}`); f = f.replace('#include <normal_fragment_maps>', o.normal || '#ifdef USE_NORMALMAP_TANGENTSPACE\nnormal=normalize(tbn*vec3((texture2D(normalMap,vNormalMapUv).xy*2.-1.)*normalScale,1.));\n#endif'); if (o.rough) f = f.replace('#include <roughnessmap_fragment>', o.rough); if (o.metal) f = f.replace('#include <metalnessmap_fragment>', o.metal); if (o.emit) f = f.replace('#include <emissivemap_fragment>', o.emit); if (o.alpha) f = f.replace('#include <alphatest_fragment>', o.alpha);
    if (o.clouds !== 0) f = f.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n{float cs=smoothstep(.42,.68,fb(vW.xz*.0065+vec2(time*.012,0.)));float k=1.-shade*cs;reflectedLight.directDiffuse*=k;reflectedLight.directSpecular*=k;${o.sss ? `reflectedLight.directDiffuse+=k*diffuseColor.rgb*sunCol*${o.sss}*pow(max(dot(normalize(-vHz),-normalize((viewMatrix*vec4(sunDir,0.)).xyz)),0.),2.);` : ''}${o.lit || ''}}`);
    s.fragmentShader = f; o.after && o.after(s);
  };
  m.customProgramCacheKey = () => LITE.on ? 'lite' + key : key; return m;
}
/* ---- photographed surfaces ---- */
const TL = new THREE.TextureLoader(), texC = {}, wait = []; const texURL = new URL('../../tex/', import.meta.url).href; export let ANISO = 8; export const setAniso = v => ANISO = v;
export const TQ = { dir: '' }; export function tex(n, srgb = true, rep = true) { const k = n + srgb; if (texC[k]) return texC[k]; let done; wait.push(new Promise(r => done = r)); const t = TL.load(texURL + TQ.dir + n, () => done(), undefined, () => setTimeout(() => TL.load(texURL + n + '?again', q => { t.image = q.image; t.needsUpdate = true; done(); }, undefined, () => { const c = document.createElement('canvas'); c.width = c.height = 4; const x = c.getContext('2d'); x.fillStyle = srgb ? '#998' : '#8080ff'; x.fillRect(0, 0, 4, 4); t.image = c; t.needsUpdate = true; console.warn('no picture', n); done(); }), 900)); if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = ANISO; return texC[k] = t; }
export const ready = async () => { while (wait.length) await wait.pop(); };
const S = { // name: [picture, metres per repeat, roughness, metalness, bump, tint]
  wood: ['wood', 1.6, .8, 0, 1], planks: ['planks', 2.4, .75, 0, 1.2], brick: ['brick', 2.6, .85, 0, 1], stone: ['stone', 3.2, .9, 0, 1.1], plaster: ['plaster', 3, .9, 0, .5], slate: ['slate', 2.6, .6, 0, 1], tile: ['tileroof', 2.2, .7, 0, 1.3], shingle: ['tile', 2.4, .75, 0, 1.2], thatch: ['thatch', 2.6, .95, 0, 1.4], tin: ['tin', 2.6, .42, .75, 1.2], canvas: ['canvas', 1.6, .92, 0, 1], steel: ['steel', 2.4, .45, .7, .6], rust: ['rust', 2.4, .8, .35, .8], linen: ['linen', .9, .6, 0, .35], lime: ['lime', 3.4, .85, 0, 1], bark: ['bark', 1.4, .95, 0, 1.4], straw: ['straw', 1.4, .95, 0, 1.4], cobble: ['cobble', 3, .8, 0, 1.3], mossrock: ['mossrock', 4, .92, 0, 1.4], redrock: ['redrock', 5, .92, 0, 1.4], mud: ['mud', 2.4, .85, 0, 1.2],
};
const P = { paint: [.38, 0], enamel: [.22, 0], satin: [.55, 0], matt: [.92, 0], brass: [.26, 1], chrome: [.14, 1], gunmetal: [.36, .85], rubber: [.85, 0], leather: [.55, 0], gold: [.24, 1] };
const MC = {};
export function mat(k) {
  if (MC[k]) return MC[k]; let m;
  if (S[k]) { const [p, , r, me, b] = S[k]; m = dress(new THREE.MeshStandardMaterial({ map: tex(p + '_c.webp'), normalMap: tex(p + '_n.webp', false), roughness: r, metalness: me, vertexColors: true, normalScale: new THREE.Vector2(b, b) }), { albedo: `diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.9,.97),snowy*smoothstep(.55,.85,normalize(transpose(mat3(viewMatrix))*vNormal).y));` }); m.userData.m = S[k][1]; }
  else if (P[k]) { m = dress(P[k][1] ? new THREE.MeshStandardMaterial({ roughness: P[k][0], metalness: P[k][1], vertexColors: true }) : new THREE.MeshPhysicalMaterial({ roughness: P[k][0], vertexColors: true, clearcoat: k === 'paint' || k === 'enamel' ? .6 : 0, clearcoatRoughness: .18 }), { albedo: 'float gr=vn(vW.xz*7.+vW.y*5.)*.08+.96;diffuseColor.rgb*=gr;' }); }
  else if (k === 'doped') m = dress(new THREE.MeshPhysicalMaterial({ normalMap: tex('linen_n.webp', false), normalScale: new THREE.Vector2(.28, .28), roughness: .52, vertexColors: true, clearcoat: .35, clearcoatRoughness: .3 }), { albedo: 'diffuseColor.rgb*=.93+.12*vn(vNormalMapUv*9.);' });
  else if (k === 'plush') m = dress(new THREE.MeshStandardMaterial({ roughness: 1, vertexColors: true }), { albedo: '{float n1=vn(vW.xy*46.+vW.z*31.)*.5+vn(vW.yz*60.+vW.x*17.)*.5;float rm=pow(1.-clamp(dot(normalize(vNormal),normalize(vViewPosition)),0.,1.),2.);diffuseColor.rgb*=.62+.5*n1+.7*rm;}' });
  else if (k === 'board' || k === 'lit') m = dress(new THREE.MeshStandardMaterial({ normalMap: tex('planks_n.webp', false), normalScale: new THREE.Vector2(1.3, 1.3), roughness: .72, vertexColors: true }), { albedo: 'diffuseColor.rgb*=.8+.22*vn(vNormalMapUv*vec2(2.,26.))+.16*vn(vNormalMapUv*vec2(9.,60.));diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.62,.56,.5),smoothstep(.62,.9,vn(vW.xy*.7+vW.z*.5))*.45);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.9,.97),snowy*smoothstep(.55,.85,normalize(transpose(mat3(viewMatrix))*vNormal).y));', emit: k === 'lit' ? 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.72,.42)*(.34+.5*night);' : '' });
  else if (k === 'glass') m = dress(new THREE.MeshPhysicalMaterial({ color: 0xbfd8dc, roughness: .05, transparent: true, opacity: .32, vertexColors: true, depthWrite: false }));
  else if (k === 'window') m = dress(new THREE.MeshPhysicalMaterial({ roughness: .08, metalness: 0, vertexColors: true, clearcoat: 1 }), { albedo: 'diffuseColor.rgb*=.8;', emit: 'float wr=hh(floor(vW.xy*.31+vW.z));{vec3 vv=normalize(vHz);float fr=pow(1.-abs(dot(normal,-vv)),2.);totalEmissiveRadiance+=mix(hazeA,hazeB,.4)*(.10+.5*fr)*(1.-night*.8)*(.6+.5*vn(vW.xy*.9+vW.z));totalEmissiveRadiance+=vec3(.5,.26,.1)*.12*(1.-night)*wr;}totalEmissiveRadiance+=vec3(1.,.62,.24)*night*2.6*step(.3,wr);' });
  else if (k === 'glow') m = dress(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }), { clouds: 0 });
  else if (k === 'dark') m = dress(new THREE.MeshStandardMaterial({ color: 0x0c0a09, roughness: 1, vertexColors: true }));
  m.name = k; return MC[k] = m;
}
export const matM = k => (S[k] ? S[k][1] : k === 'board' || k === 'lit' ? 2.4 : 1);
/* ---- times of day ---- */
// light: where the key light comes from; disc: where the sun is painted
export const TIMES = {
  morning: { light: [-.62, .52, .58], disc: [-.55, .3, -.78], sun: 0xffe2b8, k: 3.5, zen: 0x3f7fc4, hor: 0xf4dcc0, gnd: 0x8a8a70, hA: 0xbccfdc, hB: 0xffdcae, amb: .72, exp: 1, cl: 0xffefd8, ca: 0x9db0cc, haze: 1.1, stars: 0 },
  day: { light: [-.5, .74, .46], disc: [.35, .75, -.5], sun: 0xfff2dc, k: 3.9, zen: 0x2a6cc4, hor: 0xbfdcf0, gnd: 0x8a8f70, hA: 0xa9c8e2, hB: 0xe9efe8, amb: .8, exp: .98, cl: 0xffffff, ca: 0x9fb8d8, haze: .8, stars: 0 },
  golden: { light: [.72, .4, .5], disc: [.42, .17, -.9], sun: 0xffbe74, k: 4.1, zen: 0x3a62a8, hor: 0xffce8a, gnd: 0x86704c, hA: 0xc9b4a8, hB: 0xffbe6e, amb: .66, exp: 1.02, cl: 0xffd6a0, ca: 0x9a94b4, haze: 1.25, stars: 0 },
  grey: { light: [-.5, .62, .55], disc: [-.3, .6, -.7], sun: 0xfff0dc, k: 2.9, zen: 0x7d8a98, hor: 0xc8ccc8, gnd: 0x70706a, hA: 0xb0b8bc, hB: 0xd2d4d0, amb: 1.05, exp: 1.04, cl: 0xdfe2e4, ca: 0x8f99a6, haze: 1.5, stars: 0 },
  dusk: { light: [.6, .42, .62], disc: [.3, .07, -.95], sun: 0xffa678, k: 2.7, zen: 0x34468c, hor: 0xffb288, gnd: 0x5a5058, hA: 0x9088ac, hB: 0xffa474, amb: .78, exp: 1.1, cl: 0xffbe9c, ca: 0x6a6a9c, haze: 1.15, stars: .25 },
  night: { light: [-.45, .62, .62], disc: [-.38, .42, -.82], sun: 0xa8c4ff, k: 1.5, zen: 0x0a1434, hor: 0x2c4470, gnd: 0x1a2030, hA: 0x24385c, hB: 0x4a6a9c, amb: .55, exp: 1.35, cl: 0x9ab4e4, ca: 0x1e2c50, haze: 1.1, stars: 1, moon: 1 },
  storm: { light: [-.3, .8, .5], disc: [.2, .5, -.8], sun: 0xb8c4d8, k: 1.35, zen: 0x2c3442, hor: 0x6c7886, gnd: 0x3a3e40, hA: 0x5c6874, hB: 0x8a939a, amb: .95, exp: 1.12, cl: 0x8c97a6, ca: 0x3a4454, haze: 1.7, stars: 0 },
};
export const WEATHER = { clear: { c: .22, f: .8 }, fair: { c: .55, f: 1 }, overcast: { c: .95, f: 1.35 }, rain: { c: 1, f: 1.9, rain: 1, wet: .8 }, storm: { c: 1, f: 1.8, rain: 1.4, wet: 1, dark: .85 }, snow: { c: .75, f: 1.7, snow: 1 }, mist: { c: .5, f: 3.2 }, haze: { c: .2, f: 1.7 }, sand: { c: .3, f: 4.6, sand: 1 } };
/* ---- the sky ---- */
export function makeSky() {
  const u = { zen: { value: col(0) }, hor: { value: col(0) }, gnd: { value: col(0) }, disc: { value: V3(0, 1, 0) }, sc: { value: col(0) }, stars: { value: 0 }, moon: { value: 0 }, cover: { value: .5 }, cl: { value: col(0) }, ca: { value: col(0) }, env: { value: 0 }, time: U.time, flash: U.flash, hazeA: U.hazeA, hazeB: U.hazeB };
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: true, fog: false, toneMapped: false, uniforms: u, vertexShader: 'varying vec3 d;void main(){d=normalize(position);vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `varying vec3 d;uniform vec3 zen,hor,gnd,disc,sc,cl,ca,hazeA,hazeB;uniform float stars,moon,cover,time,env,flash;${NOISE}
void main(){vec3 v=normalize(d);float h=v.y;float s=max(dot(v,disc),0.);vec3 c=mix(hor,zen,pow(clamp(h*1.25+.02,0.,1.),.58));c=mix(c,mix(hazeA,hazeB,pow(s,4.)),exp(-max(h,0.)*9.)*.75);c+=sc*(pow(s,6.)*.10+pow(s,60.)*.28)*(1.-moon*.6);
if(moon<.5){c+=sc*smoothstep(.99935,.99965,s)*13.*(1.-env);}else{float r=acos(clamp(s,-1.,1.))*30.;float disk=smoothstep(1.,.96,r);vec2 mp=v.xy*60.;float cr=fb(mp*1.3)*.5+.6;c=mix(c,vec3(.92,.95,1.)*cr*1.9,disk*(1.-env));}
if(stars>0.&&h>0.){vec2 g=vec2(atan(v.x,-v.z)*95.,h*150.);vec2 i=floor(g);float n=hh(i);vec2 f=fract(g)-.5;float tw=.6+.4*sin(time*(2.+n*5.)+n*40.);c+=vec3(.85,.92,1.)*step(.968,n)*smoothstep(.13,.0,length(f+(vec2(hh(i+3.),hh(i+7.))-.5)*.6))*tw*stars*1.5*smoothstep(.02,.3,h);float mw=fb(vec2(v.x*3.+v.y*2.,v.y*4.-v.x)*2.);c+=vec3(.12,.16,.28)*stars*smoothstep(.5,.85,mw)*smoothstep(.05,.5,h);}
if(h>.015){vec2 p=v.xz/(h+.12)*vec2(1.1,1.5)+vec2(time*.004,0.);float w=fb(p*1.5+fb(p*2.3)*.8);float a=smoothstep(.62-cover*.22,.98-cover*.1,w)*smoothstep(.015,.22,h)*(.35+cover*.5);float w2=fb(vec2(p.x*.7,p.y*4.)+7.);a=max(a,smoothstep(.55,.95,w2)*.35*smoothstep(.1,.4,h)*(1.-cover*.5));vec3 k=mix(ca,cl,smoothstep(.95,.5,w))+sc*pow(s,8.)*.35;c=mix(c,k,a);}
if(h<0.)c=mix(c,gnd,smoothstep(0.,-.12,h)*env);c+=flash*vec3(.7,.8,1.)*(.5+.5*h);gl_FragColor=vec4(c,1.);}` });
  const o = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 32), m); o.frustumCulled = false; o.renderOrder = 1; o.userData.u = u; m.defines = {}; DRESSED.push(new WeakRef(m)); coat(m); return o; // last of the solid things, so hidden sky costs nothing
}
export const FOGK = { k: 1 }; const clampN = (v, a, b) => v < a ? a : v > b ? b : v;
const gray = (c, k) => { const l = c.r * .3 + c.g * .55 + c.b * .15; return c.lerp(new THREE.Color(l, l, l), k); };
export function setTime(env, name, weather, map) {
  const L = PLAN[map] || PLAN.meadow; env.plan = L; env.grade = L.g;
  const T = TIMES[weather === 'storm' && name !== 'night' ? 'storm' : name], W = WEATHER[weather] || WEATHER.fair, u = env.sky.userData.u, g = W.rain ? .45 : weather === 'overcast' ? .3 : W.snow ? .3 : 0, sand = W.sand ? 1 : 0; const c = (h, k = 1) => { const q = gray(col(h), g).multiplyScalar(k); if (sand) q.lerp(col(0xc8925a).multiplyScalar(q.r * .8 + .2), .62); return q; };
  u.zen.value = c(T.zen); u.hor.value = c(T.hor); u.gnd.value = col(L.gnd).multiplyScalar(T.moon ? .12 : name === 'dusk' ? .5 : weather === 'storm' ? .4 : W.c > .9 ? .7 : .95); u.disc.value.set(...T.disc).normalize(); u.sc.value = c(T.sun, W.c > .9 ? .25 : 1); u.stars.value = T.stars * (1 - W.c * .7); u.moon.value = T.moon || 0; u.cover.value = W.c; u.cl.value = c(T.cl); u.ca.value = c(T.ca);
  const dl = V3(...T.light).normalize(); { const a = Math.atan2(dl.x, dl.z), e = Math.asin(dl.y), n = clampN(a + L.az * (dl.x > 0 ? 1 : -1) * .6, -1.25, 1.25), v = clampN(e + L.el, .3, 1.2); dl.set(Math.sin(n) * Math.cos(v), Math.sin(v), Math.cos(n) * Math.cos(v)); } U.sunDir.value.set(...T.disc).normalize(); U.hazeA.value = c(T.hA).lerp(c(L.hA, T.moon ? .1 : name === 'dusk' ? .5 : weather === 'storm' ? .4 : .95), L.mix); U.hazeB.value = c(T.hB).lerp(c(L.hB, T.moon ? .16 : name === 'dusk' ? .7 : weather === 'storm' ? .5 : 1), L.mix * .8); U.fogD.value = .00088 * T.haze * W.f * L.fog * FOGK.k; U.fogH.value = weather === 'mist' ? .03 : .011; U.sunCol.value = c(T.sun).multiplyScalar(T.k * .3); U.shade.value = W.c > .9 ? 0 : .22 + W.c * .5; U.wet.value = W.wet || 0; U.wind.value = weather === 'storm' ? 2.6 : W.rain || W.sand ? 1.8 : 1; U.night.value = name === 'night' ? 1 : name === 'dusk' ? .75 : weather === 'storm' ? .4 : 0;
  env.sun.color = c(T.sun); env.sun.intensity = T.k * L.k * (W.c > .9 ? .72 : 1) * (sand ? .7 : 1); env.dir = dl; env.exposure = T.exp * L.exp * (W.dark || 1); env.cl = u.cl.value; env.ca = u.ca.value; env.T = T; env.W = W;
  u.env.value = 1; const sc = new THREE.Scene(), old = env.sky.parent; sc.add(env.sky); const pm = new THREE.PMREMGenerator(env.R); const rt = pm.fromScene(sc, .03, 1, 2000); if (old) old.add(env.sky); u.env.value = 0; if (env.envRT) env.envRT.dispose(); env.envRT = rt; pm.dispose(); env.scene.environment = rt.texture; env.scene.traverse(o => { if (o.material && o.material.envMapIntensity !== undefined) o.material.envMapIntensity = T.amb * L.fill; }); env.amb = T.amb * L.fill; for (const k in MC) if (MC[k].envMapIntensity !== undefined) MC[k].envMapIntensity = env.amb;
}
/* ---- the sun and its shadow rings ---- */
export function makeSuns(scene) { const L = []; for (let i = 0; i < 3; i++) { const l = new THREE.DirectionalLight(i ? 0x000000 : 0xffffff, i ? 0 : 3); l.castShadow = i === 0; l.shadow.bias = [-.0003, -.0005, -.0009][i]; l.shadow.normalBias = [.05, .16, .5][i]; l.visible = i === 0; scene.add(l, l.target); L.push(l); } return L; }
export function ringSuns(L, n, map) { // n: how many rings, map: pixels a side
  const B = n > 1 ? [[62, 48, 20, 430], [175, 120, 20, 620], [620, 330, 20, 1500]] : [[92, 74, 20, 430]]; L.forEach((l, i) => { const on = i < n; l.visible = on || i === 0; l.castShadow = on; const b = B[i], s = l.shadow; if (!b) return; Object.assign(s.camera, { left: -b[0], right: b[0], top: b[1], bottom: -b[1], near: b[2], far: b[3] }); s.camera.updateProjectionMatrix(); const q = i ? Math.min(map, 2048) : map; if (s.mapSize.x !== q) { s.mapSize.set(q, q); s.map && s.map.dispose(); s.map = null; } }); }
export function aimSuns(L, dir, x, y) { const D = [210, 320, 800], Z = [-16, -80, -240]; L.forEach((l, i) => { if (!l.visible) return; const g = [2, 4, 16][i], X = Math.round(x / g) * g; l.target.position.set(X, y - i * 6, Z[i]); l.position.set(X, y - i * 6, Z[i]).addScaledVector(dir, D[i]); l.target.updateMatrixWorld(); l.updateMatrixWorld(); }); }
