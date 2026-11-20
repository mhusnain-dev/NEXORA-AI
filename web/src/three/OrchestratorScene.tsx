/**
 * Interactive Three.js orchestration stage.
 *
 * The scene is a pure presentation layer: it never fetches data or reports
 * task execution. Flows are decorative and stay visibly subdued unless the
 * parent explicitly passes simulated=true.
 */
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import * as THREE from 'three'
import type { AgentCategory, AgentRole } from '../config/agents'
import {
  AgentPlatform,
  AgentRobot,
  OrchestratorModel,
  OrchestratorPlatform,
  RobotKitProvider,
  SCENE_TOKENS,
  SelectionRing,
  useRobotKit,
} from './RobotModels'
import { SceneErrorBoundary, TopologyFallback } from './SceneErrorBoundary'

export type OrchestratorSceneProps = {
  agents: AgentRole[]
  selectedId: string | null
  onSelect: (id: string | null) => void
  simulated: boolean
  reducedMotion: boolean
  resetKey?: number
  onReady?: () => void
}

const CAMERA_POSITION: [number, number, number] = [11, 8.5, 13]
const CAMERA_TARGET: [number, number, number] = [0, 1.5, 0]
const PARTICLES_PER_PATH = 2
const CATEGORY_ORDER: AgentCategory[] = [
  'orchestrator',
  'gate',
  'spot-method',
  'futures-method',
  'support',
  'engine',
  'utility',
]

type AgentPlacement = { agent: AgentRole; position: [number, number, number] }

/** Deterministic, balanced rings; agents are grouped by category around the centre. */
function layoutAgents(agents: AgentRole[]): AgentPlacement[] {
  if (agents.length === 0) return []
  const ordered = [...agents].sort((a, b) => {
    const byCategory = CATEGORY_ORDER.indexOf(a.category) - CATEGORY_ORDER.indexOf(b.category)
    return byCategory !== 0 ? byCategory : a.name.localeCompare(b.name)
  })
  const ringCount = ordered.length <= 9 ? 1 : ordered.length <= 18 ? 2 : 3
  const radii = ringCount === 1 ? [5.4] : ringCount === 2 ? [5.2, 8] : [5, 7.6, 10.2]
  const buckets: AgentRole[][] = Array.from({ length: ringCount }, () => [])
  ordered.forEach((agent, index) => buckets[index % ringCount].push(agent))

  const placements: AgentPlacement[] = []
  buckets.forEach((bucket, ring) => {
    const step = (Math.PI * 2) / bucket.length
    const offset = -Math.PI / 2 + (ring % 2 === 1 ? step / 2 : 0)
    bucket.forEach((agent, index) => {
      const angle = offset + index * step
      placements.push({
        agent,
        position: [Math.cos(angle) * radii[ring], 0, Math.sin(angle) * radii[ring]],
      })
    })
  })
  return placements
}

/** Camera rig with damped orbit, hard limits and an explicit reset hook. */
function CameraRig({ resetKey, reducedMotion }: { resetKey?: number; reducedMotion: boolean }) {
  const camera = useThree((state) => state.camera)
  const invalidate = useThree((state) => state.invalidate)
  const controls = useThree((state) => state.controls) as unknown as
    | { target: THREE.Vector3; update: () => void }
    | null

  useEffect(() => {
    camera.position.set(CAMERA_POSITION[0], CAMERA_POSITION[1], CAMERA_POSITION[2])
    camera.lookAt(CAMERA_TARGET[0], CAMERA_TARGET[1], CAMERA_TARGET[2])
    if (controls) {
      controls.target.set(CAMERA_TARGET[0], CAMERA_TARGET[1], CAMERA_TARGET[2])
      controls.update()
    }
    invalidate()
  }, [camera, controls, invalidate, resetKey])

  return (
    <OrbitControls
      makeDefault
      enableDamping={!reducedMotion}
      dampingFactor={0.08}
      minPolarAngle={0.35}
      maxPolarAngle={1.45}
      minDistance={6}
      maxDistance={30}
      enablePan={false}
    />
  )
}

