/**
 * Procedural robot assets for the NEXORA orchestration stage.
 *
 * Every visible colour comes from the Forest Noir design tokens in
 * src/styles/index.css. Each silhouette is baked into one vertex-coloured
 * body mesh plus one unlit inlay mesh, so a whole robot costs two draw calls
 * rather than one per mechanical part. Geometry and materials are created
 * once per scene and disposed when the scene unmounts.
 */
import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useRef,
  type ReactNode,
} from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import { categoryMeta, type AgentCategory } from '../config/agents'

/** Forest Noir palette - mirrors web/src/styles/index.css and design section 3. */
const T = {
  obsidian: 0x080d0b,
  forest: 0x0d1914,
  panel: 0x12231b,
  panelRaised: 0x182a20,
  emerald: 0x00c987,
  emeraldGlow: 0x24e6a0,
  emeraldDeep: 0x087b55,
  gold: 0xd9b66f,
  goldLight: 0xf0d39a,
  ivory: 0xede9dd,
  ivoryMuted: 0xb8b9aa,
  greyMuted: 0x7e8980,
  line: 0x294034,
} as const

export const SCENE_TOKENS = T

type Vec3 = [number, number, number]
type ShapeKey = 'box' | 'cyl' | 'cyl6' | 'taper' | 'cone' | 'sphere' | 'ico' | 'torus'

type Part = {
  shape: ShapeKey
  color: number
  position: Vec3
  scale: Vec3
  rotation?: Vec3
  glow: boolean
}

type Shapes = Record<ShapeKey, THREE.BufferGeometry>

function makeShapes(): Shapes {
  return {
    box: new THREE.BoxGeometry(1, 1, 1),
    cyl: new THREE.CylinderGeometry(0.5, 0.5, 1, 12),
    cyl6: new THREE.CylinderGeometry(0.5, 0.5, 1, 6),
    taper: new THREE.CylinderGeometry(0.4, 0.5, 1, 6),
    cone: new THREE.ConeGeometry(0.5, 1, 8),
    sphere: new THREE.SphereGeometry(0.5, 10, 8),
    ico: new THREE.IcosahedronGeometry(0.5, 0),
    torus: new THREE.TorusGeometry(0.5, 0.055, 6, 20),
  }
}

/** Tiny DSL so every silhouette stays declarative instead of allocating React nodes. */
function add(
  parts: Part[],
  shape: ShapeKey,
  color: number,
  position: Vec3,
  scale: Vec3,
  rotation?: Vec3,
  glow = false,
): void {
  parts.push({ shape, color, position, scale, rotation, glow })
}

function maker(parts: Part[]) {
  return {
    box: (c: number, p: Vec3, s: Vec3, r?: Vec3, g = false) => add(parts, 'box', c, p, s, r, g),
    cyl: (c: number, p: Vec3, s: Vec3, r?: Vec3, g = false) => add(parts, 'cyl', c, p, s, r, g),
    cyl6: (c: number, p: Vec3, s: Vec3, r?: Vec3, g = false) => add(parts, 'cyl6', c, p, s, r, g),
    taper: (c: number, p: Vec3, s: Vec3, r?: Vec3, g = false) => add(parts, 'taper', c, p, s, r, g),
    cone: (c: number, p: Vec3, s: Vec3, r?: Vec3, g = false) => add(parts, 'cone', c, p, s, r, g),
    sphere: (c: number, p: Vec3, s: Vec3, r?: Vec3, g = false) => add(parts, 'sphere', c, p, s, r, g),
    ico: (c: number, p: Vec3, s: Vec3, r?: Vec3, g = false) => add(parts, 'ico', c, p, s, r, g),
    torus: (c: number, p: Vec3, s: Vec3, r?: Vec3, g = false) => add(parts, 'torus', c, p, s, r, g),
  }
}

/** Bake a list of transformed primitives into a single geometry with vertex colours. */
function bake(parts: Part[], shapes: Shapes, glow: boolean): THREE.BufferGeometry {
  const pieces: THREE.BufferGeometry[] = []
  const matrix = new THREE.Matrix4()
  const quaternion = new THREE.Quaternion()
  const euler = new THREE.Euler()
  const position = new THREE.Vector3()
  const scale = new THREE.Vector3()
  const color = new THREE.Color()

  for (const part of parts) {
    if (part.glow !== glow) continue
    const source = shapes[part.shape]
    const piece = source.index ? source.toNonIndexed() : source.clone()
    const [rx, ry, rz] = part.rotation ?? [0, 0, 0]
    euler.set(rx, ry, rz)
    quaternion.setFromEuler(euler)
    position.set(part.position[0], part.position[1], part.position[2])
    scale.set(part.scale[0], part.scale[1], part.scale[2])
    matrix.compose(position, quaternion, scale)
    piece.applyMatrix4(matrix)
    color.set(part.color)
    const count = piece.getAttribute('position').count
    const colors = new Float32Array(count * 3)
    for (let i = 0; i < count; i += 1) {
      colors[i * 3] = color.r
      colors[i * 3 + 1] = color.g
      colors[i * 3 + 2] = color.b
    }
    piece.setAttribute('color', new THREE.BufferAttribute(colors, 3))
    pieces.push(piece)
  }

  if (pieces.length === 0) return new THREE.BufferGeometry()
  const merged = mergeGeometries(pieces, false) ?? new THREE.BufferGeometry()
  pieces.forEach((piece) => piece.dispose())
  merged.computeBoundingSphere()
  return merged
}

