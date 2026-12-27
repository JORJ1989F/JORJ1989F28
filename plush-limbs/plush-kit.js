/* PlushKit: load, pose, recolor and animate plush limbs in any three.js game.
   Works with a script tag (window.PlushKit) and any three.js from r125 up.

     const kit  = PlushKit(THREE);
     const paw  = await kit.load('glb/house-cat_front_L.glb', { fur: 16 });
     scene.add(paw.group);
     paw.toe('Inner toe', { curl: 40, spread: 10 });   // degrees
     paw.play('Wiggle');                               // Wiggle, Curl or Splay
     paw.color('Fur', '#7ec8e3');
     // each frame:  paw.update(deltaSeconds)

   Whole animals:
     const list = (await (await fetch('manifest.json')).json()).animals;
     const cat  = await kit.assemble('', list.find(a => a.name === 'House cat'));
     scene.add(cat.group); cat.play('Wiggle'); cat.piece('Left front paw').toe('Inner toe', { curl: 40 });   */
(function (root) {
  'use strict';
  const RAD = Math.PI / 180;
  root.PlushKit = function (THREE) {
    let strands;
    function strandMap() {
      if (strands) return strands;
      const N = 512, d = new Uint8Array(N * N * 4), R = 3.3; let s = 7;
      const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 9500; i++) {
        const x = rnd() * N, y = rnd() * N, h = 150 + rnd() * 105, t = 200 + rnd() * 55;
        for (let a = -4; a <= 4; a++) for (let b = -4; b <= 4; b++) {
          const v = h * (1 - Math.hypot(a, b) / R), k = 4 * ((((y + b) | 0) + N) % N * N + (((x + a) | 0) + N) % N);
          if (v > d[k]) { d[k] = v; d[k + 1] = t; }
        }
      }
      for (let i = 3; i < d.length; i += 4) d[i] = 255;
      strands = new THREE.DataTexture(d, N, N, THREE.RGBAFormat);
      strands.wrapS = strands.wrapT = THREE.RepeatWrapping; strands.magFilter = THREE.LinearFilter;
      strands.minFilter = THREE.LinearMipmapLinearFilter; strands.generateMipmaps = true; strands.anisotropy = 4; strands.needsUpdate = true;
      return strands;
    }
    function material(info, h, side) {
      const fuzzy = info.pile > 0;
      const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: fuzzy ? 0.95 : 0.45, metalness: 0 });
      if (!fuzzy) return m;
      m.onBeforeCompile = sh => {
        sh.uniforms.uH = { value: h }; sh.uniforms.uPile = { value: info.pile }; sh.uniforms.uMap = { value: strandMap() };
        sh.uniforms.uScale = { value: info.pile > 0.02 ? 1.5 : 3 }; sh.uniforms.uGroom = { value: (info.groom || 0.5) * 0.55 };
        sh.vertexShader = 'uniform float uH,uPile,uGroom;varying vec2 vFur;attribute vec2 furuv;\n' + sh.vertexShader.replace('#include <begin_vertex>',
          `#include <begin_vertex>
           vFur=furuv; float hi=smoothstep(.5,1.1,position.y); vec3 comb=vec3(0.,-.9*hi-.15,.8*(1.-hi)); comb-=dot(comb,normal)*normal;
           transformed+=(normal+comb*uGroom*(.6+uH))*uPile*uH;`);
        sh.fragmentShader = 'uniform float uH,uScale;uniform sampler2D uMap;varying vec2 vFur;\n' + sh.fragmentShader.replace('#include <color_fragment>',
          `#include <color_fragment>
           vec4 st=texture2D(uMap,vFur*uScale); if(uH>0.&&st.r<uH*.97)discard;
           diffuseColor.rgb*=mix(${info.pile > 0.02 ? '.60' : '.88'},1.12,uH)*mix(.86,1.08,st.g);`);
      };
      m.customProgramCacheKey = () => 'plush' + (info.pile > 0.02);
      return m;
    }
    function parse(buf, opt) {
      const dv = new DataView(buf), jl = dv.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jl))), off = 28 + jl;
      const TY = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array, 5121: Uint8Array }, SZ = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
      const arr = i => { const a = J.accessors[i], v = J.bufferViews[a.bufferView]; return new TY[a.componentType](buf.slice(off + v.byteOffset, off + v.byteOffset + v.byteLength)); };
      const attr = i => new THREE.BufferAttribute(arr(i), SZ[J.accessors[i].type], !!J.accessors[i].normalized);
      const joints = J.skins[0].joints, bones = [], byName = {}, info = J.nodes[0].extras, parts = {};
      joints.forEach(n => { const nd = J.nodes[n], b = new THREE.Bone(); b.name = nd.name; b.position.fromArray(nd.translation); b.userData = Object.assign({ p: { curl: 0, spread: 0, twist: 0, x: 0 }, rest: b.position.clone() }, nd.extras); for (const k of ['curl', 'spread', 'twist', 'tail']) b.userData[k + 'V'] = new THREE.Vector3().fromArray(nd.extras[k]); bones.push(b); byName[nd.name] = b; });
      joints.forEach((n, i) => (J.nodes[n].children || []).forEach(c => bones[i].add(bones[joints.indexOf(c)])));
      const group = new THREE.Group(), body = new THREE.Group(); group.name = J.nodes[0].name; group.add(body); body.add(bones[0]); group.updateMatrixWorld(true);
      const ib = arr(J.skins[0].inverseBindMatrices), inv = bones.map((_, i) => new THREE.Matrix4().fromArray(ib, i * 16)), skel = new THREE.Skeleton(bones, inv), fur = opt.fur === undefined ? 16 : opt.fur;
      for (const pr of J.meshes[0].primitives) {
        const g = new THREE.BufferGeometry(), a = pr.attributes, mt = J.materials[pr.material];
        g.setAttribute('position', attr(a.POSITION)); g.setAttribute('normal', attr(a.NORMAL)); const uv = attr(a.TEXCOORD_0); g.setAttribute('uv', uv); g.setAttribute('furuv', uv);
        g.setAttribute('color', attr(a.COLOR_0)); g.setAttribute('skinIndex', attr(a.JOINTS_0)); g.setAttribute('skinWeight', attr(a.WEIGHTS_0)); g.setIndex(new THREE.BufferAttribute(arr(pr.indices), 1));
        const P = parts[mt.name] = { name: mt.name, info: mt.extras, geometry: g, meshes: [], base: arr(a.COLOR_0) }, L = mt.extras.pile > 0.02 ? fur : mt.extras.pile > 0 && fur ? 4 : 0;
        for (let i = 0; i <= L; i++) { const m = new THREE.SkinnedMesh(g, material(mt.extras, L ? i / L : 0)); m.name = mt.name + (i ? '_fur' + i : ''); m.frustumCulled = false; m.castShadow = !i; m.bind(skel, new THREE.Matrix4()); body.add(m); P.meshes.push(m); }
      }
      const clips = {}; (J.animations || []).forEach(an => clips[an.name] = an.channels.map(c => { const s = an.samplers[c.sampler]; return { b: bones[joints.indexOf(c.target.node)], t: arr(s.input), q: arr(s.output) }; }));
      const q = new THREE.Quaternion(), q2 = new THREE.Quaternion(); let clip = null, time = 0, loop = true, speed = 1;
      const limb = {
        group, bones, byName, parts, info, skeleton: skel, clips: Object.keys(clips),
        /** groups of joints that belong together: {'Inner toe': [bone, bone, claw]} */
        groups: bones.reduce((o, b) => ((o[b.userData.group] = o[b.userData.group] || []).push(b), o), {}),
        apply(b) { const u = b.userData, p = u.p; b.quaternion.setFromAxisAngle(u.spreadV, p.spread * RAD).multiply(q.setFromAxisAngle(u.curlV, p.curl * RAD)).multiply(q2.setFromAxisAngle(u.twistV, p.twist * RAD)); b.position.copy(u.rest); if (p.x) b.position.addScaledVector(u.tailV, p.x); },
        /** move one joint; values in degrees, x slides it along its length (-1..1) */
        joint(name, v) { const b = byName[name]; Object.assign(b.userData.p, v); limb.apply(b); return limb; },
        /** move a whole toe, finger, feather...: curl is shared by its joints */
        toe(name, v) { (limb.groups[name] || []).forEach((b, i) => { if (b.userData.kind === 'claw') return; if (v.curl !== undefined) b.userData.p.curl = v.curl; if (!i) { if (v.spread !== undefined) b.userData.p.spread = v.spread; if (v.twist !== undefined) b.userData.p.twist = v.twist; } limb.apply(b); }); return limb; },
        getPose() { const o = {}; bones.forEach(b => { const p = b.userData.p; if (p.curl || p.spread || p.twist || p.x) o[b.name] = Object.assign({}, p); }); return o; },
        setPose(o) { bones.forEach(b => { b.userData.p = Object.assign({ curl: 0, spread: 0, twist: 0, x: 0 }, (o || {})[b.name]); limb.apply(b); }); return limb; },
        play(name, o) { clip = clips[name] || null; time = 0; loop = !o || o.loop !== false; speed = (o && o.speed) || 1; if (!clip) bones.forEach(limb.apply); return limb; },
        stop() { return limb.play(null); },
        update(dt) { if (!clip) return; time += dt * speed; if (!loop && time >= 2) { limb.stop(); return; } bones.forEach(limb.apply); for (const c of clip) { const x = (time % 2) / 2 * (c.t.length - 1), i = Math.min(x | 0, c.t.length - 2); q.fromArray(c.q, i * 4).slerp(q2.fromArray(c.q, i * 4 + 4), x - i); c.b.quaternion.multiply(q); } },
        /** recolor a part and keep its pattern; no color puts the original back */
        color(name, hex) {
          const P = parts[name], at = P.geometry.attributes.color, a = at.array, s = P.base; if (!hex) a.set(s); else {
            const c = new THREE.Color(hex), n = s.length; let mean = 0; const lum = i => (.3 * s[i] + .6 * s[i + 1] + .1 * s[i + 2]) / 65535; let top = 0; for (let i = 0; i < n; i += 4) { const l = lum(i); mean += l; if (l > top) top = l; } mean /= n / 4;
            for (let i = 0; i < n; i += 4) { const k = Math.min(1.6, Math.pow((lum(i) + .01) / (mean * .5 + top * .5 + .01), .8)); a[i] = Math.min(65535, c.r * k * 65535); a[i + 1] = Math.min(65535, c.g * k * 65535); a[i + 2] = Math.min(65535, c.b * k * 65535); }
          } at.needsUpdate = true; return limb;
        },
        /** the limb exactly as posed now, as OBJ text (with vertex colors) */
        toOBJ(root, start) {
          root = root || group; root.updateMatrixWorld(true); skel.update(); const inv = new THREE.Matrix4().copy(root.matrixWorld).invert(), M = bones.map((b, i) => new THREE.Matrix4().multiplyMatrices(inv, b.matrixWorld).multiply(skel.boneInverses[i])), out = ['# ' + group.name, 'o ' + group.name], v = new THREE.Vector3(), t = new THREE.Vector3(), r = new THREE.Vector3(); let b0 = start || 1; const sr = x => (x <= .0031308 ? 12.92 * x : 1.055 * Math.pow(x, 1 / 2.4) - .055).toFixed(3);
          for (const P of Object.values(parts)) {
            const g = P.geometry.attributes, n = g.position.count, vn = [], vt = [];
            for (let i = 0; i < n; i++) for (const [at, w, dst] of [[g.position, 1, out], [g.normal, 0, vn]]) { v.fromBufferAttribute(at, i); r.set(0, 0, 0); for (let k = 0; k < 4; k++) { const wt = g.skinWeight.array[i * 4 + k] / 255; if (!wt) continue; t.copy(v); w ? t.applyMatrix4(M[g.skinIndex.array[i * 4 + k]]) : t.transformDirection(M[g.skinIndex.array[i * 4 + k]]); r.addScaledVector(t, wt); } if (w) { const c = g.color.array; dst.push('v ' + r.x.toFixed(4) + ' ' + r.y.toFixed(4) + ' ' + r.z.toFixed(4) + ' ' + sr(c[i * 4] / 65535) + ' ' + sr(c[i * 4 + 1] / 65535) + ' ' + sr(c[i * 4 + 2] / 65535)); vt.push('vt ' + g.uv.getX(i).toFixed(4) + ' ' + g.uv.getY(i).toFixed(4)); } else { r.normalize(); dst.push('vn ' + r.x.toFixed(3) + ' ' + r.y.toFixed(3) + ' ' + r.z.toFixed(3)); } }
            for (const s of vt) out.push(s); for (const s of vn) out.push(s); out.push('g ' + (root === group ? '' : group.name + '_') + P.name.replace(/ /g, '_')); const ix = P.geometry.index.array; for (let i = 0; i < ix.length; i += 3) out.push('f ' + [0, 1, 2].map(k => { const x = ix[i + k] + b0; return x + '/' + x + '/' + x; }).join(' ')); b0 += n;
          } limb.nextVertex = b0; return out.join('\n');
        },
        /** where the limb joins a body, in the limb's own space */
        socket: new THREE.Vector3().fromArray(info.socket),
        dispose() { group.removeFromParent && group.removeFromParent(); Object.values(parts).forEach(P => { P.geometry.dispose(); P.meshes.forEach(m => m.material.dispose()); }); }
      };
      return limb;
    }
    const cache = {}, grab = url => cache[url] || (cache[url] = fetch(url).then(r => { if (!r.ok) { delete cache[url]; throw new Error(url + ': ' + r.status); } return r.arrayBuffer(); }));
    /** Build a whole animal: its body with every limb on. entry = one animal from manifest.json, base = folder with glb/.
        Swap limbs between animals: { limbs: { front: 'lion_front', back: 'duck_back' } } */
    async function assemble(base, entry, opt) {
      opt = opt || {}; const parts = {}; entry.parts.forEach(p => parts[p.slot] = p); const fur = opt.fur === undefined ? 12 : opt.fur, dir = base ? base.replace(/\/?$/, '/') : '';
      const body = parse(await grab(dir + (parts.body.base || '') + 'glb/' + parts.body.files[0] + '.glb'), { fur }), group = new THREE.Group(), pieces = [{ name: 'Body', slot: 'body', side: 'center', limb: body }], n = {}; group.name = entry.name; group.add(body.group); group.updateMatrixWorld(true);
      const jobs = body.info.sockets.map(async s => {
        const p = parts[s.slot], swap = opt.limbs && opt.limbs[s.slot]; if (!p && !swap) return null; const two = swap ? !/_(tail|part|head)$/.test(swap) : p.files.length > 1, stem = swap || p.files[0].replace(/_L$/, '');
        const limb = parse(await grab(dir + (p && !swap ? p.base || '' : '') + 'glb/' + stem + (two ? s.side === 'right' ? '_R' : '_L' : '') + '.glb'), { fur: s.slot === 'head' ? fur : Math.ceil(fur * .6) }); return { s, p, limb };
      });
      for (const j of await Promise.all(jobs)) { if (!j) continue;
        const { s, p, limb } = j, q = new THREE.Quaternion().fromArray(s.rotation), at = new THREE.Vector3().fromArray(s.position).sub(limb.socket.clone().multiplyScalar(s.scale).applyQuaternion(q)), bone = body.byName[s.joint], m = new THREE.Matrix4().compose(at, q, new THREE.Vector3(s.scale, s.scale, s.scale));
        m.premultiply(new THREE.Matrix4().copy(bone.matrixWorld).invert()).decompose(limb.group.position, limb.group.quaternion, limb.group.scale); bone.add(limb.group);
        const lb = (p ? p.label : s.slot), nm = (s.side === 'center' ? '' : s.side === 'left' ? 'Left ' : 'Right ') + (s.side === 'center' ? lb : lb[0].toLowerCase() + lb.slice(1)), c = n[nm] = (n[nm] || 0) + 1; pieces.push({ name: nm + (c > 1 ? ' ' + c : ''), slot: s.slot, side: s.side, limb });
      }
      group.updateMatrixWorld(true);
      const all = f => pieces.forEach(p => f(p.limb)), head = body.info.sockets.find(s => s.slot === 'head');
      return { group, body, pieces, headSocket: head, piece: name => (pieces.find(p => p.name === name) || {}).limb, play(c, o) { all(l => l.play(c, o)); return this; }, stop() { all(l => l.stop()); }, update(dt) { all(l => l.update(dt)); }, setPose(o) { all(l => l.setPose(o)); return this; },
        blink(t) { const h = this.piece('Face'); if (!h) return; for (const n of ['lid0', 'lid1']) if (h.byName[n]) h.joint(n, { curl: t * 62 }); },
        toOBJ() { let b = 1; const o = []; all(l => { o.push(l.toOBJ(group, b)); b = l.nextVertex; }); return o.join('\n'); }, dispose() { group.removeFromParent && group.removeFromParent(); all(l => l.dispose()); } };
    }
    return { assemble, parse: (buf, opt) => parse(buf, opt || {}), load: (url, opt) => fetch(url).then(r => { if (!r.ok) throw new Error(url + ': ' + r.status); return r.arrayBuffer(); }).then(b => parse(b, opt || {})) };
  };
})(typeof window !== 'undefined' ? window : globalThis);
