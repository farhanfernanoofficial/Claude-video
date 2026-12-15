import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { SimplexNoise } from 'three/addons/math/SimplexNoise.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const P = Object.fromEntries(new URLSearchParams(location.search));
const W = window.innerWidth, H = window.innerHeight;
const simplex = new SimplexNoise({ random: mulberry(11) });
function mulberry(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const rnd = mulberry(42);
const R = (a, b) => a + (b - a) * rnd();
const fbm = (x, y, o = 5) => { let s = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { s += a * simplex.noise(x * f, y * f); f *= 2; a *= 0.5; } return s; };
const fbm3 = (x, y, z, o = 4) => { let s = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { s += a * simplex.noise3d(x * f, y * f, z * f); f *= 2; a *= 0.5; } return s; };
const lerp = (a, b, t) => a + (b - a) * t;
const mix = (c1, c2, t) => [lerp(c1[0], c2[0], t), lerp(c1[1], c2[1], t), lerp(c1[2], c2[2], t)];
const smooth = (e0, e1, x) => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];

function canvasTex(w, h, fn, srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const ctx = c.getContext('2d'); const img = ctx.createImageData(w, h); const d = img.data;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const col = fn(x / w, y / h, x, y); const i = (y * w + x) * 4;
    d[i] = col[0]; d[i + 1] = col[1]; d[i + 2] = col[2]; d[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

// ---------- renderer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Number(P.dpr || 1));
renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = Number(P.exp || 0.82);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color('#140b06');
scene.fog = new THREE.Fog('#140b06', 45, 95);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.32;

const camera = new THREE.PerspectiveCamera(Number(P.fov || 36), W / H, 0.5, 300);
camera.position.set(Number(P.cx || 0), Number(P.cy || 18.5), Number(P.cz || 31));
const target = new THREE.Vector3(0.4, Number(P.ty || 3.4), Number(P.tz || -3.5));
camera.lookAt(target);

// ---------- lights ----------
const key = new THREE.DirectionalLight('#ffd6a3', 3.4);
key.position.set(-26, 22, -6);
key.castShadow = true;
key.shadow.mapSize.set(4096, 4096);
const sc = key.shadow.camera; sc.left = -30; sc.right = 30; sc.top = 30; sc.bottom = -30; sc.near = 1; sc.far = 90;
key.shadow.radius = 6; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
scene.add(key);
const rim = new THREE.DirectionalLight('#ffe9cc', 1.4); rim.position.set(8, 14, -24); scene.add(rim);
const fill = new THREE.HemisphereLight('#ffe4c4', '#3a1d0c', 0.35); scene.add(fill);
const front = new THREE.PointLight('#ffcf9a', 60, 60, 2); front.position.set(10, 16, 22); scene.add(front);

// ---------- table ----------
const plankN = 6;
const plankBase = Array.from({ length: plankN }, () => mix(hex('#5a321a'), hex('#7d4a28'), rnd()));
const woodFn = (u, v) => {
  const p = Math.floor(u * plankN), pu = u * plankN - p;
  const seed = p * 13.7;
  const warp = fbm(u * 4 + seed, v * 0.6, 4) * 1.6;
  const ring = Math.sin((pu * 22 + warp * 6 + seed) * 1.0);
  const fine = fbm(pu * 60 + seed, v * 3, 3);
  let c = plankBase[p];
  c = mix(c, hex('#3b1e0c'), smooth(0.3, 1, ring) * 0.45);
  c = mix(c, hex('#9a6238'), smooth(0.2, 0.6, fine) * 0.25);
  c = mix(c, hex('#2a1408'), 0.18 * smooth(0.3, 0.8, fbm(u * 2 + 9, v * 2, 3)));
  const edge = Math.min(pu, 1 - pu);
  if (edge < 0.012) c = mix(c, hex('#140904'), 0.9);
  return c;
};
const woodTex = canvasTex(1024, 2048, woodFn);
woodTex.repeat.set(1.6, 1.2);
const woodRough = canvasTex(512, 1024, (u, v) => { const r = 150 + 70 * fbm(u * 40, v * 4, 3); return [r, r, r]; }, false);
woodRough.repeat.copy(woodTex.repeat);
const table = new THREE.Mesh(new THREE.PlaneGeometry(130, 130),
  new THREE.MeshStandardMaterial({ map: woodTex, roughnessMap: woodRough, roughness: 1, bumpMap: woodRough, bumpScale: 0.6 }));
table.rotation.x = -Math.PI / 2; table.rotation.z = 0.12; table.receiveShadow = true; scene.add(table);

// ---------- plate ----------
const prof = [[0, 0.32], [8.6, 0.32], [9.4, 0.38], [10.4, 0.6], [12.2, 1.0], [13.4, 1.18], [13.75, 1.12], [13.7, 0.98], [12.6, 0.78], [10.2, 0.2], [8.4, 0.02], [0, 0.02]]
  .map(([r, y]) => new THREE.Vector2(r, y));
const plate = new THREE.Mesh(new THREE.LatheGeometry(prof, 160),
  new THREE.MeshPhysicalMaterial({ color: '#f3f0e9', roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.06, side: THREE.DoubleSide }));
plate.userData.fg = true; plate.castShadow = true; plate.receiveShadow = true; scene.add(plate);
const PT = 0.32; // plate well top

// ---------- textures for lasagna ----------
const LW = 9.2, LH = 4.4, LD = 6.8;
const capW = LW + 1.4, capD = LD + 1.4;
const cheeseH = (x, z) => 0.2 * fbm(x * 0.35, z * 0.35, 4) + 0.16 * smooth(-0.05, 0.6, fbm(x * 0.75 + 7, z * 0.75, 3)) + 0.015 * fbm(x * 2.5, z * 2.5, 2);
const cheeseFn = (u, v) => {
  const x = (u - 0.5) * capW, z = (v - 0.5) * capD;
  const n = (cheeseH(x, z) - 0.06) * 3.0 + 0.12 * fbm(u * 6 + 3, v * 6, 3);
    let c = mix(hex('#efc55e'), hex('#d68f2c'), smooth(-0.5, 0.1, n));
  c = mix(c, hex('#a2521a'), smooth(0.0, 0.45, n) * 0.9);
  c = mix(c, hex('#55240a'), smooth(0.35, 0.7, n) * 0.85);
  const edge = Math.min(u, 1 - u, v, 1 - v);
  c = mix(c, hex('#6e3210'), (1 - smooth(0.0, 0.12, edge)) * 0.7);
  c = mix(c, hex('#ffe08a'), smooth(0.2, 0.6, -n) * 0.35);
  return c;
};
const cheeseTex = canvasTex(1024, 1024, cheeseFn);
const cheeseBump = canvasTex(1024, 1024, (u, v) => {
  const b = fbm(u * 25, v * 25, 2); const val = 128 + 40 * b; return [val, val, val];
}, false);
const cheeseRough = canvasTex(512, 512, (u, v) => { const n = (cheeseH((u - 0.5) * capW, (v - 0.5) * capD) - 0.05) * 3.2; const r = 70 + 140 * smooth(0, 0.6, n); return [r, r, r]; }, false);

// layered side texture (v=0 top)
const layers = [ // [fraction top, type]
  [0.0, 'crust'], [0.07, 'bech'], [0.10, 'sauce'], [0.27, 'pasta'], [0.31, 'bech'], [0.35, 'sauce'], [0.54, 'pasta'], [0.58, 'bech'], [0.62, 'sauce'], [0.83, 'pasta'], [0.88, 'bech'], [0.92, 'pasta']];
function sideFn(seed) {
  return (u, v) => {
    let type = 'pasta';
    for (let i = layers.length - 1; i >= 0; i--) {
      const off = i === 0 ? 0 : 0.022 * fbm(u * 6 + i * 7 + seed, i * 3.1, 4) + 0.008 * simplex.noise(u * 40, i);
      if (v >= layers[i][0] + off) { type = layers[i][1]; break; }
    }
    const n = fbm(u * 30 + seed, v * 30, 3), m = fbm(u * 90 + seed, v * 90, 2);
    let c;
    if (type === 'sauce') {
      const big = fbm(u * 7 + seed, v * 6, 4); const n2 = fbm(u * 14 + seed, v * 12, 3);
      c = mix(hex('#c4521f'), hex('#8c2d10'), smooth(-0.35, 0.35, n2));
      c = mix(c, hex('#5e2410'), smooth(0.1, 0.45, big) * 0.6);        // meat
      c = mix(c, hex('#d0602c'), smooth(0.3, 0.5, -big) * 0.5);        // tomato + oil
    } else if (type === 'pasta') {
      c = mix(hex('#eccb7c'), hex('#cf9c48'), smooth(-0.4, 0.4, n));
      c = mix(c, hex('#c66a2b'), smooth(0.4, 0.6, m) * 0.35);           // sauce stains
    } else if (type === 'bech') {
      c = mix(hex('#f0dfb6'), hex('#d9bb7c'), smooth(-0.4, 0.4, n));
      c = mix(c, hex('#a8452a'), smooth(0.35, 0.6, m) * 0.4);
    } else {
      c = mix(hex('#eaa944'), hex('#9a4f17'), smooth(-0.2, 0.5, n));
      c = mix(c, hex('#5e2a0c'), smooth(0.4, 0.6, m) * 0.6);
    }
    return c;
  };
}
const sideTexA = canvasTex(1024, 1024, sideFn(0));
const sideTexB = canvasTex(1024, 1024, sideFn(50));
const sideBump = canvasTex(1024, 1024, (u, v) => { const val = 128 + 80 * fbm(u * 10, v * 12, 4); return [val, val, val]; }, false);

// ---------- lasagna slice ----------
const slice = new THREE.Group();
slice.position.set(0.6, PT, 0.4);
slice.rotation.y = -0.36;
slice.userData.fg = true; scene.add(slice);

const box = new THREE.BoxGeometry(LW, LH, LD, 90, 44, 70);
const pos = box.attributes.position;
for (let i = 0; i < pos.count; i++) {
  let x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
  const t = (y + LH / 2) / LH;
  const bulge = 0.16 * fbm3(x * 0.35, y * 0.5, z * 0.35, 4) + 0.06 * simplex.noise3d(x * 2, y * 3, z * 2);
  const sx = Math.sign(x) * (Math.abs(x) > LW / 2 - 0.01 ? 1 : 0), sz = Math.sign(z) * (Math.abs(z) > LD / 2 - 0.01 ? 1 : 0);
  x += sx * bulge; z += sz * bulge;
  // slightly slumped top, wider base
  x *= 1 + (1 - t) * 0.02; z *= 1 + (1 - t) * 0.02;
  if (y > LH / 2 - 0.01) y += 0.12 * fbm(x * 0.5, z * 0.5, 4);
  pos.setXYZ(i, x, y + LH / 2, z);
}
box.computeVertexNormals();
const sideMat = (map) => new THREE.MeshPhysicalMaterial({ map, bumpMap: sideBump, bumpScale: 0.9, roughness: 0.5, clearcoat: 0.55, clearcoatRoughness: 0.3 });
const mats = [sideMat(sideTexB), sideMat(sideTexB), new THREE.MeshPhysicalMaterial({ map: cheeseTex, roughness: 0.5 }),
  new THREE.MeshStandardMaterial({ color: '#d9a650' }), sideMat(sideTexA), sideMat(sideTexA)];
const slab = new THREE.Mesh(box, mats); slab.castShadow = true; slab.receiveShadow = true; slice.add(slab);

// cheese cap that overhangs and drapes
const capG = new THREE.PlaneGeometry(capW, capD, 260, 200); capG.rotateX(-Math.PI / 2);
const cp = capG.attributes.position;
for (let i = 0; i < cp.count; i++) {
  let x = cp.getX(i), z = cp.getZ(i);
  let y = LH + 0.12 + cheeseH(x, z);
  const ox = Math.max(0, Math.abs(x) - LW / 2), oz = Math.max(0, Math.abs(z) - LD / 2);
  const o = Math.max(ox, oz);
  const lip = 0.25 + 0.2 * fbm(x * 1.3 + 5, z * 1.3, 3);
  if (o > 0) { y -= Math.pow(o / 0.7, 1.6) * 0.9 * (1 + lip); x -= Math.sign(x) * ox * 0.62; z -= Math.sign(z) * oz * 0.62; }
  cp.setXYZ(i, x, y, z);
}
capG.computeVertexNormals();
const cheeseMat = new THREE.MeshPhysicalMaterial({ map: cheeseTex, bumpMap: cheeseBump, bumpScale: 0.35, roughnessMap: cheeseRough, roughness: 0.85,
  clearcoat: 0.9, clearcoatRoughness: 0.14, sheen: 0.4, sheenColor: new THREE.Color('#ffd27a'), side: THREE.DoubleSide });
const cap = new THREE.Mesh(capG, cheeseMat); cap.castShadow = true; cap.receiveShadow = true; slice.add(cap);

// melted cheese drips (front = +z, right = +x)
const dripMat = new THREE.MeshPhysicalMaterial({ color: '#f0b54c', roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.12, sheen: 0.6, sheenColor: new THREE.Color('#ffe08a') });
function drip(x, z, len, r, side) {
  const pts = [];
  for (let k = 0; k <= 8; k++) { const t = k / 8; pts.push(new THREE.Vector3(0, LH + 0.1 - t * len, 0.16 + 0.05 * Math.sin(t * 2.5))); }
  const curve = new THREE.CatmullRomCurve3(pts);
  const g = new THREE.TubeGeometry(curve, 40, r, 20, false);
  const p = g.attributes.position; const c = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    const ring = Math.floor(i / 21) / 40; const center = curve.getPointAt(Math.min(1, ring));
    c.set(p.getX(i), p.getY(i), p.getZ(i)).sub(center);
    c.multiplyScalar(0.85 + 0.12 * Math.pow(ring, 4) + 0.9 * Math.pow(1 - ring, 4)); c.add(center); p.setXYZ(i, c.x, c.y, c.z);
  }
  g.computeVertexNormals();
  const grp = new THREE.Group();
  const m = new THREE.Mesh(g, dripMat); m.castShadow = true; grp.add(m);
  const end = new THREE.Mesh(new THREE.SphereGeometry(r * 0.92, 20, 16), dripMat); end.position.copy(pts[8]); end.scale.y = 1.25; grp.add(end);
  grp.scale.set(1.7, 1, 0.55);
  if (side) { grp.position.set(LW / 2 + 0.05, 0, z); grp.rotation.y = Math.PI / 2; } else grp.position.set(x, 0, LD / 2 + 0.05);
  slice.add(grp);
}
[[-3.6, 0.9], [-2.1, 0.5], [-0.6, 1.4], [1.0, 0.7], [2.5, 1.1], [3.8, 0.55]].forEach(([x, l]) => drip(x, 0, l, R(0.16, 0.22), false));
[[-2.2, 0.8], [0.2, 1.2], [2.3, 0.6]].forEach(([z, l]) => drip(0, z, l, R(0.15, 0.2), true));

// parmesan + herbs on top
const parm = new THREE.InstancedMesh(new THREE.BoxGeometry(0.05, 0.02, 0.035), new THREE.MeshStandardMaterial({ color: '#fff1cf', roughness: 0.8 }), 120);
const herb = new THREE.InstancedMesh(new THREE.BoxGeometry(0.06, 0.01, 0.04), new THREE.MeshStandardMaterial({ color: '#2d5a1c', roughness: 0.7 }), 70);
const mtx = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
const topY = (x, z) => LH + 0.12 + cheeseH(x, z);
for (const [mesh, n] of [[parm, 120], [herb, 70]]) for (let i = 0; i < n; i++) {
  const x = R(-LW / 2 + 0.2, LW / 2 - 0.2), z = R(-LD / 2 + 0.2, LD / 2 - 0.2);
  e.set(R(-0.4, 0.4), R(0, 6.3), R(-0.4, 0.4)); q.setFromEuler(e);
  const s = R(0.6, 1.5);
  mtx.compose(new THREE.Vector3(x, topY(x, z) + 0.02, z), q, new THREE.Vector3(s, s, s)); mesh.setMatrixAt(i, mtx);
}


// basil leaves
function leaf(len, wid) {
  const s = new THREE.Shape(); s.moveTo(0, 0);
  s.bezierCurveTo(len * 0.25, wid, len * 0.75, wid * 0.9, len, 0);
  s.bezierCurveTo(len * 0.75, -wid * 0.9, len * 0.25, -wid, 0, 0);
  const g = new THREE.ShapeGeometry(s, 24); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, 0.35 * Math.sin(x / len * Math.PI) * 0.6 + Math.abs(z) * 0.35); }
  g.computeVertexNormals(); return g;
}
const leafTex = canvasTex(256, 256, (u, v) => {
  const vein = Math.abs(v - 0.5) < 0.012 || (Math.abs(Math.abs(v - 0.5) - (u % 0.18) * 1.2) < 0.01 && Math.abs(v - 0.5) < 0.3);
  let c = mix(hex('#3f8a2c'), hex('#1f5216'), smooth(0, 1, u * 0.5 + 0.3 * fbm(u * 6, v * 6, 3)));
  if (vein) c = mix(c, hex('#8fca6a'), 0.6); return c;
});
leafTex.wrapS = leafTex.wrapT = THREE.ClampToEdgeWrapping;
const leafMat = new THREE.MeshPhysicalMaterial({ map: leafTex, roughness: 0.4, clearcoat: 0.6, side: THREE.DoubleSide });
const l1 = new THREE.Mesh(leaf(2.4, 0.85), leafMat); l1.position.set(-0.8, topY(-0.8, 0.4) + 0.08, 0.4); l1.rotation.y = 0.5; l1.castShadow = true;
const l2 = new THREE.Mesh(leaf(2.0, 0.75), leafMat); l2.position.set(-0.7, topY(-0.7, 0.3) + 0.12, 0.3); l2.rotation.y = -0.6; l2.castShadow = true;
const l3 = new THREE.Mesh(leaf(1.3, 0.5), leafMat); l3.position.set(-0.75, topY(-0.75, 0.35) + 0.16, 0.35); l3.rotation.y = 1.7;
slice.add(l1, l2, l3);