type MeshPair = { body: THREE.BufferGeometry; glow: THREE.BufferGeometry }

export type RobotKit = {
  materials: {
    body: THREE.MeshStandardMaterial
    inlay: THREE.MeshBasicMaterial
    selected: THREE.MeshBasicMaterial
    hover: THREE.MeshBasicMaterial
    emeraldParticle: THREE.MeshBasicMaterial
    goldParticle: THREE.MeshBasicMaterial
  }
  agents: Record<AgentCategory, MeshPair>
  orchestrator: { torso: MeshPair; armLeft: MeshPair; armRight: MeshPair }
  platformAgent: MeshPair
  platformOrchestrator: MeshPair
  ring: THREE.BufferGeometry
  particle: THREE.BufferGeometry
  dispose: () => void
}

function buildPlatformParts(radius: number, grand: boolean): Part[] {
  const parts: Part[] = []
  const m = maker(parts)
  m.cyl(T.obsidian, [0, 0.05, 0], [radius * 2, 0.1, radius * 2])
  m.cyl6(T.panel, [0, 0.14, 0], [radius * 1.86, 0.1, radius * 1.86])
  m.cyl6(T.panelRaised, [0, 0.22, 0], [radius * 1.58, 0.08, radius * 1.58])
  m.torus(T.gold, [0, 0.26, 0], [radius * 1.84, radius * 1.84, 0.9], [-Math.PI / 2, 0, 0])
  const notches = grand ? 8 : 4
  for (let i = 0; i < notches; i += 1) {
    const a = (i / notches) * Math.PI * 2
    m.box(T.greyMuted, [Math.cos(a) * radius * 0.72, 0.27, Math.sin(a) * radius * 0.72], [0.16, 0.03, 0.06], [0, -a, 0])
  }
  if (grand) {
    m.torus(T.gold, [0, 0.03, 0], [radius * 1.94, radius * 1.94, 1], [-Math.PI / 2, 0, 0])
    m.torus(T.goldLight, [0, 0.36, 0], [radius * 1.28, radius * 1.28, 0.8], [-Math.PI / 2, 0, 0])
    m.torus(T.emerald, [0, 0.27, 0], [radius * 1.46, radius * 1.46, 0.7], [-Math.PI / 2, 0, 0], true)
  }
  return parts
}

