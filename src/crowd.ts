// A crowd far too big to draw: little pictures of the drawn animals (Tools/crowd.mjs took them), one card each, hopping on their own.
import * as THREE from 'three'
import { HEAD, L } from './paint'
import { rand, url } from './util'

/** Cells of public/art/crowd.webp, 8 × 2. */
export const FACES = { ostrich: [0, 6], owl: [8, 4], frog: [12, 4] } as const
let art: THREE.Texture | null = null
export async function loadCrowd() { art = await new THREE.TextureLoader().loadAsync(url('art/crowd.webp')); art.colorSpace = THREE.NoColorSpace; art.anisotropy = 4 }
let mat: THREE.RawShaderMaterial | null = null
function material() {
  return (mat ??= new THREE.RawShaderMaterial({
    glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { ...L, t: { value: art } },
    vertexShader: `${HEAD} uniform mat4 modelViewMatrix,projectionMatrix; in vec3 position; in vec2 uv; in vec4 a; in vec3 b; out vec2 vU; out float vS; void main(){ float ph=b.y*6.283+uTime*b.z, h=abs(sin(ph)); vec3 p=position; p.x+=.12*sin(ph*.5)*p.y; p.y*=.94+.12*h; p*=a.w; p+=vec3(a.x,a.y+h*.16*a.w,a.z); vU=vec2((mod(b.x,8.)+uv.x)/8.,1.-(floor(b.x/8.)+1.-uv.y)/2.); vS=b.y; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
    fragmentShader: `${HEAD} uniform sampler2D t; uniform vec3 uLit,uDark; in vec2 vU; in float vS; out vec4 o; void main(){ vec4 c=texture(t,vU); if(c.a<.5) discard; o=vec4(c.rgb*mix(uDark,uLit,.72+.28*vS),1.); }`,
  }))
}
export class Crowd {
  mesh: THREE.Mesh; geo = new THREE.InstancedBufferGeometry(); private a: THREE.InstancedBufferAttribute; private b: THREE.InstancedBufferAttribute
  constructor(public max: number, kind: keyof typeof FACES, place: (i: number) => [x: number, y: number, z: number, size: number], wide = 1) {
    const g = new THREE.PlaneGeometry(wide, 2 * wide).translate(0, wide, 0); this.geo.index = g.index; this.geo.setAttribute('position', g.attributes.position); this.geo.setAttribute('uv', g.attributes.uv)
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4); this.b = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3); const [c0, n] = FACES[kind]; const P = Array.from({ length: max }, (_, i) => place(i)).sort((p, q) => q[2] - p[2])
    P.forEach((p, i) => { this.a.setXYZW(i, ...p); this.b.setXYZ(i, c0 + (i % n), Math.random(), rand(5, 9)) }); this.geo.setAttribute('a', this.a); this.geo.setAttribute('b', this.b); this.geo.instanceCount = max
    this.mesh = new THREE.Mesh(this.geo, material()); this.mesh.frustumCulled = false; this.mesh.name = 'crowd'
  }
  set count(n: number) { this.geo.instanceCount = Math.min(this.max, n) }
}