/** Pauses work on WebGL context loss and resumes on restoration. */
function ContextGuard({ onLost }: { onLost: (lost: boolean) => void }) {
  const gl = useThree((state) => state.gl)
  const invalidate = useThree((state) => state.invalidate)

  useEffect(() => {
    const canvas = gl.domElement
    const handleLost = (event: Event) => {
      event.preventDefault()
      onLost(true)
    }
    const handleRestored = () => {
      onLost(false)
      invalidate()
    }
    canvas.addEventListener('webglcontextlost', handleLost)
    canvas.addEventListener('webglcontextrestored', handleRestored)
    return () => {
      canvas.removeEventListener('webglcontextlost', handleLost)
      canvas.removeEventListener('webglcontextrestored', handleRestored)
    }
  }, [gl, invalidate, onLost])

  return null
}

function AgentNode({
  agent,
  position,
  selected,
  onSelect,
}: {
  agent: AgentRole
  position: [number, number, number]
  selected: boolean
  onSelect: (id: string | null) => void
}) {
  const [hovered, setHovered] = useState(false)

  useEffect(() => {
    if (!hovered) return
    const previous = document.body.style.cursor
    document.body.style.cursor = 'pointer'
    return () => {
      document.body.style.cursor = previous
    }
  }, [hovered])

  return (
    <group position={position}>
      <group
        onClick={(event) => {
          event.stopPropagation()
          onSelect(selected ? null : agent.id)
        }}
        onPointerOver={(event) => {
          event.stopPropagation()
          setHovered(true)
        }}
        onPointerOut={(event) => {
          event.stopPropagation()
          setHovered(false)
        }}
      >
        <AgentPlatform />
        <AgentRobot category={agent.category} selected={selected} />
      </group>
      <SelectionRing visible={selected || hovered} selected={selected} />
    </group>
  )
}

/** Three lights only: a soft hemisphere, one shadow caster and a centre emerald fill. */
function Stage() {
  return (
    <>
      <hemisphereLight args={[SCENE_TOKENS.forest, SCENE_TOKENS.obsidian, 1.1]} />
      <directionalLight
        position={[7, 12, 9]}
        intensity={1.8}
        color={SCENE_TOKENS.ivory}
        castShadow
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
        shadow-camera-left={-16}
        shadow-camera-right={16}
        shadow-camera-top={16}
        shadow-camera-bottom={-16}
        shadow-camera-near={1}
        shadow-camera-far={42}
        shadow-bias={-0.0004}
      />
      <pointLight position={[0, 3.4, 0]} color={SCENE_TOKENS.emerald} intensity={6} distance={13} decay={2} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.03, 0]} receiveShadow>
        <circleGeometry args={[19, 64]} />
        <meshStandardMaterial color={SCENE_TOKENS.forest} roughness={0.95} metalness={0.05} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]}>
        <ringGeometry args={[14.2, 14.32, 96]} />
        <meshBasicMaterial color={SCENE_TOKENS.line} transparent opacity={0.6} side={THREE.DoubleSide} />
      </mesh>
    </>
  )
}

/**
 * Directional light paths. Two instanced particle sets share one geometry and
 * are updated by ref only. Outbound travels centre -> agent, inbound reverses.
 * No event semantics are attached: these lines never assert real activity.
 */