/** Central orchestrator: layered armour, chest core, visor and gold mechanics. */
function buildOrchestratorTorso(): Part[] {
  const parts: Part[] = []
  const m = maker(parts)

  // Stance and legs.
  for (const x of [-0.29, 0.29]) {
    m.box(T.obsidian, [x, 0.09, 0.07], [0.36, 0.18, 0.56])
    m.cyl6(T.panel, [x, 0.5, 0], [0.24, 0.7, 0.24])
    m.box(T.panelRaised, [x, 0.52, 0.14], [0.2, 0.5, 0.08])
    m.ico(T.greyMuted, [x, 0.89, 0.02], [0.28, 0.28, 0.28])
    m.cyl(T.gold, [x, 0.89, 0.02], [0.31, 0.06, 0.31])
    m.taper(T.panel, [x, 1.23, 0], [0.3, 0.66, 0.3])
    m.box(T.gold, [x, 1.45, 0.14], [0.16, 0.06, 0.09])
  }
  m.box(T.obsidian, [0, 1.57, 0], [0.94, 0.3, 0.52])
  m.torus(T.gold, [0, 1.62, 0], [0.94, 0.94, 0.7], [-Math.PI / 2, 0, 0])

  // Torso: lower core, chest plates, side armour, back pack.
  m.taper(T.panelRaised, [0, 1.87, 0], [0.74, 0.5, 0.46])
  m.box(T.panel, [0, 2.35, 0], [1.06, 0.8, 0.56])
  m.box(T.panelRaised, [0, 2.67, 0], [1.22, 0.28, 0.62])
  m.box(T.obsidian, [0, 2.35, 0.3], [0.72, 0.56, 0.06])
  for (const x of [-0.57, 0.57]) {
    m.box(T.panelRaised, [x, 2.32, 0], [0.18, 0.68, 0.52], [0, 0, x < 0 ? 0.12 : -0.12])
    m.box(T.gold, [x, 2.6, 0.3], [0.14, 0.05, 0.06])
  }
  m.box(T.greyMuted, [0, 2.83, 0], [1.5, 0.2, 0.5])
  m.cyl6(T.obsidian, [0, 2.94, 0], [0.68, 0.18, 0.56])
  m.box(T.panel, [0, 2.3, -0.42], [0.74, 0.8, 0.3])
  for (const x of [-0.24, 0.24]) m.cyl(T.greyMuted, [x, 2.3, -0.59], [0.13, 0.62, 0.13])

  // Champagne-gold machined trim.
  for (const x of [-0.43, 0.43]) m.box(T.gold, [x, 2.35, 0.31], [0.05, 0.66, 0.04])
  m.box(T.gold, [0, 2.1, 0.31], [0.82, 0.05, 0.04])
  m.box(T.goldLight, [0, 2.79, 0.32], [0.46, 0.05, 0.05])

  // Emerald inlays: chest core, vertical strips, collar and back core.
  m.ico(T.emeraldGlow, [0, 2.4, 0.35], [0.28, 0.36, 0.14], undefined, true)
  for (const x of [-0.29, 0.29]) m.box(T.emerald, [x, 2.34, 0.32], [0.04, 0.46, 0.03], undefined, true)
  m.box(T.emerald, [0, 2.93, 0.29], [0.4, 0.04, 0.03], undefined, true)
  m.ico(T.emerald, [0, 2.3, -0.62], [0.2, 0.2, 0.12], undefined, true)

  // Neck and distinctive helmet with visor.
  m.cyl6(T.greyMuted, [0, 3.04, 0], [0.26, 0.2, 0.26])
  m.box(T.panel, [0, 3.32, 0], [0.62, 0.5, 0.56])
  m.cyl6(T.panelRaised, [0, 3.59, 0], [0.56, 0.18, 0.52])
  m.cone(T.gold, [0, 3.82, 0], [0.18, 0.36, 0.18])
  m.box(T.obsidian, [0, 3.26, 0.3], [0.52, 0.26, 0.08])
  for (const x of [-0.34, 0.34]) m.box(T.panelRaised, [x, 3.24, 0.12], [0.1, 0.38, 0.3])
  for (const x of [-0.39, 0.39]) m.cyl6(T.gold, [x, 3.34, 0], [0.18, 0.12, 0.18], [0, 0, Math.PI / 2])
  m.box(T.emeraldGlow, [0, 3.33, 0.35], [0.46, 0.09, 0.04], undefined, true)
  return parts
}

/** One arm pivot, local origin at the shoulder. Mirrored with a side factor. */
function buildOrchestratorArm(side: -1 | 1): Part[] {
  const parts: Part[] = []
  const m = maker(parts)
  m.sphere(T.panelRaised, [0, 0, 0], [0.48, 0.36, 0.48])
  m.torus(T.gold, [0, 0, 0], [0.5, 0.5, 0.5], [Math.PI / 2, 0, 0])
  m.taper(T.panel, [0, -0.4, 0], [0.28, 0.6, 0.28])
  m.box(T.greyMuted, [0, -0.42, 0.16], [0.16, 0.4, 0.06])
  m.ico(T.greyMuted, [0, -0.74, 0], [0.3, 0.3, 0.3])
  m.cyl(T.gold, [0, -0.74, 0], [0.32, 0.07, 0.32])
  m.box(T.panel, [0, -1.08, 0.02], [0.36, 0.62, 0.38])
  m.box(T.panelRaised, [0, -1.06, 0.24], [0.4, 0.36, 0.08])
  m.cyl6(T.greyMuted, [0, -1.44, 0.02], [0.2, 0.14, 0.2])
  m.box(T.panelRaised, [0, -1.58, 0.04], [0.32, 0.22, 0.22])
  for (const x of [-0.1, 0, 0.1]) m.box(T.ivoryMuted, [x, -1.79, 0.08], [0.07, 0.24, 0.09])
  m.box(T.ivoryMuted, [side * 0.21, -1.62, 0.1], [0.09, 0.18, 0.1], [0, 0, side * 0.35])
  m.box(T.emerald, [0, -1.06, 0.3], [0.05, 0.4, 0.03], undefined, true)
  m.ico(T.emerald, [side * 0.17, 0.03, 0.2], [0.1, 0.1, 0.06], undefined, true)
  return parts
}

function accentFor(category: AgentCategory): number {
  const tone = categoryMeta[category].tone
  return tone === 'gold' ? T.gold : tone === 'emerald' ? T.emeraldGlow : T.ivoryMuted
}

