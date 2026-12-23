import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { VEHICLES_META, VEHICLES_B64 } from './vehicles_data.js';

const CAT_LABELS = {
  all: '全部',
  body: '車體外殼',
  glass: '玻璃燈組',
  opening: '開閉機構',
  interior: '座艙內裝',
  battery: '電池電驅',
  chassis: '底盤懸吊',
  wheels: '輪圈煞車',
  thermal: '熱管理電控',
};

const SRC_LABELS = {
  all: '全部來源',
  official: '官方尺寸',
  teardown: '拆解實測',
  est: '比例推定',
};

const AMBIENT_COLORS = [
  { name: '冰藍', hex: 0x38bdf8 },
  { name: '紫羅蘭', hex: 0xa78bfa },
  { name: '烈焰紅', hex: 0xf43f5e },
  { name: '翡翠綠', hex: 0x10b981 },
  { name: '琥珀金', hex: 0xf59e0b },
  { name: '純白', hex: 0xf8fafc },
];

const AMBIENT_MODES = [
  { id: 'static', label: '恆亮' },
  { id: 'breathe', label: '呼吸' },
  { id: 'rainbow', label: '彩虹流動' },
];

const PAINT_FINISHES = [
  { id: 'auto', label: '預設質感' },
  { id: 'metallic', label: '亮面金屬烤漆' },
  { id: 'satin', label: '緞面消光' },
  { id: 'matte', label: '極霧改色膜' },
];

const PAINT_COLORS = [
  {
    id: 'stock',
    name: '原廠原色',
    hex: null,
    swatch: 'radial-gradient(circle at 32% 28%, #f1f5f9 0%, #94a3b8 48%, #334155 100%)',
  },
  {
    id: 'white',
    name: '珍珠白多層漆',
    hex: 0xeef2f6,
    metalness: 0.18,
    roughness: 0.25,
    clearcoat: 1.0,
    clearcoatRoughness: 0.055,
    envMapIntensity: 1.28,
    iridescence: 0.18,
    swatch: 'radial-gradient(circle at 32% 28%, #ffffff 0%, #e5ebf2 52%, #b8c2ce 100%)',
  },
  {
    id: 'black',
    name: '曜石黑',
    hex: 0x0c0f14,
    metalness: 0.34,
    roughness: 0.24,
    clearcoat: 1.0,
    clearcoatRoughness: 0.045,
    envMapIntensity: 1.65,
    iridescence: 0.0,
    swatch: 'radial-gradient(circle at 30% 26%, #4b5563 0%, #151922 44%, #05070a 100%)',
  },
  {
    id: 'blue',
    name: '深海金屬藍',
    hex: 0x12326b,
    metalness: 0.72,
    roughness: 0.27,
    clearcoat: 1.0,
    clearcoatRoughness: 0.055,
    envMapIntensity: 1.5,
    iridescence: 0.12,
    swatch: 'radial-gradient(circle at 30% 26%, #60a5fa 0%, #1d4ed8 38%, #0b1f48 100%)',
  },
  {
    id: 'red',
    name: '烈焰寶石紅',
    hex: 0x8f1119,
    metalness: 0.66,
    roughness: 0.25,
    clearcoat: 1.0,
    clearcoatRoughness: 0.05,
    envMapIntensity: 1.55,
    iridescence: 0.1,
    swatch: 'radial-gradient(circle at 30% 26%, #f87171 0%, #b91c1c 38%, #54090e 100%)',
  },
  {
    id: 'gray',
    name: '隱形鐵灰',
    hex: 0x313842,
    metalness: 0.78,
    roughness: 0.27,
    clearcoat: 0.96,
    clearcoatRoughness: 0.065,
    envMapIntensity: 1.48,
    iridescence: 0.0,
    swatch: 'radial-gradient(circle at 30% 26%, #94a3b8 0%, #475569 44%, #1e242c 100%)',
  },
  {
    id: 'silver',
    name: '快銀液態金屬',
    hex: 0xb9c0c9,
    metalness: 0.88,
    roughness: 0.19,
    clearcoat: 1.0,
    clearcoatRoughness: 0.045,
    envMapIntensity: 1.62,
    iridescence: 0.08,
    swatch: 'radial-gradient(circle at 30% 26%, #ffffff 0%, #cbd5e1 44%, #64748b 100%)',
  },
  {
    id: 'gold',
    name: '香檳賽博金',
    hex: 0xc5a86c,
    metalness: 0.86,
    roughness: 0.23,
    clearcoat: 0.82,
    clearcoatRoughness: 0.09,
    envMapIntensity: 1.52,
    iridescence: 0.08,
    swatch: 'radial-gradient(circle at 30% 26%, #fef08a 0%, #c8a45d 44%, #6b5324 100%)',
  },
  {
    id: 'green',
    name: '緞面軍綠',
    hex: 0x324230,
    metalness: 0.42,
    roughness: 0.39,
    clearcoat: 0.34,
    clearcoatRoughness: 0.32,
    envMapIntensity: 1.22,
    iridescence: 0.0,
    swatch: 'radial-gradient(circle at 30% 26%, #869b7f 0%, #42553f 48%, #1e281d 100%)',
  },
];

const LIGHT_PRESETS = [
  {
    id: 'studio',
    label: '日光棚拍',
    bg: 0xcbd5e1,
    fog: 0xcbd5e1,
    floor: 0xd8e0ea,
    gridMain: 0x94a3b8,
    gridSub: 0xbfc9d6,
    hemi: 1.15,
    key: 2.35,
    rim: 0.95,
    fill: 0.75,
    env: 0.95,
    exposure: 1.15,
  },
  {
    id: 'showroom',
    label: '明亮展廳',
    bg: 0x475569,
    fog: 0x475569,
    floor: 0x3b4758,
    gridMain: 0x64748b,
    gridSub: 0x475569,
    hemi: 1.15,
    key: 2.55,
    rim: 1.25,
    fill: 0.85,
    env: 1.05,
    exposure: 1.25,
  },
  {
    id: 'soft',
    label: '柔和棚光',
    bg: 0x263244,
    fog: 0x263244,
    floor: 0x1f2937,
    gridMain: 0x475569,
    gridSub: 0x293548,
    hemi: 1.05,
    key: 2.3,
    rim: 1.1,
    fill: 0.7,
    env: 0.9,
    exposure: 1.22,
  },
  {
    id: 'night',
    label: '暗室氛圍',
    bg: 0x0b1018,
    fog: 0x0b1018,
    floor: 0x111a2b,
    gridMain: 0x334155,
    gridSub: 0x1e293b,
    hemi: 0.8,
    key: 1.85,
    rim: 1.05,
    fill: 0.45,
    env: 0.55,
    exposure: 1.15,
  },
];

const $ = (id) => document.getElementById(id);

const canvas = $('scene');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xcbd5e1);
scene.fog = new THREE.Fog(0xcbd5e1, 14, 36);

// Procedural studio IBL environment so stainless steel, metallic paint & rims shine
const pmremGenerator = new THREE.PMREMGenerator(renderer);
const roomEnvTex = pmremGenerator.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environment = roomEnvTex;
scene.environmentIntensity = 0.95;

const camera = new THREE.PerspectiveCamera(38, window.innerWidth / window.innerHeight, 0.05, 80);
camera.position.set(5.2, 2.35, 5.1);

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.07;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 1.1;
controls.maxDistance = 18;
controls.target.set(0, 0.78, 0);

// Studio lighting
const hemi = new THREE.HemisphereLight(0xf8fbff, 0x64748b, 1.15);
scene.add(hemi);

const keyLight = new THREE.DirectionalLight(0xffffff, 2.35);
keyLight.position.set(6, 9, 5);
keyLight.castShadow = true;
keyLight.shadow.mapSize.set(1024, 1024);
keyLight.shadow.camera.near = 1;
keyLight.shadow.camera.far = 25;
const sc = 4.5;
keyLight.shadow.camera.left = -sc;
keyLight.shadow.camera.right = sc;
keyLight.shadow.camera.top = sc;
keyLight.shadow.camera.bottom = -sc;
keyLight.shadow.bias = -0.0005;
scene.add(keyLight);

const rimLight = new THREE.DirectionalLight(0xe0f2fe, 0.95);
rimLight.position.set(-7, 4, -5);
scene.add(rimLight);

const fillLight = new THREE.DirectionalLight(0xfff3c4, 0.75);
fillLight.position.set(0, 2.5, -6);
scene.add(fillLight);

// Ground + subtle grid
const floorGeo = new THREE.CircleGeometry(18, 64);
const floorMat = new THREE.MeshStandardMaterial({ color: 0xd8e0ea, roughness: 0.78, metalness: 0.08 });
const floor = new THREE.Mesh(floorGeo, floorMat);
floor.rotation.x = -Math.PI / 2;
floor.receiveShadow = true;
scene.add(floor);

let grid = new THREE.GridHelper(16, 32, 0x94a3b8, 0xbfc9d6);
grid.position.y = 0.002;
scene.add(grid);

const loader = new GLTFLoader();
const vehicleCache = new Map(); // id -> rig

let activeMeta = null;
let activeRig = null;
let selectedPartId = null;
let isolateMode = false;
let filterCat = 'all';
let filterSrc = 'all';
let searchQuery = '';