// sauce pooled on the plate
const sauceMat = new THREE.MeshPhysicalMaterial({ color: '#7a1c08', roughness: 0.25, clearcoat: 1, clearcoatRoughness: 0.05, bumpMap: sideBump, bumpScale: 0.25 });
function pool(x, z, rx, rz, seed) {
  const s = new THREE.Shape(); const N = 48;
  for (let k = 0; k <= N; k++) {
    const a = k / N * Math.PI * 2; const r = 1 + 0.16 * simplex.noise(Math.cos(a) * 1.1 + seed, Math.sin(a) * 1.1);
    const px = Math.cos(a) * rx * r, pz = Math.sin(a) * rz * r;
    k ? s.lineTo(px, pz) : s.moveTo(px, pz);
  }
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.02, bevelEnabled: true, bevelThickness: 0.13, bevelSize: 0.22, bevelSegments: 6, curveSegments: 48 });
  g.rotateX(Math.PI / 2);
  const m = new THREE.Mesh(g, sauceMat); m.userData.fg = true; m.position.set(x, PT + 0.1, z); m.receiveShadow = true; scene.add(m);
}
pool(-2.4, 4.7, 1.3, 0.45, 1); pool(5.5, 1.8, 0.45, 1.1, 7);
// meat crumbs in the sauce
const crumbs = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.16, 1), new THREE.MeshPhysicalMaterial({ color: '#4a1206', roughness: 0.5, clearcoat: 0.8 }), 90);
for (let i = 0; i < 90; i++) {
  const spots = [[-3.2, 4.8, 2.2, 0.7], [2.6, 5.3, 1.8, 0.6], [5.6, 1.6, 0.7, 1.6]];
  const [cx, cz, rx, rz] = spots[i % 3]; const a = R(0, 6.28), r = Math.sqrt(rnd());
  e.set(R(0, 3), R(0, 3), 0); q.setFromEuler(e); const s = R(0.6, 1.8);
  mtx.compose(new THREE.Vector3(cx + Math.cos(a) * rx * r, PT + 0.18, cz + Math.sin(a) * rz * r), q, new THREE.Vector3(s, s * 0.7, s)); crumbs.setMatrixAt(i, mtx);
}