/** Gates: broad shield torso, scanning tablet and upright fin sensor. */
function buildGate(accent: number): Part[] {
  const parts: Part[] = []
  const m = maker(parts)
  for (const x of [-0.2, 0.2]) {
    m.box(T.obsidian, [x, 0.07, 0.06], [0.26, 0.14, 0.44])
    m.cyl6(T.panel, [x, 0.34, 0], [0.19, 0.46, 0.19])
    m.ico(T.greyMuted, [x, 0.61, 0], [0.22, 0.22, 0.22])
    m.taper(T.panelRaised, [x, 0.83, 0], [0.23, 0.36, 0.23])
  }
  m.box(T.obsidian, [0, 1.02, 0], [0.64, 0.18, 0.38])
  m.box(T.panel, [0, 1.38, 0], [0.8, 0.72, 0.36])
  m.box(T.obsidian, [0, 1.38, 0.21], [0.64, 0.58, 0.06])
  m.box(T.gold, [0, 1.38, 0.25], [0.06, 0.48, 0.03])
  m.box(T.gold, [0, 1.38, 0.25], [0.48, 0.06, 0.03])
  m.box(T.panelRaised, [0, 1.7, 0], [0.86, 0.18, 0.42])
  for (const x of [-0.48, 0.48]) m.box(T.panelRaised, [x, 1.6, 0], [0.26, 0.22, 0.44])
  m.box(T.panel, [0, 1.94, 0], [0.44, 0.42, 0.4])
  m.cone(T.gold, [0, 2.22, 0], [0.16, 0.28, 0.16])
  for (const x of [-0.27, 0.27]) m.cyl6(T.greyMuted, [x, 1.96, 0], [0.14, 0.1, 0.14], [0, 0, Math.PI / 2])
  m.box(accent, [0, 1.98, 0.22], [0.34, 0.06, 0.03], undefined, true)
  for (const x of [-0.5, 0.5]) {
    m.cyl(T.panel, [x, 1.3, 0], [0.18, 0.44, 0.18])
    m.ico(T.greyMuted, [x, 1.06, 0], [0.22, 0.22, 0.22])
    m.box(T.panelRaised, [x, 0.82, 0], [0.2, 0.42, 0.22])
  }
  m.box(T.panelRaised, [-0.56, 0.6, 0.24], [0.34, 0.38, 0.07], [0.1, -0.15, 0])
  m.box(accent, [-0.56, 0.6, 0.29], [0.2, 0.16, 0.02], undefined, true)
  m.box(T.panelRaised, [0.5, 0.56, 0.08], [0.22, 0.16, 0.2])
  for (const x of [0.44, 0.56]) m.cone(T.ivoryMuted, [x, 0.38, 0.12], [0.08, 0.22, 0.08], [Math.PI, 0, 0])
  return parts
}

/** Spot methods: agile striker with angled pauldrons and blade forearms. */
function buildSpotMethod(accent: number): Part[] {
  const parts: Part[] = []
  const m = maker(parts)
  for (const x of [-0.19, 0.19]) {
    m.box(T.obsidian, [x, 0.07, 0.1], [0.22, 0.14, 0.46])
    m.cyl6(T.panel, [x, 0.4, 0], [0.17, 0.56, 0.17], [0, 0, x * 0.12])
    m.ico(T.greyMuted, [x, 0.72, 0.02], [0.21, 0.21, 0.21])
    m.taper(T.panelRaised, [x, 0.95, 0], [0.2, 0.4, 0.2])
  }
  m.box(T.obsidian, [0, 1.12, 0], [0.56, 0.18, 0.34])
  m.taper(T.panel, [0, 1.45, 0], [0.64, 0.62, 0.38])
  m.box(T.panelRaised, [0, 1.46, 0.22], [0.46, 0.4, 0.07], [0, 0, 0.16])
  m.box(T.gold, [0, 1.7, 0.23], [0.36, 0.04, 0.04], [0, 0, 0.16])
  for (const x of [-0.42, 0.42]) {
    m.cone(T.panelRaised, [x * 1.08, 1.67, 0], [0.36, 0.46, 0.36], [0, 0, x < 0 ? 1.2 : -1.2])
    m.cyl(T.panel, [x, 1.36, 0], [0.16, 0.42, 0.16])
    m.ico(T.greyMuted, [x, 1.12, 0], [0.2, 0.2, 0.2])
    m.box(T.panelRaised, [x, 0.92, 0.06], [0.2, 0.36, 0.22])
    m.cone(T.greyMuted, [x, 0.82, 0.32], [0.18, 0.5, 0.18], [Math.PI / 2, 0, 0])
    m.box(accent, [x, 0.92, 0.19], [0.04, 0.3, 0.03], undefined, true)
  }
  m.ico(T.panel, [0, 1.9, 0], [0.44, 0.4, 0.42])
  for (const x of [-0.16, 0.16]) m.cone(T.gold, [x, 2.18, -0.04], [0.1, 0.3, 0.1], [0, 0, x * 1.4])
  m.box(T.obsidian, [0, 1.9, 0.22], [0.34, 0.14, 0.05])
  m.box(accent, [0, 1.92, 0.26], [0.28, 0.05, 0.03], undefined, true)
  return parts
}