const state = {
  doorsOpen: false,
  frunkOpen: false,
  rearOpen: false,
  mirrorsFolded: false,
  aeroRemoved: false,
  steerDemo: false,
  xray: false,
  explode: 0,
  suspIdx: 2, // Medium
  ambientOn: true,
  ambientIdx: 0,
  ambientCustomHex: null,
  ambientMode: 'static', // 'static' | 'breathe' | 'rainbow'
  ambientIntensity: 1.6, // 0.2 ~ 3.0
  paintId: 'stock',
  paintFinish: 'auto',
  customPaintHex: '#1e40af',
  lightPresetId: 'soft',
  lightLevel: 1.15,
  drawerOpen: false,
  explodeOpen: false,
  ambientOpen: false,
  paintOpen: false,
  lightOpen: false,
  fullscreen: false,
};

// Auto Showcase state
const showcase = {
  active: false,
  paused: false,
  stepIdx: 0,
  stepElapsed: 0,
  steps: [],
  camGoalPos: new THREE.Vector3(),
  camGoalTarget: new THREE.Vector3(),
  hasGoal: false,
  totalElapsed: 0,
  totalDuration: 1,
  lastSuspStep: -1,
};

// Procedural brushed stainless texture for Cybertruck
function makeBrushedTexture() {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#aeb6bf';
  ctx.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y++) {
    const v = 165 + Math.floor(Math.random() * 28);
    ctx.fillStyle = `rgb(${v},${v + 2},${v + 5})`;
    ctx.fillRect(0, y, 256, 1);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(3, 3);
  return tex;
}
const brushedTex = makeBrushedTexture();

function b64ToArrayBuffer(b64) {
  const bin = atob(b64);
  const len = bin.length;
  const bytes = new Uint8Array(len);
  for (let i = 0; i < len; i++) bytes[i] = bin.charCodeAt(i);
  return bytes.buffer;
}

function getBox(meta, name) {
  return meta.boxes[name] || null;
}

function makePivot(parent, px, py, pz) {
  const p = new THREE.Group();
  p.position.set(px, py, pz);
  parent.add(p);
  return p;
}

function reparentToPivot(obj, pivot) {
  if (!obj || !pivot) return;
  pivot.add(obj);
  obj.position.sub(pivot.position);
}

function buildVehicleRig(meta, gltf) {
  const root = new THREE.Group();
  root.name = `vehicle_${meta.id}`;
  const modelRoot = gltf.scene;
  root.add(modelRoot);

  const partObjs = new Map(); // partId -> Object3D[]
  const meshOrigMat = new Map(); // mesh -> original material(s)
  const ambientMeshes = [];
  const allMeshes = [];

  // Map nodes
  const namedNodes = new Map();
  modelRoot.traverse((obj) => {
    if (obj.name) namedNodes.set(obj.name, obj);
    if (obj.isMesh) {
      obj.castShadow = true;
      obj.receiveShadow = true;
      allMeshes.push(obj);
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      meshOrigMat.set(
        obj,
        mats.map((m) => {
          const cloned = m.clone();
          if (meta.brushed_stainless && m.name && /steel|stainless|body/i.test(m.name)) {
            cloned.map = brushedTex;
            cloned.needsUpdate = true;
          }
          return cloned;
        })
      );
      obj.material = Array.isArray(obj.material) ? meshOrigMat.get(obj) : meshOrigMat.get(obj)[0];
      if (mats.some((m) => m.name === 'ambient')) {
        ambientMeshes.push(obj);
      }
    }
  });

  // Resolve partId for each mesh (handle cell_* grouped under cell_node)
  for (const obj of allMeshes) {
    let cur = obj;
    let found = null;
    while (cur && cur !== modelRoot) {
      if (cur.name && cur.name.startsWith(meta.cell_prefix || 'cell_')) {
        found = meta.cell_node;
        break;
      }
      if (cur.name && meta.parts[cur.name]) {
        found = cur.name;
        break;
      }
      cur = cur.parent;
    }
    if (found) {
      if (!partObjs.has(found)) partObjs.set(found, []);
      partObjs.get(found).push(obj);
      obj.userData.partId = found;
    }
  }

  // Group sprung body vs unsprung wheels/brakes for air suspension
  const unsprungNames = new Set([
    'wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr',
    'aero_cover_fl', 'aero_cover_fr', 'aero_cover_rl', 'aero_cover_rr',
    'brake_fl', 'brake_fr', 'brake_rl', 'brake_rr',
  ]);
  const sprungGroup = new THREE.Group();
  root.add(sprungGroup);
  const topChildren = [...modelRoot.children];
  for (const ch of topChildren) {
    if (!unsprungNames.has(ch.name)) {
      sprungGroup.add(ch);
    }
  }

  // Articulated pivots
  const pivots = {
    doors: [],
    falcon: [],
    frunk: null,
    rear: null,
    tonneau: null,
    mirrors: [],
    steerFront: [],
    steerRear: [],
    aeroCovers: [],
    struts: [],
  };

  // Standard doors
  const doorSpecs = [
    ['door_fl', -1],
    ['door_fr', 1],
  ];
  if (meta.rear_door_type === 'standard') {
    doorSpecs.push(['door_rl', -1], ['door_rr', 1]);
  }
  for (const [nm, side] of doorSpecs) {
    const bb = getBox(meta, nm);
    const obj = namedNodes.get(nm);
    if (bb && obj) {
      const hz = side < 0 ? bb.min[2] : bb.max[2];
      const pv = makePivot(sprungGroup, bb.max[0], (bb.min[1] + bb.max[1]) * 0.5, hz);
      reparentToPivot(obj, pv);
      pivots.doors.push({ pivot: pv, dir: side, maxRad: THREE.MathUtils.degToRad(meta.doors_angle_deg || 60) });
    }
  }

  // Falcon Wing Doors (Model X)
  if (meta.rear_door_type === 'falcon') {
    for (const [suf, side] of [['l', -1], ['r', 1]]) {
      const ub = getBox(meta, `falcon_upper_${suf}`);
      const lb = getBox(meta, `falcon_lower_${suf}`);
      const uo = namedNodes.get(`falcon_upper_${suf}`);
      const lo = namedNodes.get(`falcon_lower_${suf}`);
      if (ub && lb && uo && lo) {
        const innerZ = side < 0 ? ub.max[2] : ub.min[2];
        const outerZ = side < 0 ? ub.min[2] : ub.max[2];
        const hingeY = (ub.min[1] + ub.max[1]) * 0.5;
        const pvUpper = makePivot(sprungGroup, (ub.min[0] + ub.max[0]) * 0.5, hingeY, innerZ);
        reparentToPivot(uo, pvUpper);
        const pvLower = makePivot(pvUpper, 0, ub.min[1] - hingeY, outerZ - innerZ);
        lo.position.sub(new THREE.Vector3(pvUpper.position.x + pvLower.position.x, pvUpper.position.y + pvLower.position.y, pvUpper.position.z + pvLower.position.z));
        pvLower.add(lo);
        pivots.falcon.push({ pvUpper, pvLower, side });
      }
    }
  }

  // Frunk hood
  {
    const bb = getBox(meta, 'frunk_hood');
    const obj = namedNodes.get('frunk_hood');
    if (bb && obj) {
      const pv = makePivot(sprungGroup, bb.min[0], bb.max[1], 0);
      reparentToPivot(obj, pv);
      pivots.frunk = { pivot: pv, maxRad: THREE.MathUtils.degToRad(meta.frunk_angle_deg || 52) };
    }
  }

  // Rear opening (liftgate / trunk / tailgate + tonneau)
  if (meta.rear_open) {
    const nm = meta.rear_open.part;
    const bb = getBox(meta, nm);
    const obj = namedNodes.get(nm);
    if (bb && obj) {
      if (meta.rear_open.type === 'tailgate') {
        const pv = makePivot(sprungGroup, bb.min[0] + 0.04, bb.min[1], 0);
        reparentToPivot(obj, pv);
        pivots.rear = { pivot: pv, type: 'tailgate', maxRad: THREE.MathUtils.degToRad(meta.rear_open.angle_deg || 90) };
      } else {
        const pv = makePivot(sprungGroup, bb.max[0], bb.max[1], 0);
        reparentToPivot(obj, pv);
        pivots.rear = { pivot: pv, type: meta.rear_open.type, maxRad: -THREE.MathUtils.degToRad(meta.rear_open.angle_deg || 65) };
      }
    }
    if (meta.rear_open.tonneau) {
      const tn = namedNodes.get(meta.rear_open.tonneau);
      if (tn) {
        pivots.tonneau = { obj: tn, basePos: tn.position.clone() };
      }
    }
  }

  // Mirrors
  for (const [nm, side] of [['mirror_l', -1], ['mirror_r', 1]]) {
    const bb = getBox(meta, nm);
    const obj = namedNodes.get(nm);
    if (bb && obj) {
      const innerZ = side < 0 ? bb.max[2] : bb.min[2];
      const pv = makePivot(sprungGroup, bb.max[0], (bb.min[1] + bb.max[1]) * 0.5, innerZ);
      reparentToPivot(obj, pv);
      pivots.mirrors.push({ pivot: pv, dir: -side });
    }
  }

  // Steering wheels (front & optional rear for Cybertruck)
  for (const [suf, isFront] of [['fl', true], ['fr', true], ['rl', false], ['rr', false]]) {
    const wObj = namedNodes.get(`wheel_${suf}`);
    const aObj = namedNodes.get(`aero_cover_${suf}`);
    const bObj = namedNodes.get(`brake_${suf}`);
    const wb = getBox(meta, `wheel_${suf}`);
    if (wb && wObj) {
      const cx = (wb.min[0] + wb.max[0]) * 0.5;
      const cy = (wb.min[1] + wb.max[1]) * 0.5;
      const cz = (wb.min[2] + wb.max[2]) * 0.5;
      const pv = makePivot(root, cx, cy, cz);
      reparentToPivot(wObj, pv);
      if (aObj) reparentToPivot(aObj, pv);
      if (bObj) reparentToPivot(bObj, pv);
      if (isFront) pivots.steerFront.push(pv);
      else pivots.steerRear.push(pv);
    }
    if (aObj) {
      pivots.aeroCovers.push({ obj: aObj, baseZ: aObj.position.z, side: suf.endsWith('l') ? -1 : 1 });
    }
  }

  // Struts (for Cybertruck air suspension stretching)
  for (const suf of ['fl', 'fr', 'rl', 'rr']) {
    const nm = namedNodes.get(`air_strut_${suf}`);
    if (nm) pivots.struts.push({ obj: nm, baseY: nm.position.y });
  }

  // Interior Ambient PointLights (attached to sprungGroup so they move with suspension)
  const ambBox = getBox(meta, 'cabin_ambient');
  const cx = ambBox ? (ambBox.min[0] + ambBox.max[0]) * 0.5 : 0.1;
  const cy = ambBox ? (ambBox.min[1] + ambBox.max[1]) * 0.5 : 0.95;
  const halfZ = ambBox ? Math.max(0.45, (ambBox.max[2] - ambBox.min[2]) * 0.36) : 0.58;
  const frontX = ambBox ? ambBox.max[0] - 0.12 : 0.72;
  const ambLightDash = new THREE.PointLight(0x38bdf8, 0, 2.8, 1.5);
  ambLightDash.position.set(frontX, cy + 0.05, 0);
  const ambLightL = new THREE.PointLight(0x38bdf8, 0, 2.4, 1.5);
  ambLightL.position.set(cx, cy + 0.02, -halfZ);
  const ambLightR = new THREE.PointLight(0x38bdf8, 0, 2.4, 1.5);
  ambLightR.position.set(cx, cy + 0.02, halfZ);
  sprungGroup.add(ambLightDash, ambLightL, ambLightR);
  const ambientLights = [ambLightDash, ambLightL, ambLightR];

  // Explode vectors per top-level part node
  const explodeItems = [];
  for (const [pid, objs] of partObjs.entries()) {
    const bb = getBox(meta, pid);
    let dir = new THREE.Vector3(0, 0.3, 0);
    if (bb) {
      const cx = (bb.min[0] + bb.max[0]) * 0.5;
      const cy = (bb.min[1] + bb.max[1]) * 0.5;
      const cz = (bb.min[2] + bb.max[2]) * 0.5;
      dir.set(cx * 0.25, Math.max(0.05, (cy - 0.55) * 0.85), cz * 0.55);
    }
    if (pid.includes('aero_cover')) dir.z *= 1.8;
    if (pid.includes('roof') || pid.includes('glass_roof') || pid.includes('tonneau')) dir.y += 0.9;
    if (pid.includes('battery') || pid.includes('cells') || pid.includes('underbody')) dir.y -= 0.7;
    const uniqueParents = new Set();
    for (const o of objs) {
      let top = o;
      while (top.parent && top.parent !== sprungGroup && top.parent !== root && !top.parent.isGroup) top = top.parent;
      if (meta.parts[o.userData.partId]) uniqueParents.add(o);
    }
    for (const o of uniqueParents) {
      explodeItems.push({ obj: o, basePos: o.position.clone(), dir });
    }
  }

  return {
    meta,
    root,
    sprungGroup,
    partObjs,
    meshOrigMat,
    ambientMeshes,
    ambientMaterials: [],
    ambientLights,
    allMeshes,
    pivots,
    explodeItems,
    anim: {
      doors: 0,
      frunk: 0,
      rear: 0,
      mirrors: 0,
      aero: 0,
      steer: 0,
      suspY: 0,
      explode: 0,
    },
  };
}

