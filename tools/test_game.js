const fs = require('fs');
const vm = require('vm');
const html = fs.readFileSync(process.argv[2], 'utf8');
const script = html.match(/<script>([\s\S]*)<\/script>/)[1];

function makeEl(id) {
  return {
    id, children: [], style: {}, textContent: '', innerHTML: '', title: '',
    className: '', width: 800, height: 600,
    classList: { _s: new Set(), add(c){this._s.add(c);}, remove(c){this._s.delete(c);}, contains(c){return this._s.has(c);} },
    addEventListener(){}, appendChild(c){this.children.push(c);},
    getContext(){ return glStub; },
    getBoundingClientRect(){ return {left:0, top:0, width:124, height:124}; },
    requestPointerLock(){},
  };
}
let attribSeq = 0;
const glStub = new Proxy({}, {
  get(t, k) {
    if (k === 'canvas') return null;
    if (typeof k === 'string' && /^[A-Z_]+$/.test(k)) return 1;
    if (k === 'getAttribLocation') return () => attribSeq++;
    if (k === 'getUniformLocation') return () => ({});
    if (k === 'getShaderParameter') return () => true;
    if (k === 'getShaderInfoLog') return () => '';
    if (k === 'createBuffer' || k === 'createTexture' || k === 'createShader' || k === 'createProgram') return () => ({});
    return () => {};
  }
});
const els = {};
const storage = {};
const sandbox = {
  console, Math, JSON, Uint8Array, Int16Array, Float32Array, Array, Object, Map, Set,
  performance: { now: () => 0 },
  innerWidth: 1280, innerHeight: 800, devicePixelRatio: 1,
  matchMedia: () => ({ matches: false }),
  addEventListener(){}, removeEventListener(){},
  requestAnimationFrame(){},
  localStorage: {
    getItem: k => storage[k] ?? null,
    setItem: (k, v) => { storage[k] = v; },
    removeItem: k => { delete storage[k]; },
  },
  document: {
    getElementById: id => els[id] ?? (els[id] = makeEl(id)),
    createElement: tag => {
      const el = makeEl(tag);
      if (tag === 'canvas') el.getContext = () => ({ drawImage(){}, imageSmoothingEnabled: false });
      return el;
    },
    querySelector: () => makeEl('q'),
    addEventListener(){}, exitPointerLock(){}, hidden: false, pointerLockElement: null,
  },
  Image: class {
    set src(v) { this._src = v; setTimeout(() => this.onload && this.onload(), 0); }
    get src() { return this._src; }
  },
  setTimeout, clearTimeout, btoa: s => Buffer.from(s, 'binary').toString('base64'),
  atob: s => Buffer.from(s, 'base64').toString('binary'),
  confirm: () => true,
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;
vm.createContext(sandbox);

const tests = `
;(async () => {
  const out = [];
  const assert = (name, cond) => { out.push((cond ? 'PASS ' : 'FAIL ') + name); if (!cond) process.exitCode = 1; };
  await new Promise(r => setTimeout(r, 30));
  assert('atlas ready', atlasReady === true);
  rebuildMesh(); assert('mesh built', [...chunks.values()].reduce((a,c)=>a+c.meshCount,0) > 1000);
  const counts = {};
  for (const c of chunks.values()) for (const id of c.data) counts[id] = (counts[id]||0)+1;
  assert('terrain has grass', counts[B.GRASS] > 100);
  assert('terrain has stone', counts[B.STONE] > 1000);
  assert('terrain has bedrock floor', counts[B.BEDROCK] >= 49*CH*CH);
  assert('terrain has water or sand', (counts[B.WATER]||0) + (counts[B.SAND]||0) > 0);
  assert('trees exist', (counts[B.LOG]||0) > 0 && (counts[B.LEAVES]||0) > 0);
  // stand on surface, look down, break + place
  resetPlayer();
  player.pitch = -1.4;
  const hit = raycast(7);
  assert('raycast hits ground', !!hit);
  const before = getB(hit.x, hit.y, hit.z);
  breakBlock();
  assert('break removes block', getB(hit.x, hit.y, hit.z) === 0);
  placeBlock();
  const placed = raycast(7);
  assert('place adds block', !!placed);
  // bomb fuse + explosion spares bedrock
  const bx = 32, bz = 32, by = surfaceY(bx, bz) + 1;
  setB(bx, by, bz, B.BOMB);
  fuses.set(bx+','+by+','+bz, {t: 0.01, id: B.BOMB, x: bx, y: by, z: bz, beepT: 9});
  const bedrockBefore = countBlocks(B.BEDROCK);
  updateFuses(0.05);
  assert('bomb exploded and removed', getB(bx, by, bz) === 0);
  const bedrockAfter = countBlocks(B.BEDROCK);
  assert('explosion spares bedrock', bedrockAfter === bedrockBefore);
  // nuke bigger than bomb (fresh world each)
  const countSolid = () => { let n=0; for (const c of chunks.values()) for (const id of c.data) if (isSolid(id)) n++; return n; };
  generateWorld(12345); resetPlayer();
  let s0 = countSolid();
  explode(32.5, surfaceY(32,32)+0.5, 32.5, B.BOMB);
  const bombRemoved = s0 - countSolid();
  generateWorld(12345); resetPlayer();
  s0 = countSolid();
  explode(32.5, surfaceY(32,32)+0.5, 32.5, B.NUKE);
  const nukeRemoved = s0 - countSolid();
  assert('nuke removes more than bomb ('+bombRemoved+' vs '+nukeRemoved+')', nukeRemoved > bombRemoved * 2);
  // collision: falling onto ground stops
  generateWorld(999); resetPlayer();
  player.pos[1] += 6; player.vel = [0,0,0]; player.fly = false;
  for (let i = 0; i < 240; i++) {
    player.vel[1] -= 27/60;
    player.onGround = false;
    moveAxis(1, player.vel[1]/60);
    if (player.onGround) break;
  }
  assert('player lands on ground', player.onGround && !collides(player.pos));
  // save/load roundtrip
  setB(10, 25, 10, B.BRICK);
  saveGame();
  setB(10, 25, 10, 0);
  assert('load restores world', loadGame() && getB(10, 25, 10) === B.BRICK);
  // survival inventory
  player.mode = 'survival'; inventory = {}; coal = 0;
  give(B.COAL_ORE, 1);
  assert('coal ore gives coal item', coal === 1);
  // --- v0.2 survival crafting ---
  player.mode = 'survival';
  inventory = {}; coal = 0; coalCollected = 0;
  give(B.LOG, 2);
  craftGrid = [B.LOG,0,0,0];
  let res = craftResult();
  assert('craft log->planks', res && res.out === B.PLANKS && res.n === 4);
  craftGrid = [B.PLANKS,B.PLANKS,0,0];
  res = craftResult();
  assert('craft planks->sticks', res && res.out === ITEM.STICK && res.n === 4);
  craftGrid = [B.PLANKS,B.PLANKS,ITEM.STICK,ITEM.STICK];
  res = craftResult();
  assert('craft wood pick', res && res.out === ITEM.WOOD_PICK);
  craftGrid = [B.STONE,B.STONE,ITEM.STICK,ITEM.STICK];
  assert('craft stone pick', craftResult().out === ITEM.STONE_PICK);
  craftGrid = [ITEM.COAL,ITEM.STICK,0,0];
  assert('craft torches', craftResult().out === B.TORCH && craftResult().n === 4);
  craftGrid = [ITEM.COAL,ITEM.COAL,B.GRAVEL,B.GRAVEL];
  assert('craft bomb', craftResult().out === B.BOMB);
  craftGrid = [B.DIRT,0,0,0];
  assert('no recipe for dirt alone', craftResult() === null);
  craftGrid = [0,0,0,0];
  hotbar[selSlot] = B.GRASS;
  const handTime = breakTime(B.STONE);
  hotbar[selSlot] = ITEM.WOOD_PICK;
  const woodTime = breakTime(B.STONE);
  hotbar[selSlot] = ITEM.STONE_PICK;
  const stoneTime = breakTime(B.STONE);
  assert('pick tiers faster ('+handTime+' > '+woodTime+' > '+stoneTime+')', handTime > woodTime && woodTime > stoneTime);
  generateWorld(4242); resetPlayer(); player.mode = 'survival';
  drops = [];
  player.pitch = -1.4; hotbar[selSlot] = ITEM.STONE_PICK;
  const hit2 = raycast(7);
  for (let i = 0; i < 240 && getB(hit2.x,hit2.y,hit2.z) !== 0; i++) updateBreaking(1/60, true);
  assert('hold break removes block', getB(hit2.x,hit2.y,hit2.z) === 0);
  assert('break spawns drop', drops.length >= 1);
  inventory = {}; coal = 0;
  drops = [{id: ITEM.APPLE, p: [player.pos[0], player.pos[1]+0.8, player.pos[2]], v:[0,0,0], t: 1}];
  updateDrops(0.016);
  assert('drop pickup gives apple', countOf(ITEM.APPLE) === 1 && drops.length === 0);
  player.health = 10; hotbar[selSlot] = ITEM.APPLE;
  placeBlock();
  assert('eat apple heals and consumes', player.health === 15 && countOf(ITEM.APPLE) === 0);
  coalCollected = 0; give(ITEM.COAL, 3);
  assert('coal goal counter', coalCollected === 3 && coal === 3);
  // --- v0.3 infinite terrain ---
  generateWorld(777); resetPlayer();
  ensureChunks(500, -420);
  assert('far chunk terrain exists', surfaceY(500,-420) > 0 && getB(500,0,-420) === B.BEDROCK);
  const farH = terrainH(500,-420);
  generateWorld(777);
  assert('terrain deterministic', terrainH(500,-420) === farH);
  setB(500, 30, -420, B.BRICK);
  saveGame(); generateWorld(1);
  assert('v4 edits save/load far block', loadGame() && getB(500,30,-420) === B.BRICK);
  const ov = outlineVerts({x:0,y:10,z:0});
  assert('selection outline white tile', ov.length > 0 && ov[5] === 1.6);
  drops=[{id:B.GRASS,p:[32.5,20,32.5],v:[0,0,0],t:0}];
  assert('drop renders as 3D cube', dropVerts(0).length===36*10);
  settings.quality='high';applySettings();
  assert('quality setting widens view', VIEW_R===4);
  settings.quality='medium';applySettings();
  generateWorld(4242);
  let caveAir=0;for(let x=0;x<64;x++)for(let z=0;z<64;z++)for(let y=3;y<12;y++)if(getB(x,y,z)===0)caveAir++;
  assert('caves carve underground air ('+caveAir+')', caveAir>200);
  const biomeSet=new Set();for(let x=-600;x<600;x+=24)for(let z=-600;z<600;z+=24)biomeSet.add(biomeAt(x,z));
  assert('multiple biomes exist', biomeSet.size>=4);
  assert('new blocks registered', BLOCK_INFO[B.COBBLE]&&BLOCK_INFO[B.IRON_ORE]&&BLOCK_REGISTRY[30].needsTool===true&&BLOCK_INFO[B.FURNACE]);
  console.log(out.join('\\n'));
})().catch(e => { console.error('TEST ERROR', e); process.exitCode = 1; });
`;
sandbox.process = process;
vm.runInContext(script + tests, sandbox);