/** Futures methods: heavy V-chest, horned helmet and hydraulic claw. */
function buildFuturesMethod(accent: number): Part[] {
  const parts: Part[] = []
  const m = maker(parts)
  for (const x of [-0.28, 0.28]) {
    m.box(T.obsidian, [x, 0.08, 0.08], [0.32, 0.16, 0.54])
    m.cyl6(T.panel, [x, 0.42, 0], [0.24, 0.5, 0.24])
    m.ico(T.greyMuted, [x, 0.7, 0], [0.26, 0.26, 0.26])
    m.taper(T.panelRaised, [x, 0.91, 0], [0.27, 0.38, 0.27])
  }
  m.box(T.obsidian, [0, 1.08, 0], [0.76, 0.2, 0.42])
  m.box(T.panel, [0, 1.42, 0], [0.9, 0.68, 0.44])
  m.box(T.obsidian, [0, 1.44, 0.24], [0.3, 0.42, 0.07])
  m.ico(accent, [0, 1.44, 0.3], [0.16, 0.2, 0.08], undefined, true)
  for (const x of [-0.24, 0.24]) {
    m.box(T.panelRaised, [x, 1.48, 0.24], [0.34, 0.5, 0.08], [0, 0, x < 0 ? 0.32 : -0.32])
    m.box(T.gold, [x, 1.48, 0.3], [0.3, 0.04, 0.03], [0, 0, x < 0 ? 0.32 : -0.32])
  }
  m.box(T.panelRaised, [0, 1.73, 0], [1.0, 0.2, 0.48])
  for (const x of [-0.54, 0.54]) {
    m.box(T.panelRaised, [x, 1.64, 0], [0.34, 0.26, 0.5])
    m.cone(T.gold, [x * 1.12, 1.9, 0], [0.14, 0.36, 0.14], [0, 0, x < 0 ? 0.5 : -0.5])
  }
  m.box(T.panel, [0, 1.97, 0], [0.5, 0.42, 0.46])
  for (const x of [-0.26, 0.26]) m.cone(T.greyMuted, [x, 2.28, -0.02], [0.14, 0.38, 0.14], [0, 0, x < 0 ? 0.4 : -0.4])
  m.box(T.obsidian, [0, 1.98, 0.25], [0.4, 0.16, 0.05])
  m.box(accent, [0, 1.99, 0.29], [0.3, 0.05, 0.03], undefined, true)
  // Left hydraulic piston, right three-finger claw.
  m.cyl(T.panel, [-0.58, 1.32, 0], [0.22, 0.44, 0.22])
  m.cyl(T.greyMuted, [-0.58, 0.96, 0], [0.12, 0.4, 0.12])
  m.box(T.panelRaised, [-0.58, 0.72, 0.04], [0.3, 0.3, 0.28])
  m.cyl(T.panel, [0.58, 1.32, 0], [0.22, 0.44, 0.22])
  m.ico(T.greyMuted, [0.58, 1.06, 0], [0.24, 0.24, 0.24])
  m.box(T.panelRaised, [0.58, 0.82, 0.06], [0.28, 0.24, 0.26])
  for (const x of [0.49, 0.58, 0.67]) m.cone(T.ivoryMuted, [x, 0.58, 0.14], [0.09, 0.28, 0.09], [Math.PI, 0, 0])
  return parts
}