function getVehicleRig(meta) {
  return new Promise((resolve, reject) => {
    if (vehicleCache.has(meta.id)) {
      resolve(vehicleCache.get(meta.id));
      return;
    }
    const buf = b64ToArrayBuffer(VEHICLES_B64[meta.id]);
    loader.parse(
      buf,
      '',
      (gltf) => {
        const rig = buildVehicleRig(meta, gltf);
        vehicleCache.set(meta.id, rig);
        resolve(rig);
      },
      (err) => reject(err)
    );
  });
}

function getActivePaintSpec() {
  let base;
  if (state.paintId === 'custom') {
    base = {
      name: `自訂 ${state.customPaintHex.toUpperCase()}`,
      hex: parseInt(state.customPaintHex.slice(1), 16),
      metalness: 0.62,
      roughness: 0.26,
      clearcoat: 1.0,
      clearcoatRoughness: 0.055,
      envMapIntensity: 1.48,
      iridescence: 0.08,
    };
  } else {
    base = PAINT_COLORS.find((c) => c.id === state.paintId) || PAINT_COLORS[0];
  }
  const f = state.paintFinish || 'auto';
  if (f === 'auto') return base;
  if (f === 'metallic') {
    return {
      ...base,
      metalness: base.hex !== null ? Math.max(base.metalness ?? 0.5, 0.78) : 0.78,
      roughness: 0.21,
      clearcoat: 1.0,
      clearcoatRoughness: 0.045,
      envMapIntensity: 1.62,
      iridescence: Math.max(base.iridescence ?? 0, 0.12),
    };
  }
  if (f === 'satin') {
    return {
      ...base,
      metalness: base.hex !== null ? Math.max(base.metalness ?? 0.4, 0.55) : 0.55,
      roughness: 0.36,
      clearcoat: 0.38,
      clearcoatRoughness: 0.28,
      envMapIntensity: 1.25,
      iridescence: 0.0,
    };
  }
  return {
    ...base,
    metalness: 0.22,
    roughness: 0.56,
    clearcoat: 0.08,
    clearcoatRoughness: 0.55,
    envMapIntensity: 0.92,
    iridescence: 0.0,
  };
}

function toPhysicalPaintMaterial(srcMat) {
  const pm = new THREE.MeshPhysicalMaterial({
    name: srcMat.name,
    color: srcMat.color ? srcMat.color.clone() : new THREE.Color(0xffffff),
    metalness: srcMat.metalness ?? 0.5,
    roughness: srcMat.roughness ?? 0.3,
    map: srcMat.map || null,
    transparent: srcMat.transparent,
    opacity: srcMat.opacity,
    depthWrite: srcMat.depthWrite,
    side: srcMat.side,
    emissive: srcMat.emissive ? srcMat.emissive.clone() : new THREE.Color(0x000000),
    emissiveIntensity: srcMat.emissiveIntensity ?? 0,
    reflectivity: 0.9,
  });
  return pm;
}

function isExteriorPaintMaterial(name) {
  if (!name) return false;
  return name === 'paint' || name === 'ss_main' || name === 'ss_door' || name === 'ss_dark';
}

function applyLighting() {
  const preset = LIGHT_PRESETS.find((p) => p.id === state.lightPresetId) || LIGHT_PRESETS[0];
  const scale = state.lightLevel;
  scene.background.setHex(preset.bg);
  scene.fog.color.setHex(preset.fog);
  floorMat.color.setHex(preset.floor);

  if (grid.userData.presetId !== preset.id) {
    scene.remove(grid);
    grid.geometry.dispose();
    grid = new THREE.GridHelper(16, 32, preset.gridMain, preset.gridSub);
    grid.position.y = 0.002;
    grid.userData.presetId = preset.id;
    scene.add(grid);
  }

  hemi.intensity = preset.hemi * scale;
  keyLight.intensity = preset.key * scale;
  rimLight.intensity = preset.rim * scale;
  fillLight.intensity = preset.fill * scale;
  scene.environmentIntensity = preset.env * scale;
  renderer.toneMappingExposure = preset.exposure * (0.72 + scale * 0.28);
}

function getAmbientColorHex() {
  if (state.ambientCustomHex) {
    return parseInt(state.ambientCustomHex.slice(1), 16);
  }
  return AMBIENT_COLORS[state.ambientIdx]?.hex ?? AMBIENT_COLORS[0].hex;
}

function getAmbientColorName() {
  if (state.ambientCustomHex) return `自訂 ${state.ambientCustomHex.toUpperCase()}`;
  return AMBIENT_COLORS[state.ambientIdx]?.name ?? '冰藍';
}

const _ambColorScratch = new THREE.Color();

function updateAmbientVisuals(timeSec = 0) {
  if (!activeRig) return;
  const lights = activeRig.ambientLights || [];
  const mats = activeRig.ambientMaterials || [];

  if (!state.ambientOn) {
    for (const m of mats) {
      m.color.setHex(0x1e293b);
      m.emissive.setHex(0x000000);
      m.emissiveIntensity = 0;
    }
    for (const l of lights) l.intensity = 0;
    return;
  }

  let pulse = 1.0;
  if (state.ambientMode === 'rainbow') {
    const hue = (timeSec * 0.14) % 1;
    _ambColorScratch.setHSL(hue, 0.92, 0.58);
  } else {
    _ambColorScratch.setHex(getAmbientColorHex());
    if (state.ambientMode === 'breathe') {
      pulse = 0.25 + 0.75 * (0.5 + 0.5 * Math.sin(timeSec * 2.1));
    }
  }

  const baseStrength = state.ambientIntensity;
  const emissiveVal = 2.6 * baseStrength * pulse;
  const lightVal = (2.8 * baseStrength * pulse);

  for (const m of mats) {
    m.color.copy(_ambColorScratch);
    m.emissive.copy(_ambColorScratch);
    m.emissiveIntensity = emissiveVal;
  }
  for (let i = 0; i < lights.length; i++) {
    lights[i].color.copy(_ambColorScratch);
    lights[i].intensity = i === 0 ? lightVal * 1.15 : lightVal * 0.9;
  }
}