function FlowPaths({
  placements,
  simulated,
  reducedMotion,
}: {
  placements: AgentPlacement[]
  simulated: boolean
  reducedMotion: boolean
}) {
  const kit = useRobotKit()
  const outboundRef = useRef<THREE.InstancedMesh>(null)
  const inboundRef = useRef<THREE.InstancedMesh>(null)
  const elapsed = useRef(0)
  const dummy = useMemo(() => new THREE.Object3D(), [])
  const point = useMemo(() => new THREE.Vector3(), [])
  const count = placements.length * PARTICLES_PER_PATH

  // Two separate arcs: emerald rides high outward, gold returns on a lower path.
  const curves = useMemo(() => {
    const outbound: THREE.QuadraticBezierCurve3[] = []
    const inbound: THREE.QuadraticBezierCurve3[] = []
    placements.forEach(({ position }) => {
      const start = new THREE.Vector3(0, 1.7, 0)
      const end = new THREE.Vector3(position[0], 1.05, position[2])
      const lift = 1.1 + Math.min(1.4, Math.hypot(position[0], position[2]) * 0.12)
      const middleOut = start.clone().lerp(end, 0.5).add(new THREE.Vector3(0, lift, 0))
      const middleIn = start.clone().lerp(end, 0.5).add(new THREE.Vector3(0, lift * 0.45, 0))
      outbound.push(new THREE.QuadraticBezierCurve3(start, middleOut, end))
      inbound.push(new THREE.QuadraticBezierCurve3(start, middleIn, end))
    })
    return { outbound, inbound }
  }, [placements])

  const lineGeometries = useMemo(() => {
    const build = (set: THREE.QuadraticBezierCurve3[]) => {
      const coords: number[] = []
      set.forEach((curve) => {
        const sampled = curve.getPoints(18)
        for (let i = 0; i < sampled.length - 1; i += 1) {
          const from = sampled[i]
          const to = sampled[i + 1]
          coords.push(from.x, from.y, from.z, to.x, to.y, to.z)
        }
      })
      const geometry = new THREE.BufferGeometry()
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(coords, 3))
      return geometry
    }
    return { outbound: build(curves.outbound), inbound: build(curves.inbound) }
  }, [curves])

  useEffect(
    () => () => {
      lineGeometries.outbound.dispose()
      lineGeometries.inbound.dispose()
    },
    [lineGeometries],
  )

  useEffect(() => {
    kit.materials.emeraldParticle.opacity = simulated ? 0.85 : 0.26
    kit.materials.goldParticle.opacity = simulated ? 0.78 : 0.24
  }, [kit, simulated])

  const place = useCallback(
    (progress: number, index: number, inbound: boolean) => {
      const path = Math.floor(index / PARTICLES_PER_PATH)
      const curve = (inbound ? curves.inbound : curves.outbound)[path]
      if (!curve) return null
      const phase = inbound ? 1 - progress : progress
      curve.getPoint(phase, point)
      return point
    },
    [curves, point],
  )

  useLayoutEffect(() => {
    const outbound = outboundRef.current
    const inbound = inboundRef.current
    if (!outbound || !inbound) return
    const size = simulated ? 0.09 : 0.06
    for (let path = 0; path < curves.outbound.length; path += 1) {
      for (let lane = 0; lane < PARTICLES_PER_PATH; lane += 1) {
        const index = path * PARTICLES_PER_PATH + lane
        const phase = (path * 0.17 + lane * 0.5) % 1
        const outPoint = place(phase, index, false)
        if (outPoint) {
          dummy.position.copy(outPoint)
          dummy.scale.setScalar(size)
          dummy.updateMatrix()
          outbound.setMatrixAt(index, dummy.matrix)
        }
        const inPoint = place(phase, index, true)
        if (inPoint) {
          dummy.position.copy(inPoint)
          dummy.updateMatrix()
          inbound.setMatrixAt(index, dummy.matrix)
        }
      }
    }
    outbound.instanceMatrix.needsUpdate = true
    inbound.instanceMatrix.needsUpdate = true
  }, [curves, dummy, place, simulated])

  useFrame((_, delta) => {
    if (reducedMotion || count === 0) return
    const outbound = outboundRef.current
    const inbound = inboundRef.current
    if (!outbound || !inbound) return
    elapsed.current += Math.min(delta, 0.05)
    const speed = simulated ? 0.17 : 0.045
    const size = simulated ? 0.1 : 0.065
    for (let path = 0; path < curves.outbound.length; path += 1) {
      for (let lane = 0; lane < PARTICLES_PER_PATH; lane += 1) {
        const index = path * PARTICLES_PER_PATH + lane
        const phase = (path * 0.17 + lane / PARTICLES_PER_PATH + elapsed.current * speed) % 1
        const outPoint = place(phase, index, false)
        if (outPoint) {
          dummy.position.copy(outPoint)
          dummy.scale.setScalar(size)
          dummy.updateMatrix()
          outbound.setMatrixAt(index, dummy.matrix)
        }
        const inPoint = place(phase, index, true)
        if (inPoint) {
          dummy.position.copy(inPoint)
          dummy.updateMatrix()
          inbound.setMatrixAt(index, dummy.matrix)
        }
      }
    }
    outbound.instanceMatrix.needsUpdate = true
    inbound.instanceMatrix.needsUpdate = true
  })

  const visible = !reducedMotion && count > 0
  return (
    <group>
      <lineSegments geometry={lineGeometries.outbound} dispose={null}>
        <lineBasicMaterial
          color={SCENE_TOKENS.emerald}
          transparent
          opacity={simulated ? 0.4 : 0.18}
          depthWrite={false}
        />
      </lineSegments>
      <lineSegments geometry={lineGeometries.inbound} dispose={null}>
        <lineBasicMaterial
          color={SCENE_TOKENS.gold}
          transparent
          opacity={simulated ? 0.36 : 0.16}
          depthWrite={false}
        />
      </lineSegments>
      <instancedMesh
        ref={outboundRef}
        args={[kit.particle, kit.materials.emeraldParticle, Math.max(count, 1)]}
        frustumCulled={false}
        visible={visible}
        dispose={null}
      />
      <instancedMesh
        ref={inboundRef}
        args={[kit.particle, kit.materials.goldParticle, Math.max(count, 1)]}
        frustumCulled={false}
        visible={visible}
        dispose={null}
      />
    </group>
  )
}