/** Support workers: boxy carrier with tool pods and paired manipulators. */
function buildSupport(accent: number): Part[] {
  const parts: Part[] = []
  const m = maker(parts)
  for (const x of [-0.22, 0.22]) {
    m.box(T.obsidian, [x, 0.07, 0.06], [0.26, 0.14, 0.44])
    m.box(T.panel, [x, 0.38, 0], [0.22, 0.52, 0.22])
    m.ico(T.greyMuted, [x, 0.68, 0], [0.22, 0.22, 0.22])
    m.box(T.panelRaised, [x, 0.9, 0], [0.24, 0.34, 0.24])
  }
  m.box(T.obsidian, [0, 1.06, 0], [0.7, 0.18, 0.4])
  m.box(T.panel, [0, 1.42, 0], [0.84, 0.66, 0.42])
  m.box(T.panelRaised, [0, 1.42, 0.24], [0.6, 0.46, 0.06])
  for (const x of [-0.3, 0.3]) {
    m.cyl6(T.greyMuted, [x, 1.44, -0.28], [0.18, 0.5, 0.18])
    m.torus(T.gold, [x, 1.62, -0.28], [0.2, 0.2, 0.6])
  }
  m.box(T.gold, [0, 1.72, 0], [0.9, 0.16, 0.46])
  m.box(T.panel, [0, 1.92, 0], [0.56, 0.32, 0.44])
  m.box(T.obsidian, [0, 1.93, 0.24], [0.46, 0.16, 0.04])
  for (const x of [-0.14, 0.14]) m.ico(accent, [x, 1.93, 0.27], [0.11, 0.11, 0.05], undefined, true)
  m.cyl(T.greyMuted, [0.2, 2.16, -0.1], [0.05, 0.3, 0.05])
  m.ico(T.gold, [0.2, 2.32, -0.1], [0.09, 0.09, 0.09])
  for (const x of [-0.53, 0.53]) {
    m.box(T.panelRaised, [x, 1.62, 0], [0.3, 0.22, 0.46])
    m.cyl(T.panel, [x, 1.34, 0], [0.18, 0.42, 0.18])
    m.ico(T.greyMuted, [x, 1.1, 0], [0.2, 0.2, 0.2])
    m.box(T.panelRaised, [x, 0.86, 0.04], [0.22, 0.4, 0.24])
    m.box(T.ivoryMuted, [x - 0.09, 0.6, 0.12], [0.07, 0.18, 0.1], [0, 0, -0.24])
    m.box(T.ivoryMuted, [x + 0.09, 0.6, 0.12], [0.07, 0.18, 0.1], [0, 0, 0.24])
  }
  return parts
}

/** Signal engine: cylindrical core, stacked rings and compact piston arms. */
function buildEngine(accent: number): Part[] {
  const parts: Part[] = []
  const m = maker(parts)
  for (let i = 0; i < 3; i += 1) {
    const a = (i / 3) * Math.PI * 2
    m.cyl6(T.panel, [Math.cos(a) * 0.34, 0.34, Math.sin(a) * 0.34], [0.18, 0.6, 0.18], [Math.sin(a) * 0.25, 0, -Math.cos(a) * 0.25])
    m.box(T.obsidian, [Math.cos(a) * 0.44, 0.07, Math.sin(a) * 0.44], [0.24, 0.14, 0.3], [0, -a, 0])
  }
  m.cyl(T.panel, [0, 1.0, 0], [0.66, 0.88, 0.66])
  m.cyl6(T.panelRaised, [0, 1.0, 0], [0.74, 0.5, 0.74])
  for (const y of [0.72, 1.02, 1.32]) m.torus(T.gold, [0, y, 0], [0.78, 0.78, 0.85], [-Math.PI / 2, 0, 0])
  m.cyl(T.obsidian, [0, 1.54, 0], [0.46, 0.16, 0.46])
  m.sphere(T.panelRaised, [0, 1.78, 0], [0.46, 0.44, 0.46])
  m.box(T.obsidian, [0, 1.79, 0.22], [0.36, 0.14, 0.05])
  m.box(accent, [0, 1.8, 0.26], [0.28, 0.06, 0.03], undefined, true)
  m.torus(accent, [0, 1.78, 0], [0.5, 0.5, 0.6], [-Math.PI / 2, 0, 0], true)
  for (const x of [-0.52, 0.52]) {
    m.box(T.panelRaised, [x, 1.3, 0], [0.2, 0.2, 0.4])
    m.cyl(T.panel, [x, 1.08, 0], [0.15, 0.38, 0.15])
    m.cyl(T.greyMuted, [x, 0.82, 0.06], [0.09, 0.36, 0.09])
    m.box(T.panelRaised, [x, 0.6, 0.1], [0.18, 0.16, 0.2])
  }
  return parts
}