function applyMaterials() {
  if (!activeRig) return;
  const paintSpec = getActivePaintSpec();
  const nextAmbientMats = [];
  for (const mesh of activeRig.allMeshes) {
    const pid = mesh.userData.partId;
    const origs = activeRig.meshOrigMat.get(mesh);
    const isSel = selectedPartId && pid === selectedPartId;
    const isHiddenByIso = isolateMode && selectedPartId && pid !== selectedPartId;

    mesh.visible = !isHiddenByIso;
    if (!mesh.visible) continue;

    const updated = origs.map((m) => {
      const isPaint = isExteriorPaintMaterial(m.name);
      const c = isPaint ? toPhysicalPaintMaterial(m) : m.clone();
      if (isPaint) {
        if (paintSpec.hex !== null) {
          c.map = null;
          c.color.setHex(paintSpec.hex);
          if (c.name === 'ss_dark') c.color.multiplyScalar(0.82);
          else if (c.name === 'ss_door') c.color.multiplyScalar(1.03);
          c.metalness = paintSpec.metalness;
          c.roughness = paintSpec.roughness;
          c.clearcoat = paintSpec.clearcoat;
          c.clearcoatRoughness = paintSpec.clearcoatRoughness;
          c.envMapIntensity = paintSpec.envMapIntensity;
          c.iridescence = paintSpec.iridescence || 0;
          c.iridescenceIOR = 1.32;
        } else {
          // Upgrade stock paint / stainless steel with subtle realistic clearcoat & env reflection
          if (c.name === 'paint') {
            c.clearcoat = state.paintFinish === 'matte' ? 0.08 : state.paintFinish === 'satin' ? 0.35 : 0.95;
            c.clearcoatRoughness = state.paintFinish === 'matte' ? 0.55 : state.paintFinish === 'satin' ? 0.28 : 0.06;
            c.envMapIntensity = state.paintFinish === 'matte' ? 0.95 : 1.42;
            if (state.paintFinish !== 'auto') {
              c.metalness = paintSpec.metalness;
              c.roughness = paintSpec.roughness;
            }
          } else {
            // Cybertruck stainless steel
            if (state.paintFinish === 'auto') {
              c.metalness = 0.88;
              c.roughness = 0.24;
              c.clearcoat = 0.25;
              c.clearcoatRoughness = 0.28;
              c.envMapIntensity = 1.42;
            } else {
              c.metalness = paintSpec.metalness;
              c.roughness = paintSpec.roughness;
              c.clearcoat = paintSpec.clearcoat;
              c.clearcoatRoughness = paintSpec.clearcoatRoughness;
              c.envMapIntensity = paintSpec.envMapIntensity;
            }
          }
        }
        c.needsUpdate = true;
      }
      if (c.name === 'ambient') {
        nextAmbientMats.push(c);
      }
      if (isSel) {
        c.emissive.setHex(0x38bdf8);
        c.emissiveIntensity = Math.max(c.emissiveIntensity || 0, 0.45);
      } else if (state.xray) {
        const isInternal = pid && /battery|cells|motor|drive|gigacasting|steering|control|brake|strut|wiring|heat_pump|cooling|inverter|seat|dash|console|yoke/.test(pid);
        if (!isInternal) {
          c.transparent = true;
          c.opacity = 0.16;
          c.depthWrite = false;
        }
      }
      return c;
    });
    const oldMat = mesh.material;
    const oldMats = Array.isArray(oldMat) ? oldMat : [oldMat];
    for (const om of oldMats) {
      if (om && !origs.includes(om) && typeof om.dispose === 'function') om.dispose();
    }
    mesh.material = Array.isArray(mesh.material) ? updated : updated[0];
  }
  activeRig.ambientMaterials = nextAmbientMats;
  updateAmbientVisuals(ambientTime);
}

function resetCameraForMeta(meta) {
  const L = (meta.overall_size_mm?.[0] || 4800) / 1000;
  const dist = Math.max(4.6, L * 1.15);
  camera.position.set(dist * 0.78, dist * 0.36, dist * 0.76);
  controls.target.set(0, meta.id === 'model3' ? 0.68 : 0.78, 0);
  controls.update();
}

function renderVehicleTabs() {
  const wrap = $('vehicleTabs');
  wrap.innerHTML = '';
  for (const m of VEHICLES_META) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = `v-tab${activeMeta?.id === m.id ? ' active' : ''}`;
    btn.dataset.vehicle = m.id;
    btn.innerHTML = `<span>${m.short}</span><span class="v-tag">${m.tag}</span>`;
    btn.addEventListener('click', () => selectVehicle(m.id));
    wrap.appendChild(btn);
  }
}

function syncTopRightTools() {
  $('btnXrayTop').classList.toggle('active', state.xray);
  $('btnExplodeTop').classList.toggle('active', state.explodeOpen || state.explode > 0);
  $('btnLightTop').classList.toggle('active', state.lightOpen);
  const shBtn = $('btnShowcaseTop');
  shBtn.classList.toggle('active', showcase.active);
  shBtn.textContent = showcase.active ? '停止展示' : '一鍵展示';
}

function renderActionBar() {
  const bar = $('actionBar');
  const isFalcon = activeMeta?.rear_door_type === 'falcon';
  const rearLabel = activeMeta?.id === 'cybertruck' ? '尾門捲簾' : activeMeta?.id === 'model3' ? '行李廂' : '掀背尾門';
  const items = [
    { id: 'doors', label: isFalcon ? '鷹翼門/前門' : '四門開關', active: state.doorsOpen },
    { id: 'frunk', label: '前備箱', active: state.frunkOpen },
    { id: 'rear', label: rearLabel, active: state.rearOpen },
    { id: 'paint', label: '車身顏色', active: state.paintOpen },
    { id: 'mirrors', label: '收折鏡', active: state.mirrorsFolded },
    { id: 'aero', label: '拆輪蓋', active: state.aeroRemoved },
    { id: 'steer', label: activeMeta?.rear_steer_ratio ? '前後轉向' : '前輪轉向', active: state.steerDemo },
    { id: 'ambient', label: '氛圍燈', active: state.ambientOpen },
    { id: 'drawer', label: `零件(${activeMeta?.part_count || 0})`, active: state.drawerOpen },
  ];
  bar.innerHTML = '';
  for (const it of items) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.id = `act_${it.id}`;
    btn.className = `act-btn${it.active ? ' active' : ''}`;
    btn.textContent = it.label;
    btn.addEventListener('click', () => onAction(it.id));
    bar.appendChild(btn);
  }
  syncTopRightTools();
}

function renderSuspBar() {
  const bar = $('suspBar');
  if (!activeMeta?.air_suspension) {
    bar.classList.add('hidden');
    return;
  }
  const show = !state.drawerOpen && !selectedPartId && !state.explodeOpen && !state.ambientOpen && !state.paintOpen && !state.lightOpen && !showcase.active;
  bar.classList.toggle('hidden', !show);
  const mode = activeMeta.susp_modes[state.suspIdx];
  $('suspAngles').textContent = mode.angles;
  const wrap = $('suspBtns');
  wrap.innerHTML = '';
  activeMeta.susp_modes.forEach((m, i) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = `susp-btn${i === state.suspIdx ? ' active' : ''}`;
    b.textContent = m.label;
    b.addEventListener('click', () => {
      state.suspIdx = i;
      renderSuspBar();
    });
    wrap.appendChild(b);
  });
}

function renderAmbientBar() {
  $('ambientBar').classList.toggle('hidden', !state.ambientOpen);
  const modeLabel = AMBIENT_MODES.find((m) => m.id === state.ambientMode)?.label || '恆亮';
  $('ambientName').textContent = state.ambientOn ? `${getAmbientColorName()} · ${modeLabel}` : '已關閉';

  const toggleBtn = $('btnAmbientToggle');
  toggleBtn.classList.toggle('active', state.ambientOn);
  toggleBtn.textContent = state.ambientOn ? '開' : '關';

  const wrap = $('ambientSwatches');
  wrap.innerHTML = '';
  AMBIENT_COLORS.forEach((c, i) => {
    const sw = document.createElement('button');
    sw.type = 'button';
    const isActive = !state.ambientCustomHex && i === state.ambientIdx;
    sw.className = `swatch${isActive ? ' active' : ''}`;
    sw.style.background = '#' + c.hex.toString(16).padStart(6, '0');
    sw.title = c.name;
    sw.addEventListener('click', () => {
      state.ambientCustomHex = null;
      state.ambientIdx = i;
      state.ambientOn = true;
      renderAmbientBar();
      updateAmbientVisuals(ambientTime);
    });
    wrap.appendChild(sw);
  });

  const curHex = state.ambientCustomHex || '#' + (AMBIENT_COLORS[state.ambientIdx]?.hex ?? 0x38bdf8).toString(16).padStart(6, '0');
  $('ambientCustom').value = curHex;

  const modesWrap = $('ambientModes');
  modesWrap.innerHTML = '';
  AMBIENT_MODES.forEach((m) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = `ambient-mode-btn${state.ambientMode === m.id ? ' active' : ''}`;
    b.textContent = m.label;
    b.addEventListener('click', () => {
      state.ambientMode = m.id;
      state.ambientOn = true;
      renderAmbientBar();
      updateAmbientVisuals(ambientTime);
    });
    modesWrap.appendChild(b);
  });

  const pct = Math.round(state.ambientIntensity * 100);
  $('ambientRange').value = String(pct);
  $('ambientVal').textContent = `${pct}%`;
}