// ---------- napkin + fork (front right) ----------
const linen = canvasTex(512, 512, (u, v) => {
  let c = mix(hex('#efe7d8'), hex('#ddd1bb'), 0.5 + 0.5 * Math.sin(u * 900) * Math.sin(v * 900));
  c = mix(c, hex('#d3c5aa'), smooth(0, 0.6, fbm(u * 8, v * 8, 3)) * 0.4);
  if ((u > 0.12 && u < 0.16) || (u > 0.19 && u < 0.205)) c = mix(c, hex('#a33a22'), 0.85);
  return c;
});
const napG = new THREE.BoxGeometry(7, 0.18, 12, 40, 1, 60);
const np = napG.attributes.position;
for (let i = 0; i < np.count; i++) np.setY(i, np.getY(i) + 0.08 * fbm(np.getX(i) * 0.4, np.getZ(i) * 0.4, 3));
napG.computeVertexNormals();
const napkin = new THREE.Mesh(napG, new THREE.MeshStandardMaterial({ map: linen, roughness: 0.95 }));
napkin.position.set(13.2, 0.09, 9.5); napkin.rotation.y = 0.18; napkin.receiveShadow = true; napkin.castShadow = true; scene.add(napkin);
const steel = new THREE.MeshStandardMaterial({ color: '#d9dadc', metalness: 1, roughness: 0.16 });
const fork = new THREE.Group();
const handle = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 7, 8, 24), steel); handle.rotation.x = Math.PI / 2; handle.scale.set(1.5, 1, 0.45); handle.position.z = 3; fork.add(handle);
const neck = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.12, 1.8), steel); neck.position.z = -1.4; fork.add(neck);
for (let k = 0; k < 4; k++) { const t = new THREE.Mesh(new THREE.CapsuleGeometry(0.07, 2.4, 4, 10), steel); t.rotation.x = Math.PI / 2; t.position.set(-0.36 + k * 0.24, 0.04, -3.4); fork.add(t); }
fork.position.set(13.4, 0.42, 9.2); fork.rotation.y = 0.2; fork.traverse(o => { o.castShadow = true; }); scene.add(fork);

