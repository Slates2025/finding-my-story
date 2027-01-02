// Wellington - "a slice of the world". Interactive 3D viewer.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

// Filmic contrast to match the Blender render (AgX, high contrast).
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(
  'vec3 CustomToneMapping( vec3 color ) { return color; }',
  `vec3 CustomToneMapping( vec3 color ) {
    vec3 c = clamp( AgXToneMapping( color ), 0.0, 1.0 );
    c = mix( c, c * c * ( 3.0 - 2.0 * c ), 0.45 );
    c = pow( c, vec3( 1.12 ) );
    return clamp( mix( vec3( dot( c, vec3( 0.2126, 0.7152, 0.0722 ) ) ), c, 1.28 ), 0.0, 1.0 );
  }`);

// Windows, floors and cladding are drawn by the graphics card rather than stored
// in the file. They are area-averaged, so they never shimmer from far away.
const FACADE_HEAD = `
varying vec2 vWall; varying vec2 vKind; float gGlass; float gLit;
float hash3( vec3 p ) { p = fract( p * vec3( .1031, .1030, .0973 ) ); p += dot( p, p.yxz + 33.33 ); return fract( ( p.x + p.y ) * p.z ); }
float integ( float t, float lo, float hi ) { return floor( t ) * ( hi - lo ) + clamp( fract( t ) - lo, 0.0, hi - lo ); }
float band( float x, float lo, float hi, float w ) { return ( integ( x + .5 * w, lo, hi ) - integ( x - .5 * w, lo, hi ) ) / w; }`;
const FACADE_BODY = `
gGlass = 0.0; gLit = 0.0;
int kind = int( vKind.x + .5 );
if ( kind > 0 ) {
  float R = vKind.y / 255.0; vec4 k = vec4( 3.3, 3.9, .44, .52 );
  if ( kind == 1 ) k = vec4( 1.6, 3.8, .94, .50 ); else if ( kind == 2 ) k = vec4( 1.5, 3.8, .92, .84 );
  else if ( kind == 4 ) k = vec4( 4.6, 3.1, .74, .66 ); else if ( kind == 5 ) k = vec4( 6., 5., .34, .34 );
  else if ( kind == 6 ) k = vec4( 4.2, 3., .36, .40 ); else if ( kind == 7 ) k = vec4( 3.4, 4.2, .42, .58 );
  else if ( kind == 8 ) k = vec4( 1.4, 4., .9, .5 ); else if ( kind == 10 ) k = vec4( 4., 4., .5, .45 );
  else if ( kind == 11 ) k = vec4( 3.2, 1.6, .96, .93 ); else if ( kind == 12 ) k = vec4( 2.2, 4.2, .94, .80 );
  else if ( kind == 9 ) k = vec4( 7., 9., .95, .96 );
  vec2 c = vWall / k.xy; vec2 w = clamp( fwidth( vWall ), 1e-3, 60. ); vec2 cw = w / k.xy;
  float fade = clamp( 1.6 - 1.6 * max( cw.x, cw.y ), 0., 1. );
  float h = mix( .5, hash3( vec3( floor( c ) + 200., vKind.y * 3.1 + 7. ) ), fade );
  float win = band( c.x, .5 - k.z * .5, .5 + k.z * .5, cw.x ) * band( c.y, .94 - k.w, .94, cw.y );
  if ( kind == 11 || kind == 9 ) {
    diffuseColor.rgb *= mix( .60, mix( 1., .82 + .36 * h, .8 ), win );
  } else {
    if ( kind <= 4 && vWall.y < 4. ) win = band( vWall.x / 4.5, .1, 1., w.x / 4.5 ) * smoothstep( .3, .6, vWall.y ) * ( 1. - smoothstep( 3.1, 3.4, vWall.y ) );
    vec3 tint = kind == 2 ? mix( vec3( .035, .085, .13 ), vec3( .07, .14, .17 ), R ) : vec3( .035, .055, .07 );
    if ( kind == 12 ) tint = vec3( .04, .15, .14 );
    vec3 glass = mix( tint, vec3( .01, .02, .03 ), h * .5 ); glass = mix( glass, vec3( .42, .40, .35 ), step( .86, h ) * .3 );
    if ( kind == 1 || kind == 4 ) { float slab = band( c.y, .0, .09, cw.y ); diffuseColor.rgb *= 1. + .28 * slab; }
    gGlass = win; gLit = win * step( h, .03 ) * fade;
    diffuseColor.rgb = mix( diffuseColor.rgb, glass, win );
  }
  diffuseColor.rgb *= mix( .58, 1., smoothstep( -1., 13., vWall.y ) );
}`;