function renderPaintBar() {
  $('paintBar').classList.toggle('hidden', !state.paintOpen);
  const finishObj = PAINT_FINISHES.find((f) => f.id === state.paintFinish);
  const suffix = state.paintFinish !== 'auto' && finishObj ? ` · ${finishObj.label}` : '';
  $('paintName').textContent = `${getActivePaintSpec().name}${suffix}`;
  const wrap = $('paintSwatches');
  wrap.innerHTML = '';
  PAINT_COLORS.forEach((c) => {
    const sw = document.createElement('button');
    sw.type = 'button';
    sw.className = `swatch${state.paintId === c.id ? ' active' : ''}`;
    sw.style.background = c.swatch || '#' + c.hex.toString(16).padStart(6, '0');
    sw.title = c.name;
    sw.setAttribute('aria-label', c.name);
    sw.addEventListener('click', () => {
      state.paintId = c.id;
      renderPaintBar();
      applyMaterials();
    });
    wrap.appendChild(sw);
  });
  const finWrap = $('paintFinishes');
  finWrap.innerHTML = '';
  PAINT_FINISHES.forEach((f) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = `paint-finish-btn${state.paintFinish === f.id ? ' active' : ''}`;
    b.textContent = f.label;
    b.addEventListener('click', () => {
      state.paintFinish = f.id;
      renderPaintBar();
      applyMaterials();
    });
    finWrap.appendChild(b);
  });
  $('paintCustom').value = state.customPaintHex;
}

function renderLightBar() {
  $('lightBar').classList.toggle('hidden', !state.lightOpen);
  const pct = Math.round(state.lightLevel * 100);
  $('lightRange').value = String(pct);
  $('lightVal').textContent = `${pct}%`;
  const wrap = $('lightPresets');
  wrap.innerHTML = '';
  LIGHT_PRESETS.forEach((p) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = `light-btn${state.lightPresetId === p.id ? ' active' : ''}`;
    b.textContent = p.label;
    b.addEventListener('click', () => {
      state.lightPresetId = p.id;
      applyLighting();
      renderLightBar();
    });
    wrap.appendChild(b);
  });
}

function closeOverlays(except) {
  if (except !== 'explode') {
    state.explodeOpen = false;
    $('explodeBar').classList.add('hidden');
  }
  if (except !== 'ambient') {
    state.ambientOpen = false;
    $('ambientBar').classList.add('hidden');
  }
  if (except !== 'paint') {
    state.paintOpen = false;
    $('paintBar').classList.add('hidden');
  }
  if (except !== 'light') {
    state.lightOpen = false;
    $('lightBar').classList.add('hidden');
  }
  if (except !== 'drawer') {
    state.drawerOpen = false;
    $('drawer').classList.add('hidden');
  }
}

function onAction(id) {
  if (id === 'doors') state.doorsOpen = !state.doorsOpen;
  else if (id === 'frunk') state.frunkOpen = !state.frunkOpen;
  else if (id === 'rear') state.rearOpen = !state.rearOpen;
  else if (id === 'mirrors') state.mirrorsFolded = !state.mirrorsFolded;
  else if (id === 'aero') state.aeroRemoved = !state.aeroRemoved;
  else if (id === 'steer') state.steerDemo = !state.steerDemo;
  else if (id === 'xray') {
    state.xray = !state.xray;
    applyMaterials();
  } else if (id === 'explode') {
    state.explodeOpen = !state.explodeOpen;
    if (state.explodeOpen) {
      closeOverlays('explode');
      selectedPartId = null;
      $('partCard').classList.add('hidden');
    }
    $('explodeBar').classList.toggle('hidden', !state.explodeOpen);
  } else if (id === 'ambient') {
    state.ambientOpen = !state.ambientOpen;
    if (state.ambientOpen) closeOverlays('ambient');
    renderAmbientBar();
  } else if (id === 'paint') {
    state.paintOpen = !state.paintOpen;
    if (state.paintOpen) closeOverlays('paint');
    renderPaintBar();
  } else if (id === 'light') {
    state.lightOpen = !state.lightOpen;
    if (state.lightOpen) closeOverlays('light');
    renderLightBar();
  } else if (id === 'drawer') {
    state.drawerOpen = !state.drawerOpen;
    if (state.drawerOpen) {
      closeOverlays('drawer');
      renderDrawer();
    }
    $('drawer').classList.toggle('hidden', !state.drawerOpen);
  }
  renderActionBar();
  renderSuspBar();
}

function selectPart(pid, focus = false) {
  selectedPartId = pid;
  if (!pid || !activeMeta.parts[pid]) {
    isolateMode = false;
    $('partCard').classList.add('hidden');
    applyMaterials();
    renderSuspBar();
    return;
  }
  const info = activeMeta.parts[pid];
  $('partZh').textContent = info.zh;
  $('partEn').textContent = `${info.en} · ${pid}`;
  $('partCat').textContent = CAT_LABELS[info.cat] || info.cat;
  const srcEl = $('partSrc');
  srcEl.textContent = SRC_LABELS[info.src] || info.src;
  srcEl.className = `tag tag-${info.src}`;
  $('partMat').textContent = info.mat || '標準材質';
  $('partDesc').textContent = info.desc || '';
  $('btnIsolatePart').classList.toggle('active', isolateMode);
  $('partCard').classList.remove('hidden');
  state.explodeOpen = false;
  state.ambientOpen = false;
  state.paintOpen = false;
  state.lightOpen = false;
  $('explodeBar').classList.add('hidden');
  $('paintBar').classList.add('hidden');
  $('lightBar').classList.add('hidden');
  renderAmbientBar();
  renderSuspBar();
  applyMaterials();
  if (focus) focusOnPart(pid);
}

function focusOnPart(pid) {
  if (!activeMeta) return;
  const bb = getBox(activeMeta, pid);
  if (!bb) return;
  const center = new THREE.Vector3(
    (bb.min[0] + bb.max[0]) * 0.5,
    (bb.min[1] + bb.max[1]) * 0.5,
    (bb.min[2] + bb.max[2]) * 0.5
  );
  const size = Math.max(bb.max[0] - bb.min[0], bb.max[1] - bb.min[1], bb.max[2] - bb.min[2], 0.35);
  const dist = Math.max(1.4, size * 2.3);
  controls.target.copy(center);
  const dir = camera.position.clone().sub(center).normalize();
  if (dir.lengthSq() < 0.01) dir.set(1, 0.4, 1).normalize();
  camera.position.copy(center).addScaledVector(dir, dist);
  controls.update();
}

