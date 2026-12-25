// What he eats at two in the morning. A real bowl (blender/objects/ramen.py, its light is in its picture): he holds it with one hand, and with the
// chopsticks in the other one he lifts noodles to his mouth. When the door opens it flies.
import * as THREE from 'three'
import type { Actor } from './actor'
import { fx } from './fx'
import { gltf, scene } from './gfx'
import { sound } from './sound'
import { baked } from './world'
import { clamp, lerp, max, rand, sin, ss, url } from './util'

const V = THREE.Vector3, TILT = 0.3, AT = new V(0, 0.4, 0.42)
const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = new V(), one = new V(1, 1, 1), top = new V(), tip = new V(), rest = new V()
/** Steam: two thin veils that rise and curl, never thick enough to hide his face. */
const steam = () => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, k: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: `varying vec2 u; uniform float t,k;
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y); }
void main(){ float y=u.y,x=u.x-.5; x+=(n(vec2(y*2.6-t*.55,t*.2))-.5)*.5*y; float a=0.; for(int i=0;i<3;i++){ float j=float(i),c=(j-1.)*.17+(n(vec2(y*2.2-t*.6,j*7.))-.5)*.34*y; a+=exp(-pow((x-c)/(.035+.075*y),2.))*(.35+.65*n(vec2(j*3.+x*5.,y*4.5-t*1.3))); }
 a*=smoothstep(0.,.16,y)*pow(1.-y,1.35)*k; gl_FragColor=vec4(vec3(1.,.95,.88),clamp(a,0.,1.)); }` })
export class Ramen {
  root = new THREE.Group(); private sticks!: THREE.Object3D; private pull!: THREE.Object3D; private fly: { v: THREE.Vector3; w: THREE.Vector3; down: number } | null = null; private t = -1; private left = new V(); private right = new V(); private wait = 2; private sung = false; private veil!: THREE.Mesh; private hot = 0
  /** Is he lifting noodles right now? */
  get busy() { return this.t >= 0 }
  async load(env: THREE.Texture | null) {
    const g = await gltf.loadAsync(url('m/ramen.glb')), M = new Map<THREE.Material, THREE.Material>(), part = (n: string) => { const o = g.scene.getObjectByName(n)!, w = new THREE.Group(); w.add(o); this.root.add(w); w.name = 'ramen ' + n; return w }
    g.scene.traverse((c) => { const h = c as THREE.Mesh; if (!h.isMesh) return; const s = h.material as THREE.MeshStandardMaterial; let k = M.get(s); if (!k) { k = baked(s, null, null, 1, env); (k as THREE.ShaderMaterial).uniforms.uGain.value = 1.35; M.set(s, k) } h.material = k; h.castShadow = true; h.frustumCulled = false })
    part('bowl'); this.sticks = part('sticks'); this.pull = part('pull'); for (const o of this.root.children) o.matrixAutoUpdate = false
    this.veil = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 1.3).translate(0, 0.65, 0), steam()); this.veil.renderOrder = 6; this.veil.frustumCulled = false; this.root.add(this.veil); scene.add(this.root)
  }
  /** Into his hands. */
  take() { this.fly = null; this.hot = 0; this.t = -1; this.wait = 1.6; this.root.visible = true; for (const o of this.root.children) o.visible = true }
  hide() { this.root.visible = false; this.fly = null }
  /** The door! */
  drop(a: Actor) { if (this.fly) return; a.hands = [null, null]; this.t = -1; this.sticks.visible = this.pull.visible = false; this.fly = { v: new V(1.9, 3.6, 2.4), w: new V(-3.6, 0.6, -2.6), down: 0 }; sound.hit('splash', { v: 0.5 }); fx.burst('drop', a.x, a.y + 1.1, 12, { vy: 5, z: a.z + 0.9 }) }
  /** hot: it steams, and he eats. */
  update(a: Actor, dt: number, hot: boolean) {
    if (!this.root.visible) return; const bowl = this.root.children[0], S = (this.veil.material as THREE.ShaderMaterial).uniforms
    this.hot += ((hot ? 1 : 0) - this.hot) * (1 - Math.exp(-(hot ? 1.5 : 9) * dt)); S.t.value += dt; S.k.value = 0.95 * this.hot; this.veil.visible = this.hot > 0.02
    if (this.fly) { // it turns in the air and lands on its foot, more or less
      const f = this.fly; bowl.matrix.decompose(p, q, top); f.v.y -= 15 * dt; p.addScaledVector(f.v, dt); q.premultiply(new THREE.Quaternion().setFromEuler(e.set(f.w.x * dt, f.w.y * dt, f.w.z * dt)))
      if (p.y < 0.12 && f.v.y < 0) { p.y = 0.12; f.down++; f.v.set(f.v.x * 0.35, f.down < 3 ? -f.v.y * 0.32 : 0, f.v.z * 0.5); f.w.multiplyScalar(0.3); if (f.down < 3) sound.hit('landwood', { v: 0.5, x: p.x }) } if (f.down) q.slerp(new THREE.Quaternion(), 1 - Math.exp(-9 * dt)); if (f.down > 2) f.v.set(0, 0, 0)
      bowl.matrix.compose(p, q, top); return
    }
    bowl.matrix.copy(a.body).multiply(m.compose(p.copy(AT), q.setFromEuler(e.set(TILT, 0, 0)), one))
    this.veil.position.set(0, 0.2, 0.06).applyMatrix4(bowl.matrix)
    // ——— up, slurp, down
    if (hot && this.t < 0 && (this.wait -= dt) < 0) { this.t = 0; this.sung = false } if (this.t >= 0 && (this.t += dt) > 2.7) { this.t = -1; this.wait = rand(1.6, 3.2) }
    const u = this.t, up = u < 0 ? 0 : ss(0, 0.55, u) * (1 - ss(1.95, 2.5, u)), eat = u < 0 ? 0 : ss(0.75, 1.75, u) // eat: how much of what hangs there is in his mouth
    if (u > 0.7 && !this.sung) { this.sung = true; sound.hit('slurp', { v: 0.75 }); a.face('squint', 1.15) } if (u > 1.9 && u - dt <= 1.9) a.face('happy', 1)
    a.pitch = 0.2 * up
    rest.set(-0.075, 0.245, 0.075).applyMatrix4(bowl.matrix); tip.copy(a.mouthAt); tip.y -= 0.03 * a.scale; tip.z += 0.06 * a.scale; tip.lerpVectors(rest, tip, up); tip.y += 0.06 * a.scale * sin(3.14 * up) + (eat > 0 && eat < 1 ? 0.008 * sin(u * 46) : 0)
    const s = a.scale, out = 0.85 + 0.55 * up /* the hand stays beside his chin, never before his eyes */; this.sticks.matrix.compose(tip, q.setFromEuler(e.set(0.42, 0, out)), p.set(s, s, s))
    // the hands: one under the bowl's rim, one on the chopsticks
    this.left.set(0.268, 0.165, 0.1).applyMatrix4(bowl.matrix); this.right.set(0, 0.27, 0).applyMatrix4(this.sticks.matrix); a.hands = [this.left, this.right]
    const len = max(0.02, (tip.y - rest.y + 0.05 * s) * (1 - eat)); this.pull.visible = up > 0.02 && u < 1.76; this.pull.matrix.compose(tip, q.setFromEuler(e.set(0, 0, 0.05 * sin(u * 9) * (1 - eat) + 0.1 * eat * sin(u * 31))), p.set(s * lerp(1.7, 1.25, clamp(up)), len / 0.3, s * 1.3))
  }
}