type SceneContentsProps = Omit<OrchestratorSceneProps, 'onReady'> & {
  onContextLost: (lost: boolean) => void
}

function SceneContents({
  agents,
  selectedId,
  onSelect,
  simulated,
  reducedMotion,
  resetKey,
  onContextLost,
}: SceneContentsProps) {
  const placements = useMemo(() => layoutAgents(agents), [agents])
  return (
    <>
      <ContextGuard onLost={onContextLost} />
      <CameraRig resetKey={resetKey} reducedMotion={reducedMotion} />
      <Stage />
      <OrchestratorPlatform />
      <group position={[0, 0.38, 0]}>
        <OrchestratorModel reducedMotion={reducedMotion} />
      </group>
      {placements.map(({ agent, position }) => (
        <AgentNode
          key={agent.id}
          agent={agent}
          position={position}
          selected={selectedId === agent.id}
          onSelect={onSelect}
        />
      ))}
      <FlowPaths placements={placements} simulated={simulated} reducedMotion={reducedMotion} />
    </>
  )
}

export default function OrchestratorScene({
  agents,
  selectedId,
  onSelect,
  simulated,
  reducedMotion,
  resetKey,
  onReady,
}: OrchestratorSceneProps) {
  const [contextLost, setContextLost] = useState(false)
  const [webglAvailable] = useState(() => {
    if (typeof document === 'undefined') return false
    try {
      return Boolean(document.createElement('canvas').getContext('webgl2'))
    } catch {
      return false
    }
  })
  const handleCreated = useCallback(() => onReady?.(), [onReady])
  const handleMissed = useCallback(() => onSelect(null), [onSelect])

  // Without WebGL the canvas fallback content is not rendered by browsers, so
  // show the accessible topology view as a sibling instead.
  if (!webglAvailable) {
    return <TopologyFallback agents={agents} selectedId={selectedId} onSelect={onSelect} />
  }

  return (
    <div className="absolute inset-0">
      <SceneErrorBoundary agents={agents} selectedId={selectedId} onSelect={onSelect}>
        <Canvas
          shadows
          dpr={[1, 1.75]}
          camera={{ position: CAMERA_POSITION, fov: 42, near: 0.1, far: 90 }}
          gl={{ antialias: true, powerPreference: 'high-performance', alpha: false }}
          frameloop={reducedMotion ? 'demand' : 'always'}
          onCreated={handleCreated}
          onPointerMissed={handleMissed}
          fallback={<TopologyFallback agents={agents} selectedId={selectedId} onSelect={onSelect} />}
        >
          <color attach="background" args={[SCENE_TOKENS.obsidian]} />
          <fog attach="fog" args={[SCENE_TOKENS.obsidian, 19, 48]} />
          <RobotKitProvider>
            <SceneContents
              agents={agents}
              selectedId={selectedId}
              onSelect={onSelect}
              simulated={simulated}
              reducedMotion={reducedMotion}
              resetKey={resetKey}
              onContextLost={setContextLost}
            />
          </RobotKitProvider>
        </Canvas>
      </SceneErrorBoundary>
      {contextLost && (
        <p className="nx-label pointer-events-none absolute inset-x-0 bottom-3 mx-auto w-fit rounded-control border border-line bg-obsidian/90 px-3 py-1">
          3D paused — graphics context lost. Restoring...
        </p>
      )}
    </div>
  )
}