/** Utilities: compact diagnostic unit on four struts with a sensor dome. */
function buildUtility(accent: number): Part[] {
  const parts: Part[] = []
  const m = maker(parts)
  for (const x of [-0.3, 0.3]) {
    for (const z of [-0.22, 0.22]) {
      m.cyl6(T.panel, [x * 0.7, 0.3, z], [0.1, 0.56, 0.1], [z * 0.35, 0, -x * 0.35])
      m.box(T.obsidian, [x, 0.07, z], [0.2, 0.12, 0.2])
    }
  }
  m.ico(T.panel, [0, 0.84, 0], [0.58, 0.44, 0.58])
  m.torus(T.gold, [0, 0.84, 0], [0.66, 0.66, 0.7], [-Math.PI / 2, 0, 0])
  m.box(T.panelRaised, [0, 0.86, 0.3], [0.3, 0.18, 0.06])
  m.sphere(T.panelRaised, [0, 1.2, 0], [0.46, 0.38, 0.46])
  for (let i = 0; i < 3; i += 1) {
    const a = (i / 3) * Math.PI * 2 - Math.PI / 2
    m.ico(accent, [Math.cos(a) * 0.2, 1.23, Math.sin(a) * 0.2 + 0.06], [0.11, 0.11, 0.06], undefined, true)
  }
  m.cyl(T.greyMuted, [0, 1.48, 0], [0.05, 0.24, 0.05])
  m.ico(T.gold, [0, 1.62, 0], [0.1, 0.1, 0.1])
  for (const x of [-0.4, 0.4]) {
    m.cyl6(T.panelRaised, [x, 0.98, 0], [0.16, 0.12, 0.16], [0, 0, Math.PI / 2])
    m.cyl(T.panel, [x * 1.18, 0.88, 0], [0.11, 0.34, 0.11])
    m.cone(T.ivoryMuted, [x * 1.24, 0.64, 0.08], [0.1, 0.26, 0.1], [Math.PI / 2, 0, 0])
  }
  return parts
}

function buildAgentParts(category: AgentCategory): Part[] {
  const accent = accentFor(category)
  switch (category) {
    case 'gate':
      return buildGate(accent)
    case 'spot-method':
      return buildSpotMethod(accent)
    case 'futures-method':
      return buildFuturesMethod(accent)
    case 'support':
      return buildSupport(accent)
    case 'engine':
      return buildEngine(accent)
    case 'utility':
      return buildUtility(accent)
    case 'orchestrator':
      return buildGate(T.gold)
  }
}

/** Build the reusable asset library once. Nothing here touches the DOM. */
export function createRobotKit(): RobotKit {
  const shapes = makeShapes()
  const categories: AgentCategory[] = [
    'orchestrator',
    'gate',
    'spot-method',
    'futures-method',
    'support',
    'engine',
    'utility',
  ]

  const agents = {} as Record<AgentCategory, MeshPair>
  for (const category of categories) {
    const parts = buildAgentParts(category)
    agents[category] = { body: bake(parts, shapes, false), glow: bake(parts, shapes, true) }
  }

  const torsoParts = buildOrchestratorTorso()
  const orchestrator = {
    torso: { body: bake(torsoParts, shapes, false), glow: bake(torsoParts, shapes, true) },
    armLeft: bakePair(buildOrchestratorArm(-1), shapes),
    armRight: bakePair(buildOrchestratorArm(1), shapes),
  }

  const grandPlatform = buildPlatformParts(1.55, true)
  const smallPlatform = buildPlatformParts(0.78, false)

  // White is only a neutral multiplier: every visible colour is a baked design token.
  const body = new THREE.MeshStandardMaterial({
    color: 0xffffff,
    vertexColors: true,
    // Metallic but not mirror-like: without an environment map a high metalness
    // value would render the armour almost black under the stage lights.
    metalness: 0.35,
    roughness: 0.48,
  })
  const inlay = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false })
  const selected = new THREE.MeshBasicMaterial({
    color: T.emeraldGlow,
    toneMapped: false,
    transparent: true,
    opacity: 0.92,
    depthWrite: false,
  })
  const hover = new THREE.MeshBasicMaterial({
    color: T.gold,
    toneMapped: false,
    transparent: true,
    opacity: 0.75,
    depthWrite: false,
  })
  const emeraldParticle = new THREE.MeshBasicMaterial({
    color: T.emeraldGlow,
    toneMapped: false,
    transparent: true,
    opacity: 0.6,
    depthWrite: false,
  })
  const goldParticle = new THREE.MeshBasicMaterial({
    color: T.gold,
    toneMapped: false,
    transparent: true,
    opacity: 0.6,
    depthWrite: false,
  })
  const ring = new THREE.TorusGeometry(0.5, 0.022, 6, 48)
  const particle = new THREE.IcosahedronGeometry(0.5, 0)

  const kit: RobotKit = {
    materials: { body, inlay, selected, hover, emeraldParticle, goldParticle },
    agents,
    orchestrator,
    platformAgent: { body: bake(smallPlatform, shapes, false), glow: bake(smallPlatform, shapes, true) },
    platformOrchestrator: { body: bake(grandPlatform, shapes, false), glow: bake(grandPlatform, shapes, true) },
    ring,
    particle,
    dispose: () => undefined,
  }

  const geometries: THREE.BufferGeometry[] = [
    ...Object.values(shapes),
    ...Object.values(agents).flatMap((pair) => [pair.body, pair.glow]),
    orchestrator.torso.body,
    orchestrator.torso.glow,
    orchestrator.armLeft.body,
    orchestrator.armLeft.glow,
    orchestrator.armRight.body,
    orchestrator.armRight.glow,
    kit.platformAgent.body,
    kit.platformAgent.glow,
    kit.platformOrchestrator.body,
    kit.platformOrchestrator.glow,
    ring,
    particle,
  ]
  const materials: THREE.Material[] = Object.values(kit.materials)
  kit.dispose = () => {
    geometries.forEach((geometry) => geometry.dispose())
    materials.forEach((material) => material.dispose())
  }
  return kit
}