// ---------- wine glass (back left) ----------
const bowlProf = [[0.0, 0], [2.6, 0.6], [3.2, 2.2], [3.0, 4.6], [2.7, 5.8], [2.66, 5.8], [2.92, 4.6], [3.12, 2.2], [2.52, 0.68], [0.0, 0.08]].map(([r, y]) => new THREE.Vector2(r, y));
const glassMat = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: 0.03, transmission: 1, thickness: 0.15, ior: 1.5, transparent: true, opacity: 0.35, envMapIntensity: 1.5 });
const glass = new THREE.Group();
const bowl = new THREE.Mesh(new THREE.LatheGeometry(bowlProf, 96), glassMat); bowl.position.y = 6.2; glass.add(bowl);
const wineProf = [[0, 0.1], [2.5, 0.68], [3.08, 2.2], [3.05, 2.8], [0, 2.8]].map(([r, y]) => new THREE.Vector2(r, y));
const wine = new THREE.Mesh(new THREE.LatheGeometry(wineProf, 96), new THREE.MeshPhysicalMaterial({ color: '#4a0611', roughness: 0.05, clearcoat: 1, transmission: 0.25, thickness: 3, attenuationColor: new THREE.Color('#5a0010'), attenuationDistance: 1 }));
wine.position.y = 6.2; glass.add(wine);
const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.22, 6.2, 24), glassMat); stem.position.y = 3.1; glass.add(stem);
const foot = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.5, 0.12, 64), glassMat); foot.position.y = 0.06; glass.add(foot);
glass.position.set(-7.5, 0, -17); glass.traverse(o => { o.castShadow = true; }); scene.add(glass);