const SUN = new THREE.Vector3(.55, .42, -.72).normalize();

export function createWellington(container, opts = {}) {
  const coarse = matchMedia('(pointer: coarse)').matches;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const embedded = opts.embedded ?? (window.self !== window.top);
  const size = () => { const w = container.clientWidth || 800; return { w, h: container.clientHeight || Math.round(w * 9 / 16) }; };

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, coarse ? 1.5 : 2));
  renderer.toneMapping = THREE.CustomToneMapping;
  renderer.toneMappingExposure = opts.exposure ?? 1.25;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.shadowMap.autoUpdate = false;
  container.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1, 20, 30000);

  // Early-morning light: a low warm sun and a cool sky.
  const sun = new THREE.DirectionalLight(new THREE.Color(1, .68, .42), opts.sun ?? 7.2);
  const mid = new THREE.Vector3(2000, 0, -2000);
  sun.position.copy(mid).addScaledVector(SUN, 6000); sun.target.position.copy(mid);
  sun.castShadow = true;
  const sm = Math.min(coarse ? 2048 : 8192, renderer.capabilities.maxTextureSize);
  sun.shadow.mapSize.set(sm, sm); sun.shadow.bias = -.0006; sun.shadow.radius = 1.5;
  Object.assign(sun.shadow.camera, { left: -2900, right: 2900, top: 1700, bottom: -1700, near: 2500, far: 9500 });
  scene.add(sun, sun.target);

  const sky = new THREE.Scene();
  sky.add(new THREE.Mesh(new THREE.SphereGeometry(50, 48, 32), new THREE.ShaderMaterial({
    side: THREE.BackSide,
    vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
    fragmentShader: `varying vec3 d; void main(){ float y = normalize(d).y; vec3 h = vec3(.95,.72,.58);
      vec3 c = y < 0. ? mix(h, vec3(.30,.28,.30), min(1., -y*3.)) : mix(h, mix(vec3(.50,.58,.74), vec3(.16,.30,.58), smoothstep(.24,1.,y)), smoothstep(0.,.24,y));
      gl_FragColor = vec4(c,1.); }`
  })));
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(sky).texture; scene.environmentIntensity = opts.ambient ?? .75;

  // Drag to turn, scroll to zoom, right-drag to slide.
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.dampingFactor = .07; controls.rotateSpeed = .45; controls.zoomSpeed = .8; controls.panSpeed = .7;
  controls.zoomToCursor = true; controls.screenSpacePanning = false;
  controls.minDistance = 450; controls.maxDistance = 12500; controls.minPolarAngle = .12; controls.maxPolarAngle = 1.53;
  controls.autoRotateSpeed = .35;
  if (coarse && embedded) { controls.touches = { ONE: null, TWO: THREE.TOUCH.DOLLY_ROTATE }; renderer.domElement.style.touchAction = 'pan-y'; }

  const HOME = { dir: new THREE.Vector3(7170, 4950, -3820).normalize(), target: new THREE.Vector3(2000, -500, -2000), dist: 7600, fov: 30 };
  // Opening shot: starts beside Te Papa (same camera as the still, thumbs/wellington.jpg), then pulls back to HOME.
  const OPEN = { pos: new THREE.Vector3(2672, 98, -472), target: new THREE.Vector3(2292, 38, -880), fov: 38.5, hold: 2.5, move: 14 };
  const from = new THREE.Spherical().setFromVector3(OPEN.pos.clone().sub(OPEN.target)), to = new THREE.Spherical().setFromVector3(HOME.dir), at = new THREE.Spherical();
  let intro = still || opts.intro === false ? -1 : 0;   // seconds into the opening shot; -1 when it is over
  const homeDist = () => HOME.dist * Math.max(1, 1.6 / camera.aspect);
  function opening(t) {
    const x = Math.min(1, Math.max(0, (t - OPEN.hold) / OPEN.move)), e = (1 - Math.cos(Math.PI * x)) / 2, end = homeDist();
    at.radius = from.radius * Math.pow(end / from.radius, e);
    const out = (at.radius - from.radius) / (end - from.radius);
    at.theta = from.theta + (to.theta - from.theta) * e; at.phi = from.phi + (to.phi - from.phi) * Math.sin(e * Math.PI / 2);   // rise early, to clear the rooftops
    controls.target.lerpVectors(OPEN.target, HOME.target, out);
    camera.position.setFromSpherical(at).add(controls.target); camera.lookAt(controls.target);
    const wide = Math.min(60, 2 * THREE.MathUtils.radToDeg(Math.atan(Math.tan(THREE.MathUtils.degToRad(OPEN.fov / 2)) * Math.max(1, 1.4 / camera.aspect))));
    camera.fov = wide + (HOME.fov - wide) * e; controls.maxDistance = Math.max(12500, end * 1.2);
    return x >= 1;
  }
  let touched = false, loaded = false;
  function home() {
    const d = homeDist(); intro = -1; camera.fov = HOME.fov; camera.updateProjectionMatrix();
    controls.maxDistance = Math.max(12500, d * 1.2);
    controls.target.copy(HOME.target); camera.position.copy(HOME.target).addScaledVector(HOME.dir, d); controls.update();
  }
  function resize() {
    const { w, h } = size(); renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); if (touched) return; if (intro >= 0) opening(intro); else home();
  }
  new ResizeObserver(resize).observe(container); resize();
  const stop = () => { touched = true; intro = -1; controls.autoRotate = false; opts.onTouch?.(); };
  controls.addEventListener('start', stop); renderer.domElement.addEventListener('wheel', stop, { passive: true });

  const ripple = waterNormals(); const clock = new THREE.Clock(); let water = null;
  function dress(gltf) {
    const get = n => gltf.scene.getObjectByName(n);
    gltf.scene.traverse(o => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
    const ground = get('Ground'); ground.geometry.computeVertexNormals(); ground.material.map.anisotropy = 8; ground.material.flatShading = false; ground.material.needsUpdate = true;

    const city = get('City'), g = city.geometry;
    g.setAttribute('aWall', g.getAttribute('uv')); g.setAttribute('aKind', g.getAttribute('uv1')); g.deleteAttribute('uv'); g.deleteAttribute('uv1');
    const cm = new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: .85, side: THREE.DoubleSide });
    cm.onBeforeCompile = s => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aWall; attribute vec2 aKind; varying vec2 vWall; varying vec2 vKind;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWall = aWall / 32.0; vKind = aKind;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FACADE_HEAD)
        .replace('#include <color_fragment>', '#include <color_fragment>\n' + FACADE_BODY)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix( roughnessFactor, .14, gGlass );')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vec3( 1., .62, .28 ) * gLit * 1.3;');
    };
    city.material = cm;

    const roads = get('Roads'); roads.castShadow = false; Object.assign(roads.material, { side: THREE.DoubleSide, flatShading: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8 });

    water = get('Harbour'); water.castShadow = false;
    const wp = water.geometry.getAttribute('position'), uv = new Float32Array(wp.count * 2), v = new THREE.Vector3(); water.updateWorldMatrix(true, false);
    const nn = new Float32Array(wp.count * 3);
    for (let i = 0; i < wp.count; i++) { v.fromBufferAttribute(wp, i).applyMatrix4(water.matrixWorld); uv[i * 2] = v.x / 170; uv[i * 2 + 1] = v.z / 170; nn[i * 3 + 1] = 1; }
    water.geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); water.geometry.setAttribute('normal', new THREE.BufferAttribute(nn, 3));
    water.material = new THREE.MeshStandardMaterial({ name: 'Harbour', color: new THREE.Color(.002, .092, .108), roughness: .18, normalMap: ripple, normalScale: new THREE.Vector2(.09, .09), polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4 });
    // Keep the sun's sparkle on the water from blowing out to white.
    water.material.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular = reflectedLight.directSpecular / ( 1.0 + reflectedLight.directSpecular * 2.6 );'); };
    const depth = get('Slice_Water'); depth.castShadow = false; depth.material.emissive.set(0x0a3c46); depth.material.emissiveIntensity = .35;

    plant(get('Trees'), gltf.scene);
    scene.add(gltf.scene); renderer.shadowMap.needsUpdate = true;
  }

  // One low-detail tree, drawn 56,000 times.
  function plant(points, root) {
    const pos = points.geometry.getAttribute('position'), sz = points.geometry.getAttribute('_size'); points.updateWorldMatrix(true, false);
    const geo = new THREE.IcosahedronGeometry(1, 0); const p = geo.getAttribute('position');
    const n = new Float32Array(p.count * 3), q = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i).normalize(); n.set([q.x, q.y, q.z], i * 3); const r = 1 + .16 * Math.sin(q.x * 7 + q.z * 5 + q.y * 3); p.setXYZ(i, q.x * r, q.y * r * .95 + .7, q.z * r); }
    geo.setAttribute('normal', new THREE.BufferAttribute(n, 3));
    const total = pos.count, step = coarse ? 2 : 1, count = Math.floor(total / step);
    const mesh = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ roughness: .95 }), count);
    const m = new THREE.Matrix4(), e = new THREE.Euler(), quat = new THREE.Quaternion(), s = new THREE.Vector3(), c = new THREE.Color();
    const pal = [[.022, .05, .016], [.045, .085, .022], [.085, .12, .03], [.13, .14, .05]], stops = [0, .5, .85, 1];
    const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
    for (let i = 0; i < count; i++) {
      const j = i * step; q.fromBufferAttribute(pos, j).applyMatrix4(points.matrixWorld); const r = sz.getX(j) / 40 * (.9 + .3 * rnd(i)) * (step > 1 ? 1.25 : 1);
      quat.setFromEuler(e.set(0, rnd(i + .5) * 6.283, 0)); m.compose(q, quat, s.set(r, r * (.9 + .35 * rnd(i + .25)), r)); mesh.setMatrixAt(i, m);
      const t = rnd(i + .75); let k = 0; while (k < 2 && t > stops[k + 1]) k++; const f = (t - stops[k]) / (stops[k + 1] - stops[k]);
      mesh.setColorAt(i, c.setRGB(...pal[k].map((a, z) => a + (pal[k + 1][z] - a) * f)));
    }
    mesh.name = 'Forest'; mesh.castShadow = mesh.receiveShadow = true; mesh.frustumCulled = false; points.removeFromParent(); scene.add(mesh);
  }

  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  const ready = (opts.data ? loader.parseAsync(opts.data, '') : loader.loadAsync(opts.model, e => e.total && opts.onProgress?.(e.loaded / e.total)))
    .then(g => { dress(g); loaded = true; if (!still && !touched && intro < 0) controls.autoRotate = true; opts.onReady?.(); })
    .catch(e => { console.error(e); opts.onError?.(e); });

  let seen = true, watched = false;   // the opening shot waits until the model is properly on screen
  new IntersectionObserver(es => { const s = es[es.length - 1]; seen = s.isIntersecting; watched = s.intersectionRatio >= .45; }, { threshold: [0, .45] }).observe(container);
  const lo = new THREE.Vector3(150, -500, -3850), hi = new THREE.Vector3(3850, 250, -150), was = new THREE.Vector3();
  renderer.setAnimationLoop(() => {
    if (!seen) return;
    const dt = Math.min(clock.getDelta(), .1);
    if (intro >= 0) {
      if (loaded && watched) intro += dt;
      if (opening(intro)) { intro = -1; controls.update(); controls.autoRotate = true; }
    } else controls.update(dt);
    was.copy(controls.target); controls.target.clamp(lo, hi); camera.position.add(controls.target).sub(was);   // keep the model in view
    const d = camera.position.distanceTo(mid); camera.near = Math.max(5, Math.min(camera.position.y * .25, d - 3200)); camera.far = d + 4500; camera.updateProjectionMatrix();
    ripple.offset.set(clock.elapsedTime * .006, clock.elapsedTime * .004);
    renderer.render(scene, camera);
  });
  return { scene, camera, controls, renderer, sun, ready, home: () => { touched = false; home(); if (!still) controls.autoRotate = true; } };
}

// Seamless wave pattern, made on the fly so there is no extra image to download.
function waterNormals() {
  const N = 256, h = new Float32Array(N * N), d = new Uint8Array(N * N * 4); let seed = 3; const r = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < 46; k++) { const f = 2 + Math.floor(r() * r() * 26), a = r() * 6.283, kx = Math.round(Math.cos(a) * f), ky = Math.round(Math.sin(a) * f), ph = r() * 6.283, am = 1 / Math.pow(Math.hypot(kx, ky) + 1, 1.15);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) h[y * N + x] += am * Math.sin((kx * x + ky * y) / N * 6.28318 + ph); }
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const a = h[y * N + (x + 1) % N] - h[y * N + (x + N - 1) % N], b = h[((y + 1) % N) * N + x] - h[((y + N - 1) % N) * N + x], s = 5, l = Math.hypot(a * s, b * s, 1), i = (y * N + x) * 4;
    d[i] = (-a * s / l * .5 + .5) * 255; d[i + 1] = (-b * s / l * .5 + .5) * 255; d[i + 2] = (1 / l * .5 + .5) * 255; d[i + 3] = 255; }
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