function renderDrawer() {
  if (!activeMeta) return;
  const sc = activeMeta.src_counts;
  $('drawerStats').textContent = `官方 ${sc.official} · 拆解 ${sc.teardown} · 推定 ${sc.est} · 電芯 ${activeMeta.cell_count} 實例`;

  // Category tabs
  const catsPresent = new Set(Object.values(activeMeta.parts).map((p) => p.cat));
  const catTabs = $('catTabs');
  catTabs.innerHTML = '';
  for (const [ck, label] of Object.entries(CAT_LABELS)) {
    if (ck !== 'all' && !catsPresent.has(ck)) continue;
    const b = document.createElement('button');
    b.type = 'button';
    b.className = `filter-tab${filterCat === ck ? ' active' : ''}`;
    b.textContent = label;
    b.addEventListener('click', () => {
      filterCat = ck;
      renderDrawer();
    });
    catTabs.appendChild(b);
  }

  // Source tabs
  const srcTabs = $('srcTabs');
  srcTabs.innerHTML = '';
  for (const [sk, label] of Object.entries(SRC_LABELS)) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = `filter-tab${filterSrc === sk ? ' active' : ''}`;
    b.textContent = label;
    b.addEventListener('click', () => {
      filterSrc = sk;
      renderDrawer();
    });
    srcTabs.appendChild(b);
  }

  // Filtered list
  const q = searchQuery.trim().toLowerCase();
  const entries = Object.entries(activeMeta.parts).filter(([pid, p]) => {
    if (filterCat !== 'all' && p.cat !== filterCat) return false;
    if (filterSrc !== 'all' && p.src !== filterSrc) return false;
    if (q) {
      const hay = `${pid} ${p.zh} ${p.en} ${p.desc} ${p.mat}`.toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
  $('drawerCount').textContent = `(${entries.length}/${activeMeta.part_count})`;

  const list = $('partsList');
  list.innerHTML = '';
  for (const [pid, p] of entries) {
    const row = document.createElement('button');
    row.type = 'button';
    row.className = `part-item${selectedPartId === pid ? ' active' : ''}`;
    row.innerHTML = `
      <div>
        <div class="pi-zh">${p.zh}</div>
        <div class="pi-en">${p.en}</div>
      </div>
      <span class="tag tag-${p.src}">${SRC_LABELS[p.src] || p.src}</span>
    `;
    row.addEventListener('click', () => {
      selectPart(pid, true);
      if (window.innerWidth < 900) {
        state.drawerOpen = false;
        $('drawer').classList.add('hidden');
        renderActionBar();
      }
      renderDrawer();
    });
    list.appendChild(row);
  }
}

function renderSpecsModal() {
  if (!activeMeta) return;
  $('specsTitle').textContent = `${activeMeta.name}`;
  const sc = activeMeta.src_counts;
  const rows = [
    ...Object.entries(activeMeta.dims),
    ['GLB 實測尺寸', `${activeMeta.overall_size_mm[0].toFixed(0)} × ${activeMeta.overall_size_mm[2].toFixed(0)} × ${activeMeta.overall_size_mm[1].toFixed(0)} mm`],
    ['可點選部件', `${activeMeta.part_count} 項（官方 ${sc.official} / 拆解 ${sc.teardown} / 推定 ${sc.est}）`],
    ['圓柱電芯實例', `${activeMeta.cell_count} 顆`],
    ['模型大小（GLB）', `${(activeMeta.raw_bytes / 1024).toFixed(0)} KB`],
  ];
  $('specsBody').innerHTML =
    rows.map(([k, v]) => `<div class="spec-row"><span class="spec-k">${k}</span><span class="spec-v">${v}</span></div>`).join('') +
    `<p class="spec-note">說明：Tesla 未公開原廠零件級 CAD 藍圖。本展示頁以 Sculta 參數化 CAD 建構，所有外形總尺寸對齊官方公開數據；底盤內件、電池包與機構細節則依拆解實測與比例推定標示於每一件零件卡片中。模型已內嵌於單一 HTML 檔，完全離線可看。</p>`;
}

async function selectVehicle(vehicleId) {
  const meta = VEHICLES_META.find((m) => m.id === vehicleId);
  if (!meta) return;

  if (showcase.active) stopShowcase(false);

  $('loadingText').textContent = `載入 ${meta.short} 3D 模型…`;
  $('loading').classList.remove('hidden');

  // Remove current
  if (activeRig) {
    scene.remove(activeRig.root);
  }

  activeMeta = meta;
  selectedPartId = null;
  isolateMode = false;
  filterCat = 'all';
  filterSrc = 'all';
  searchQuery = '';
  $('searchInput').value = '';
  $('partCard').classList.add('hidden');
  state.doorsOpen = false;
  state.frunkOpen = false;
  state.rearOpen = false;
  state.mirrorsFolded = false;
  state.aeroRemoved = false;
  state.steerDemo = false;
  state.xray = false;
  state.explode = 0;
  state.suspIdx = 2;
  $('explodeRange').value = '0';
  $('explodeVal').textContent = '0%';

  document.documentElement.style.setProperty('--accent', meta.accent);
  $('vehicleTitle').textContent = meta.name;
  $('vehicleSub').textContent = `${meta.subtitle} · ${meta.part_count} 部件 / ${meta.cell_count} 電芯`;
  renderVehicleTabs();

  const rig = await getVehicleRig(meta);
  activeRig = rig;
  scene.add(rig.root);
  applyMaterials();
  resetCameraForMeta(meta);
  renderActionBar();
  renderSuspBar();
  if (state.drawerOpen) renderDrawer();
  $('loading').classList.add('hidden');
}

// Raycast tap-to-select
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();
let downPos = { x: 0, y: 0 };

canvas.addEventListener('pointerdown', (e) => {
  downPos = { x: e.clientX, y: e.clientY };
});
canvas.addEventListener('pointerup', (e) => {
  const dx = e.clientX - downPos.x;
  const dy = e.clientY - downPos.y;
  if (dx * dx + dy * dy > 36 || !activeRig) return;
  const rect = canvas.getBoundingClientRect();
  pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
  pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
  raycaster.setFromCamera(pointer, camera);
  const hits = raycaster.intersectObjects(activeRig.allMeshes.filter((m) => m.visible), false);
  if (hits.length > 0) {
    const pid = hits[0].object.userData.partId;
    if (pid) selectPart(pid, false);
  }
});

// UI Wiring
$('btnReset').addEventListener('click', () => {
  isolateMode = false;
  selectedPartId = null;
  $('partCard').classList.add('hidden');
  applyMaterials();
  if (activeMeta) resetCameraForMeta(activeMeta);
});

function getFullscreenElement() {
  return document.fullscreenElement || document.webkitFullscreenElement || null;
}

function syncFullscreenBtn() {
  const isNative = Boolean(getFullscreenElement());
  const isPseudo = $('app').classList.contains('pseudo-fs');
  state.fullscreen = isNative || isPseudo;
  const btn = $('btnFullscreen');
  btn.classList.toggle('active', state.fullscreen);
  btn.textContent = state.fullscreen ? '退出' : '全螢幕';
}

async function toggleFullscreen() {
  const appEl = $('app');
  const nativeEl = getFullscreenElement();
  if (nativeEl) {
    try {
      if (document.exitFullscreen) await document.exitFullscreen();
      else if (document.webkitExitFullscreen) await document.webkitExitFullscreen();
    } catch (_) {
      appEl.classList.remove('pseudo-fs');
    }
    syncFullscreenBtn();
    return;
  }
  if (appEl.classList.contains('pseudo-fs')) {
    appEl.classList.remove('pseudo-fs');
    syncFullscreenBtn();
    return;
  }
  const req = document.documentElement.requestFullscreen || document.documentElement.webkitRequestFullscreen;
  if (req) {
    try {
      await req.call(document.documentElement);
    } catch (_) {
      appEl.classList.add('pseudo-fs');
    }
  } else {
    appEl.classList.add('pseudo-fs');
  }
  syncFullscreenBtn();
}

$('btnFullscreen').addEventListener('click', () => toggleFullscreen());
document.addEventListener('fullscreenchange', syncFullscreenBtn);
document.addEventListener('webkitfullscreenchange', syncFullscreenBtn);
$('btnSpecs').addEventListener('click', () => {
  renderSpecsModal();
  $('specsModal').classList.remove('hidden');
});
$('btnCloseSpecs').addEventListener('click', () => $('specsModal').classList.add('hidden'));
$('specsBackdrop').addEventListener('click', () => $('specsModal').classList.add('hidden'));
$('btnCloseCard').addEventListener('click', () => selectPart(null));
$('btnFocusPart').addEventListener('click', () => {
  if (selectedPartId) focusOnPart(selectedPartId);
});
$('btnIsolatePart').addEventListener('click', () => {
  if (!selectedPartId) return;
  isolateMode = !isolateMode;
  $('btnIsolatePart').classList.toggle('active', isolateMode);
  applyMaterials();
});
$('btnCloseDrawer').addEventListener('click', () => {
  state.drawerOpen = false;
  $('drawer').classList.add('hidden');
  renderActionBar();
  renderSuspBar();
});
$('searchInput').addEventListener('input', (e) => {
  searchQuery = e.target.value;
  renderDrawer();
});
$('explodeRange').addEventListener('input', (e) => {
  state.explode = Number(e.target.value) / 100;
  $('explodeVal').textContent = `${e.target.value}%`;
  syncTopRightTools();
});
$('btnXrayTop').addEventListener('click', () => onAction('xray'));
$('btnExplodeTop').addEventListener('click', () => onAction('explode'));
$('btnLightTop').addEventListener('click', () => onAction('light'));
$('btnShowcaseTop').addEventListener('click', () => {
  if (showcase.active) stopShowcase(true);
  else startShowcase();
});
$('shPrev').addEventListener('click', () => jumpShowcaseStep(-1));
$('shNext').addEventListener('click', () => jumpShowcaseStep(1));
$('shPause').addEventListener('click', () => toggleShowcasePause());
$('shStop').addEventListener('click', () => stopShowcase(true));

controls.addEventListener('start', () => {
  if (showcase.active && !showcase.paused) {
    showcase.paused = true;
    showcase.hasGoal = false;
    $('shPause').textContent = '繼續';
  }
});
$('paintCustom').addEventListener('input', (e) => {
  state.paintId = 'custom';
  state.customPaintHex = e.target.value;
  renderPaintBar();
  applyMaterials();
});
$('lightRange').addEventListener('input', (e) => {
  state.lightLevel = Number(e.target.value) / 100;
  $('lightVal').textContent = `${e.target.value}%`;
  applyLighting();
});
$('btnAmbientToggle').addEventListener('click', () => {
  state.ambientOn = !state.ambientOn;
  renderAmbientBar();
  updateAmbientVisuals(ambientTime);
});
$('ambientCustom').addEventListener('input', (e) => {
  state.ambientCustomHex = e.target.value;
  state.ambientOn = true;
  renderAmbientBar();
  updateAmbientVisuals(ambientTime);
});
$('ambientRange').addEventListener('input', (e) => {
  state.ambientIntensity = Number(e.target.value) / 100;
  $('ambientVal').textContent = `${e.target.value}%`;
  updateAmbientVisuals(ambientTime);
});

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---- Auto Showcase Storyboard ----
function boxCenterVec(meta, name, fallback) {
  const bb = getBox(meta, name);
  if (!bb) return new THREE.Vector3(...fallback);
  return new THREE.Vector3(
    (bb.min[0] + bb.max[0]) * 0.5,
    (bb.min[1] + bb.max[1]) * 0.5,
    (bb.min[2] + bb.max[2]) * 0.5
  );
}

function buildShowcaseSteps(meta) {
  const L = (meta.overall_size_mm?.[0] || 4800) / 1000;
  const dist = Math.max(4.7, L * 1.16);
  const centerY = meta.id === 'model3' ? 0.68 : 0.78;
  const isCT = meta.id === 'cybertruck';
  const isX = meta.id === 'modelx';
  const is3 = meta.id === 'model3';

  const frunkC = boxCenterVec(meta, 'frunk_hood', [L * 0.35, 0.85, 0]);
  const doorC = boxCenterVec(meta, 'door_fl', [0.4, 0.75, -0.9]);
  const rearName = meta.rear_open?.part || 'liftgate';
  const rearC = boxCenterVec(meta, rearName, [-L * 0.45, 0.95, 0]);
  const wheelC = boxCenterVec(meta, 'wheel_fl', [L * 0.3, 0.36, -0.88]);

  const setXray = (val) => {
    if (state.xray !== val) {
      state.xray = val;
      applyMaterials();
    }
  };
  const resetCarState = () => {
    state.doorsOpen = false;
    state.frunkOpen = false;
    state.rearOpen = false;
    state.mirrorsFolded = false;
    state.aeroRemoved = false;
    state.steerDemo = false;
    state.explode = 0;
    $('explodeRange').value = '0';
    $('explodeVal').textContent = '0%';
    setXray(false);
    if (meta.air_suspension) state.suspIdx = 2;
    renderActionBar();
  };

  const steps = [
    {
      title: '360° 全景環繞',
      desc: `${meta.short} 完整外觀比例與線條光影`,
      dur: 8.0,
      enter: () => resetCarState(),
      update: (p) => {
        const ang = Math.PI * 0.24 + p * Math.PI * 2;
        const r = dist * 1.02;
        showcase.camGoalPos.set(Math.cos(ang) * r, dist * 0.34, Math.sin(ang) * r);
        showcase.camGoalTarget.set(0, centerY, 0);
        showcase.hasGoal = true;
      },
    },
    {
      title: '低角度英雄前臉',
      desc: isCT ? '不鏽鋼外骨骼與貫穿式頭燈' : '前臉氣動造型與貫穿式光條',
      dur: 3.6,
      enter: () => {
        state.doorsOpen = false;
        state.frunkOpen = false;
        state.rearOpen = false;
        renderActionBar();
      },
      update: (p) => {
        const ang = 0.25 + p * 0.22;
        const r = dist * 0.84;
        showcase.camGoalPos.set(Math.cos(ang) * r, 0.92 + p * 0.14, Math.sin(ang) * r);
        showcase.camGoalTarget.set(L * 0.22, centerY * 0.85, 0);
        showcase.hasGoal = true;
      },
    },
    {
      title: '後側 3/4 與車尾線條',
      desc: isCT ? '貨斗折角與全寬尾燈組' : '尾部氣動比例與尾燈細節',
      dur: 3.6,
      enter: () => {},
      update: (p) => {
        const ang = Math.PI - 0.35 - p * 0.28;
        const r = dist * 0.88;
        showcase.camGoalPos.set(Math.cos(ang) * r, 1.18 + p * 0.1, Math.sin(ang) * r);
        showcase.camGoalTarget.set(-L * 0.2, centerY * 0.95, 0);
        showcase.hasGoal = true;
      },
    },
    {
      title: '前備箱開啟特寫',
      desc: isCT ? '電動前備箱上掀（52°）' : '前備箱蓋開啟展示置物空間',
      dur: 4.4,
      enter: () => {
        state.doorsOpen = false;
        state.rearOpen = false;
        state.frunkOpen = true;
        renderActionBar();
      },
      update: (p) => {
        const sway = (p - 0.5) * 0.35;
        showcase.camGoalPos.set(frunkC.x + 2.35, frunkC.y + 1.15, sway * 2.2 + 0.95);
        showcase.camGoalTarget.set(frunkC.x - 0.15, frunkC.y + 0.05, 0);
        showcase.hasGoal = true;
      },
    },
    {
      title: isX ? '雙節鷹翼門 / 前門開啟' : '四門全開與座艙視角',
      desc: isX ? 'Model X 經典上掀式雙節鷹翼門' : '同時開啟四門檢視座艙與開門角度',
      dur: 5.2,
      enter: () => {
        state.frunkOpen = false;
        state.rearOpen = false;
        state.doorsOpen = true;
        renderActionBar();
      },
      update: (p) => {
        if (isX) {
          showcase.camGoalPos.set(-0.2 + p * 0.65, 2.05, -4.15);
          showcase.camGoalTarget.set(-0.15, 1.28, -0.2);
        } else {
          showcase.camGoalPos.set(0.35 + p * 0.55, 1.62, -3.95);
          showcase.camGoalTarget.set(0.15, 0.85, doorC.z * 0.25);
        }
        showcase.hasGoal = true;
      },
    },
    {
      title: isCT ? '電動捲簾與尾門平放' : is3 ? '電動行李廂開啟' : '電動掀背尾門開啟',
      desc: isCT ? '捲簾收入捲簾鼓、尾門平放 90°' : '後行李空間與尾門機構開啟角度',
      dur: 4.8,
      enter: () => {
        state.doorsOpen = false;
        state.frunkOpen = false;
        state.rearOpen = true;
        renderActionBar();
      },
      update: (p) => {
        showcase.camGoalPos.set(rearC.x - 2.35, rearC.y + 1.15, -1.55 + p * 1.15);
        showcase.camGoalTarget.set(rearC.x + 0.35, rearC.y - 0.05, 0);
        showcase.hasGoal = true;
      },
    },
    {
      title: isCT ? '拆輪蓋與前後輪反向轉向' : '拆輪蓋與前輪轉向特寫',
      desc: isCT ? '氣動輪蓋拆離 · 前 ±24° / 後 ±10° 反向轉向' : '卸除低風阻輪蓋並展示前輪轉向動態',
      dur: 5.0,
      enter: () => {
        state.rearOpen = false;
        state.aeroRemoved = true;
        state.steerDemo = true;
        renderActionBar();
      },
      update: (p) => {
        if (isCT) {
          showcase.camGoalPos.set(0.35 + p * 0.3, 1.25, -4.45);
          showcase.camGoalTarget.set(0.15, 0.48, -0.35);
        } else {
          showcase.camGoalPos.set(wheelC.x + 1.25, 0.72 + p * 0.12, -2.25);
          showcase.camGoalTarget.set(wheelC.x, wheelC.y + 0.05, wheelC.z + 0.12);
        }
        showcase.hasGoal = true;
      },
    },
  ];

  if (meta.air_suspension && meta.susp_modes?.length) {
    steps.push({
      title: '6 段氣壓懸吊升降展示',
      desc: 'Entry → Low → Medium → High → Very High → Extract',
      dur: 6.0,
      enter: () => {
        state.aeroRemoved = false;
        state.steerDemo = false;
        showcase.lastSuspStep = -1;
        renderActionBar();
      },
      update: (p) => {
        const order = [0, 1, 2, 3, 4, 5, 2];
        const idx = Math.min(order.length - 1, Math.floor(p * order.length));
        if (idx !== showcase.lastSuspStep) {
          showcase.lastSuspStep = idx;
          state.suspIdx = order[idx];
          const m = meta.susp_modes[state.suspIdx];
          $('shDesc').textContent = `${m.label} · 接近/通過/離去角 ${m.angles}`;
        }
        showcase.camGoalPos.set(0.05 + (p - 0.5) * 0.5, 0.85, -dist * 0.96);
        showcase.camGoalTarget.set(0, 0.75, 0);
        showcase.hasGoal = true;
      },
    });
  }

  steps.push(
    {
      title: 'X 光透視 · 電池與電驅',
      desc: `穿透車殼檢視底盤電池包與 ${meta.cell_count} 顆電芯架構`,
      dur: 5.0,
      enter: () => {
        state.aeroRemoved = false;
        state.steerDemo = false;
        setXray(true);
        if (meta.air_suspension) state.suspIdx = 2;
        renderActionBar();
      },
      update: (p) => {
        const ang = -Math.PI * 0.35 + p * Math.PI * 0.72;
        const r = dist * 1.02;
        showcase.camGoalPos.set(Math.cos(ang) * r, dist * 0.52, Math.sin(ang) * r);
        showcase.camGoalTarget.set(0, centerY * 0.85, 0);
        showcase.hasGoal = true;
      },
    },
    {
      title: '爆炸拆解總覽',
      desc: '層層展開全車部件結構再自動復原',
      dur: 5.8,
      enter: () => {
        setXray(false);
        renderActionBar();
      },
      update: (p) => {
        let e = 0;
        if (p < 0.42) e = (p / 0.42) * 0.72;
        else if (p < 0.65) e = 0.72;
        else e = ((1 - p) / 0.35) * 0.72;
        state.explode = Math.max(0, Math.min(1, e));
        const pct = Math.round(state.explode * 100);
        $('explodeRange').value = String(pct);
        $('explodeVal').textContent = `${pct}%`;

        const ang = Math.PI * 0.25 + p * Math.PI * 0.65;
        const r = dist * (1.12 + e * 0.28);
        showcase.camGoalPos.set(Math.cos(ang) * r, dist * (0.42 + e * 0.16), Math.sin(ang) * r);
        showcase.camGoalTarget.set(0, centerY + e * 0.22, 0);
        showcase.hasGoal = true;
      },
    }
  );

  return steps;
}

function updateShowcaseHud() {
  const hud = $('showcaseHud');
  if (!showcase.active || !showcase.steps.length) {
    hud.classList.add('hidden');
    return;
  }
  hud.classList.remove('hidden');
  const st = showcase.steps[showcase.stepIdx];
  $('shIndex').textContent = `${showcase.stepIdx + 1}/${showcase.steps.length}`;
  $('shTitle').textContent = st.title;
  $('shDesc').textContent = st.desc;
  $('shPause').textContent = showcase.paused ? '繼續' : '暫停';
  const pct = Math.min(100, (showcase.totalElapsed / showcase.totalDuration) * 100);
  $('shProgressBar').style.width = `${pct.toFixed(1)}%`;
}

function enterShowcaseStep(idx) {
  showcase.stepIdx = idx;
  showcase.stepElapsed = 0;
  let elapsedBefore = 0;
  for (let i = 0; i < idx; i++) elapsedBefore += showcase.steps[i].dur;
  showcase.totalElapsed = elapsedBefore;
  const st = showcase.steps[idx];
  if (st.enter) st.enter();
  if (st.update) st.update(0);
  updateShowcaseHud();
}

function startShowcase() {
  if (!activeMeta) return;
  closeOverlays('');
  selectedPartId = null;
  isolateMode = false;
  $('partCard').classList.add('hidden');

  showcase.steps = buildShowcaseSteps(activeMeta);
  showcase.totalDuration = showcase.steps.reduce((acc, s) => acc + s.dur, 0) || 1;
  showcase.active = true;
  showcase.paused = false;
  enterShowcaseStep(0);
  syncTopRightTools();
  renderSuspBar();
}

function stopShowcase(resetView = false) {
  showcase.active = false;
  showcase.paused = false;
  showcase.hasGoal = false;
  state.doorsOpen = false;
  state.frunkOpen = false;
  state.rearOpen = false;
  state.mirrorsFolded = false;
  state.aeroRemoved = false;
  state.steerDemo = false;
  state.explode = 0;
  $('explodeRange').value = '0';
  $('explodeVal').textContent = '0%';
  if (state.xray) {
    state.xray = false;
    applyMaterials();
  }
  if (activeMeta?.air_suspension) state.suspIdx = 2;
  updateShowcaseHud();
  renderActionBar();
  renderSuspBar();
  if (resetView && activeMeta) resetCameraForMeta(activeMeta);
}

function toggleShowcasePause() {
  if (!showcase.active) return;
  showcase.paused = !showcase.paused;
  updateShowcaseHud();
}

function jumpShowcaseStep(delta) {
  if (!showcase.active || !showcase.steps.length) return;
  const next = (showcase.stepIdx + delta + showcase.steps.length) % showcase.steps.length;
  enterShowcaseStep(next);
}

// Animation Loop
const clock = new THREE.Clock();
let steerPhase = 0;
let ambientTime = 0;

function damp(cur, target, k, dt) {
  return THREE.MathUtils.lerp(cur, target, 1 - Math.exp(-k * dt));
}

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  ambientTime += dt;

  if (showcase.active && !showcase.paused && showcase.steps.length) {
    const st = showcase.steps[showcase.stepIdx];
    showcase.stepElapsed += dt;
    showcase.totalElapsed += dt;
    const p = Math.min(1, showcase.stepElapsed / st.dur);
    if (st.update) st.update(p);
    if (showcase.hasGoal) {
      const k = 1 - Math.exp(-4.2 * dt);
      camera.position.lerp(showcase.camGoalPos, k);
      controls.target.lerp(showcase.camGoalTarget, k);
    }
    const pct = Math.min(100, (showcase.totalElapsed / showcase.totalDuration) * 100);
    $('shProgressBar').style.width = `${pct.toFixed(1)}%`;

    if (showcase.stepElapsed >= st.dur) {
      if (showcase.stepIdx + 1 < showcase.steps.length) {
        enterShowcaseStep(showcase.stepIdx + 1);
      } else {
        stopShowcase(true);
      }
    }
  }

  controls.update();

  if (activeRig) {
    const a = activeRig.anim;
    const pv = activeRig.pivots;
    a.doors = damp(a.doors, state.doorsOpen ? 1 : 0, 6, dt);
    a.frunk = damp(a.frunk, state.frunkOpen ? 1 : 0, 6, dt);
    a.rear = damp(a.rear, state.rearOpen ? 1 : 0, 5.5, dt);
    a.mirrors = damp(a.mirrors, state.mirrorsFolded ? 1 : 0, 7, dt);
    a.aero = damp(a.aero, state.aeroRemoved ? 1 : 0, 7, dt);
    a.explode = damp(a.explode, state.explode, 8, dt);

    if (state.steerDemo) steerPhase += dt * 1.6;
    const steerTarget = state.steerDemo ? Math.sin(steerPhase) : 0;
    a.steer = damp(a.steer, steerTarget, 8, dt);

    // Doors
    for (const d of pv.doors) {
      d.pivot.rotation.y = d.dir * d.maxRad * a.doors;
    }
    // Falcon Wing Doors
    for (const f of pv.falcon) {
      const upRad = THREE.MathUtils.degToRad(74) * a.doors;
      f.pvUpper.rotation.x = -f.side * upRad;
      f.pvLower.rotation.x = f.side * upRad * 0.88;
    }
    // Frunk
    if (pv.frunk) pv.frunk.pivot.rotation.z = pv.frunk.maxRad * a.frunk;
    // Rear
    if (pv.rear) pv.rear.pivot.rotation.z = pv.rear.maxRad * a.rear;
    if (pv.tonneau) {
      pv.tonneau.obj.position.x = pv.tonneau.basePos.x + a.rear * 1.45;
      pv.tonneau.obj.visible = a.rear < 0.92;
    }
    // Mirrors
    for (const m of pv.mirrors) {
      m.pivot.rotation.y = m.dir * THREE.MathUtils.degToRad(78) * a.mirrors;
    }
    // Aero covers pop off outward
    for (const c of pv.aeroCovers) {
      c.obj.position.z = c.baseZ + c.side * a.aero * 0.42;
      c.obj.visible = a.aero < 0.95;
    }
    // Steering (front ±24°, optional rear steer)
    const fSteer = THREE.MathUtils.degToRad(24) * a.steer;
    for (const w of pv.steerFront) w.rotation.y = fSteer;
    const rRatio = activeRig.meta.rear_steer_ratio || 0;
    for (const w of pv.steerRear) w.rotation.y = fSteer * rRatio;

    // Cybertruck Air Suspension
    const targetSusp = activeRig.meta.air_suspension ? activeRig.meta.susp_modes[state.suspIdx].dy : 0;
    a.suspY = damp(a.suspY, targetSusp, 5, dt);
    activeRig.sprungGroup.position.y = a.suspY;
    for (const st of pv.struts) {
      st.obj.scale.y = 1 + a.suspY * 1.4;
    }

    // Explode offset
    for (const item of activeRig.explodeItems) {
      const e = a.explode < 0.001 ? 0 : a.explode;
      if (e !== (item.lastE ?? 0)) {
        item.obj.position.set(
          item.basePos.x + item.dir.x * e,
          item.basePos.y + item.dir.y * e,
          item.basePos.z + item.dir.z * e
        );
        item.lastE = e;
      }
    }

    // Dynamic ambient modes (breathe / rainbow)
    if (state.ambientOn && state.ambientMode !== 'static') {
      updateAmbientVisuals(ambientTime);
    }
  }

  renderer.render(scene, camera);
}

// Diagnostic hook for headless browser verification
window.__TESLA_APP__ = {
  getVehicles: () => VEHICLES_META.map((m) => ({ id: m.id, name: m.name, parts: m.part_count, cells: m.cell_count })),
  getActive: () => activeMeta?.id,
  selectVehicle,
  selectPart,
  onAction,
  setExplode: (v) => {
    state.explode = v;
    $('explodeRange').value = String(Math.round(v * 100));
    $('explodeVal').textContent = `${Math.round(v * 100)}%`;
    syncTopRightTools();
  },
  setPaint: (idOrHex, finish) => {
    if (idOrHex) {
      if (idOrHex.startsWith('#')) {
        state.paintId = 'custom';
        state.customPaintHex = idOrHex;
      } else {
        state.paintId = idOrHex;
      }
    }
    if (finish) state.paintFinish = finish;
    renderPaintBar();
    applyMaterials();
  },
  setLight: (presetId, level) => {
    if (presetId) state.lightPresetId = presetId;
    if (typeof level === 'number') state.lightLevel = level;
    applyLighting();
    renderLightBar();
  },
  setSusp: (idx) => {
    state.suspIdx = idx;
    renderSuspBar();
  },
  setAmbient: (opts = {}) => {
    if (typeof opts.on === 'boolean') state.ambientOn = opts.on;
    if (typeof opts.idx === 'number') {
      state.ambientIdx = opts.idx;
      state.ambientCustomHex = null;
    }
    if (typeof opts.hex === 'string') state.ambientCustomHex = opts.hex;
    if (typeof opts.mode === 'string') state.ambientMode = opts.mode;
    if (typeof opts.intensity === 'number') state.ambientIntensity = opts.intensity;
    renderAmbientBar();
    updateAmbientVisuals(ambientTime);
  },
  toggleFullscreen,
  startShowcase,
  stopShowcase,
  toggleShowcasePause,
  nextShowcaseStep: () => jumpShowcaseStep(1),
  prevShowcaseStep: () => jumpShowcaseStep(-1),
  getShowcaseState: () => ({
    active: showcase.active,
    paused: showcase.paused,
    stepIdx: showcase.stepIdx,
    totalSteps: showcase.steps.length,
    stepTitle: showcase.steps[showcase.stepIdx]?.title || '',
    totalElapsed: showcase.totalElapsed,
    totalDuration: showcase.totalDuration,
  }),
  getState: () => ({ ...state, selectedPartId, isolateMode, activeId: activeMeta?.id }),
};

// Boot with Cybertruck Cyberbeast (flagship pickup, first tab)
applyLighting();
selectVehicle('cybertruck');
animate();