// ---------- baking dish with the rest of the lasagna (back right) ----------
const dish = new THREE.Group();
const ceramic = new THREE.MeshPhysicalMaterial({ color: '#efe6d6', roughness: 0.3, clearcoat: 0.8 });
const dw = 22, dd = 15, dh = 4.4, wt = 0.7;
[[0, dh / 2, dd / 2, dw, dh, wt], [0, dh / 2, -dd / 2, dw, dh, wt], [dw / 2, dh / 2, 0, wt, dh, dd], [-dw / 2, dh / 2, 0, wt, dh, dd], [0, 0.2, 0, dw, 0.4, dd]]
  .forEach(([x, y, z, a, b, c]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(a, b, c), ceramic); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; dish.add(m); });
const restG = new THREE.PlaneGeometry(dw - wt, dd - wt, 120, 80); restG.rotateX(-Math.PI / 2);
const rp = restG.attributes.position; for (let i = 0; i < rp.count; i++) rp.setY(i, dh - 0.4 + 0.25 * fbm(rp.getX(i) * 0.4, rp.getZ(i) * 0.4, 4));
restG.computeVertexNormals();
const rest = new THREE.Mesh(restG, cheeseMat); dish.add(rest);
dish.position.set(9, 0, -30); dish.rotation.y = -0.25; scene.add(dish);

