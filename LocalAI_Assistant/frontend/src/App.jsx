/**
 * Alicia Desktop AI Companion - Clean Implementation
 * 
 * Controls:
 *   Left-click + Drag  → Move Window
 *   Right-click + Drag → Rotate 3D View
 *   Scroll Wheel       → Zoom In/Out
 */
import { useState, useEffect, useRef, Suspense } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { OrbitControls, Environment, ContactShadows } from '@react-three/drei'
import * as THREE from 'three'
import Avatar3D from './components/Avatar3D'

// NOTE: Window dragging is now handled by the outer container's CSS (`-webkit-app-region: drag`).
// The custom WindowDrag component has been removed.

// ============================================
// MAIN APP COMPONENT
// ============================================
function App() {
  const [aiState, setAiState] = useState({})
  const ws = useRef(null);
  const [showGreeting, setShowGreeting] = useState(true);

  // Trigger Japanese voice greeting on launch
  useEffect(() => {
    if (showGreeting) {
      // Assuming electronAPI has a speak method that uses TTS
      window.electronAPI?.speak?.('こんにちは');
    }
  }, [showGreeting]);

  // WebSocket connection to backend
  useEffect(() => {
    const connect = () => {
      ws.current = new WebSocket('ws://localhost:8000/ws')

      ws.current.onopen = () => console.log('✅ Connected to AI Backend')

      ws.current.onmessage = (e) => {
        try {
          const data = JSON.parse(e.data)
          if (data.type === 'update') {
            setAiState(data.state)
            // Handle voice movement commands
            if (data.state.movement_command) {
              window.electronAPI?.moveWindow?.(data.state.movement_command)
            }
          }
        } catch (err) { }
      }

      ws.current.onclose = () => setTimeout(connect, 3000)
    }

    connect()
    return () => ws.current?.close()
  }, [])

  return (
    <div style={{ width: '100%', height: '100%', background: 'transparent', WebkitAppRegion: 'drag' }}>

      <Canvas
        style={{ WebkitAppRegion: 'no-drag', background: 'transparent' }}
        shadows
        camera={{ position: [0, 0.8, 4], fov: 32 }}
        gl={{ alpha: true, antialias: true, preserveDrawingBuffer: true }}
      >
        {/* ====== LIGHTING FOR ATTRACTIVE 3D LOOK (BALANCED) ====== */}
        <ambientLight intensity={0.5} />

        {/* Key Light - Main illumination */}
        <directionalLight
          position={[5, 8, 5]}
          intensity={1.5}
          castShadow
          shadow-mapSize={[2048, 2048]}
          shadow-camera-near={0.5}
          shadow-camera-far={50}
        />

        {/* Fill Light - Soft from left */}
        <directionalLight position={[-4, 4, 3]} intensity={0.8} color="#e8f0ff" />

        {/* Rim Light - Back edge highlight */}
        <directionalLight position={[0, 3, -4]} intensity={1.2} color="#fff8f0" />

        {/* Accent Lights for color */}
        <pointLight position={[2, 2, 3]} intensity={0.5} color="#ffeebb" />
        <pointLight position={[-2, 2, 3]} intensity={0.4} color="#ddeeff" />

        {/* Environment for reflections */}
        <Environment preset="sunset" />

        {/* ====== 3D MODEL ====== */}
        <Suspense fallback={null}>
          <Avatar3D aiState={aiState} />
        </Suspense>

        {/* Ground shadow for depth */}
        <ContactShadows
          position={[0, -0.01, 0]}
          opacity={0.5}
          scale={10}
          blur={2.5}
          far={4}
        />

        {/* ====== 3D ORBIT CONTROLS ====== */}
        {/* RIGHT-CLICK to rotate, SCROLL to zoom */}
        <OrbitControls
          target={[0, 0.75, 0]}
          enablePan={false}
          enableZoom={true}
          enableRotate={true}
          mouseButtons={{
            LEFT: null,               // Disabled - used for window drag
            MIDDLE: THREE.MOUSE.DOLLY,  // Middle = Zoom
            RIGHT: THREE.MOUSE.ROTATE   // Right = Rotate
          }}
          zoomSpeed={1.2}
          rotateSpeed={0.5}
          minDistance={2}
          maxDistance={7}
          minPolarAngle={0.1}
          maxPolarAngle={Math.PI - 0.1}
        />

        {/* Window drag handler */}

      </Canvas>
    </div>
  )
}

export default App