function bakePair(parts: Part[], shapes: Shapes): MeshPair {
  return { body: bake(parts, shapes, false), glow: bake(parts, shapes, true) }
}

const RobotKitContext = createContext<RobotKit | null>(null)

export function useRobotKit(): RobotKit {
  const kit = useContext(RobotKitContext)
  if (!kit) throw new Error('Robot components must be rendered inside RobotKitProvider')
  return kit
}

export function RobotKitProvider({ children }: { children: ReactNode }) {
  const kit = useMemo(() => createRobotKit(), [])
  useEffect(() => () => kit.dispose(), [kit])
  return <RobotKitContext.Provider value={kit}>{children}</RobotKitContext.Provider>
}

function Inlay({ geometry }: { geometry: THREE.BufferGeometry }) {
  const kit = useRobotKit()
  if (!geometry.getAttribute('position')?.count) return null
  return <mesh geometry={geometry} material={kit.materials.inlay} dispose={null} />
}

/** Central humanoid. Arms are separate pivots for slow coordinating gestures. */
export function OrchestratorModel({ reducedMotion = false }: { reducedMotion?: boolean }) {
  const kit = useRobotKit()
  const leftRef = useRef<THREE.Group>(null)
  const rightRef = useRef<THREE.Group>(null)
  const elapsed = useRef(0)

  useFrame((_, delta) => {
    if (reducedMotion) return
    elapsed.current += Math.min(delta, 0.05)
    const t = elapsed.current
    const wave = Math.sin(t * 0.72)
    if (leftRef.current) {
      leftRef.current.rotation.z = -0.18 + wave * 0.05
      leftRef.current.rotation.x = -0.06 + Math.sin(t * 0.5) * 0.04
    }
    if (rightRef.current) {
      rightRef.current.rotation.z = 0.24 - wave * 0.07
      rightRef.current.rotation.x = -0.18 + Math.cos(t * 0.5) * 0.05
    }
  })

  const torso = kit.orchestrator.torso
  return (
    <group>
      <mesh geometry={torso.body} material={kit.materials.body} castShadow dispose={null} />
      <Inlay geometry={torso.glow} />
      <group ref={leftRef} position={[-0.75, 2.62, 0]} rotation={[-0.06, 0, -0.18]}>
        <mesh geometry={kit.orchestrator.armLeft.body} material={kit.materials.body} castShadow dispose={null} />
        <Inlay geometry={kit.orchestrator.armLeft.glow} />
      </group>
      <group ref={rightRef} position={[0.75, 2.62, 0]} rotation={[-0.18, 0, 0.24]}>
        <mesh geometry={kit.orchestrator.armRight.body} material={kit.materials.body} castShadow dispose={null} />
        <Inlay geometry={kit.orchestrator.armRight.glow} />
      </group>
    </group>
  )
}

export function AgentRobot({ category, selected = false }: { category: AgentCategory; selected?: boolean }) {
  const kit = useRobotKit()
  const pair = kit.agents[category]
  return (
    <group scale={selected ? 1.05 : 1}>
      <mesh geometry={pair.body} material={kit.materials.body} castShadow dispose={null} />
      <Inlay geometry={pair.glow} />
    </group>
  )
}

export function AgentPlatform() {
  const kit = useRobotKit()
  return (
    <group>
      <mesh geometry={kit.platformAgent.body} material={kit.materials.body} receiveShadow dispose={null} />
      <Inlay geometry={kit.platformAgent.glow} />
    </group>
  )
}

export function OrchestratorPlatform() {
  const kit = useRobotKit()
  return (
    <group>
      <mesh geometry={kit.platformOrchestrator.body} material={kit.materials.body} receiveShadow castShadow dispose={null} />
      <Inlay geometry={kit.platformOrchestrator.glow} />
    </group>
  )
}

export function SelectionRing({ visible, selected }: { visible: boolean; selected: boolean }) {
  const kit = useRobotKit()
  return (
    <mesh
      geometry={kit.ring}
      material={selected ? kit.materials.selected : kit.materials.hover}
      rotation={[-Math.PI / 2, 0, 0]}
      position={[0, 0.3, 0]}
      scale={1.9}
      visible={visible}
      dispose={null}
    />
  )
}