// ---------- steam ----------
const steamTex = canvasTex(256, 256, (u, v) => { const d = Math.hypot(u - 0.5, v - 0.5) * 2; const a = Math.max(0, 1 - d); const n = 0.6 + 0.4 * fbm(u * 4, v * 4, 3); const val = 255 * a * a * n; return [val, val, val]; }, false);
const steamMat = new THREE.SpriteMaterial({ map: steamTex, color: '#ffffff', transparent: true, opacity: Number(P.steam || 0.07), depthWrite: false, blending: THREE.AdditiveBlending });
for (let i = 0; i < 26; i++) {
  const sp = new THREE.Sprite(steamMat.clone());
  const h = R(0, 1);
  sp.position.set(R(-3.5, 3.5) + Math.sin(h * 6) * 1.2, LH + 1.5 + h * 9, R(-2, 2));
  const s = 2 + h * 5; sp.scale.set(s, s * 1.6, 1);
  sp.material.opacity *= (1 - h) * 1.2; sp.material.rotation = R(0, 6);
  slice.add(sp);
}

// ---------- render ----------
if (P.mode === 'mask') {
  scene.children.forEach(o => { if (!o.userData.fg && !o.isLight) o.visible = false; });
  scene.traverse(o => { if (o.isSprite) o.visible = false; });
  scene.background = new THREE.Color('#000000'); scene.fog = null;
  scene.overrideMaterial = new THREE.MeshBasicMaterial({ color: '#ffffff' });
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.render(scene, camera); requestAnimationFrame(() => { renderer.render(scene, camera); window.__done = true; });
} else {
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  composer.addPass(new OutputPass());
  composer.render();
  requestAnimationFrame(() => { composer.render(); window.__done = true; });
}
