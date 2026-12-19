// M0 test viewer: loads the spike GLB, layer switches, frame-time readout.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(window.devicePixelRatio);
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.1;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8fa3bf);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.45;

const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.05, 200);
camera.position.set(1.2, 1.55, 3.6);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 1.1, 0);
controls.enableDamping = true;

scene.add(new THREE.HemisphereLight(0xbcd0ff, 0x6b5233, 0.6));
const sun = new THREE.DirectionalLight(0xffd2a0, 3.2);
sun.position.set(-8, 6, -5); // low evening sun from the west (glTF: Blender -Y front is +Z)
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
sun.shadow.camera.left = -10; sun.shadow.camera.right = 10;
sun.shadow.camera.top = 10; sun.shadow.camera.bottom = -10;
sun.shadow.bias = -0.0004;
scene.add(sun);
const fill = new THREE.DirectionalLight(0xfff1e0, 0.8);
fill.position.set(2, 3, 4);
scene.add(fill);

const ground = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ color: 0x9c7f5c, roughness: 0.95 }));
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

const status = document.getElementById('status');
const layersEl = document.getElementById('layers');
const LAYERS = ['Garment_BlueCoat', 'Covering_Linen', 'Test_Frames', 'Priest_Beard', 'Priest_Hair'];

new GLTFLoader().load(`${import.meta.env.BASE_URL}models/m0.glb`, (gltf) => {
  gltf.scene.traverse((o) => {
    if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; }
    // MPFB exports skin, eyes and hair as BLEND; blended meshes skip depth, so the hair cap drew over the face.
    if (o.isMesh && o.material.transparent) {
      Object.assign(o.material, { transparent: false, depthWrite: true, alphaTest: 0.5, alphaToCoverage: true });
    }
  });
  scene.add(gltf.scene);
  for (const name of LAYERS) {
    const node = gltf.scene.getObjectByName(name);
    if (!node) continue;
    const label = document.createElement('label');
    const box = document.createElement('input');
    box.type = 'checkbox';
    box.checked = true;
    box.dataset.layer = name;
    box.addEventListener('change', () => { node.visible = box.checked; });
    label.append(box, ' ', name.replace(/_/g, ' '));
    layersEl.append(label);
  }
  status.textContent = 'Drag to orbit · scroll to zoom';
  window.__m0 = { loaded: true, nodes: LAYERS.filter((n) => gltf.scene.getObjectByName(n)) };
}, undefined, (err) => { status.textContent = `Load failed: ${err.message || err}`; });

// frame-time readout (GPU-bound estimate from rAF deltas)
const statsEl = document.getElementById('stats');
let last = performance.now();
const deltas = [];
window.__stats = { avgMs: 0 };
function tick(now) {
  deltas.push(now - last);
  last = now;
  if (deltas.length > 120) deltas.shift();
  const avg = deltas.reduce((a, b) => a + b, 0) / deltas.length;
  window.__stats.avgMs = avg;
  statsEl.textContent = `${avg.toFixed(1)} ms/frame · ${(1000 / avg).toFixed(0)} fps · ${renderer.info.render.triangles.toLocaleString()} tris`;
  controls.update();
  renderer.render(scene, camera);
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);

// Synchronous frame time at a target resolution (rAF deltas are throttled when the tab is hidden).
window.__bench = (n = 60, w = 2560, h = 1440) => {
  const gl = renderer.getContext();
  const px = new Uint8Array(4);
  const flush = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
  renderer.setPixelRatio(1);
  renderer.setSize(w, h, false);
  renderer.render(scene, camera);
  flush();
  const t = performance.now();
  for (let i = 0; i < n; i++) renderer.render(scene, camera);
  flush();
  const ms = (performance.now() - t) / n;
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.setSize(window.innerWidth, window.innerHeight);
  return ms;
};

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
