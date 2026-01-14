/**
 * Avatar3D Component - Clean Implementation
 * Loads VRM model with animations, expressions, and proper 3D rendering
 */
import React, { useEffect, useState, useRef } from 'react'
import { useLoader, useFrame } from '@react-three/fiber'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader'
import { VRMLoaderPlugin, VRMUtils } from '@pixiv/three-vrm'

export default function Avatar3D({ aiState }) {
    const [vrm, setVrm] = useState(null)
    const animationRef = useRef({ name: 'idle', time: 0 })

    // Load VRM model
    const gltf = useLoader(GLTFLoader, '/model.vrm', (loader) => {
        loader.register((parser) => new VRMLoaderPlugin(parser))
    })

    // Initialize VRM
    useEffect(() => {
        if (!gltf?.userData?.vrm) return

        const vrmInstance = gltf.userData.vrm
        VRMUtils.removeUnnecessaryVertices(gltf.scene)
        VRMUtils.removeUnnecessaryJoints(gltf.scene)

        // Face forward
        vrmInstance.scene.rotation.y = Math.PI

        // Enable shadows on all meshes and adjust skin tone
        vrmInstance.scene.traverse((obj) => {
            if (obj.isMesh) {
                obj.castShadow = true
                obj.receiveShadow = true

                // Safe Material Handling
                const materials = Array.isArray(obj.material) ? obj.material : [obj.material]

                materials.forEach(mat => {
                    if (!mat || !mat.name) return

                    const matName = mat.name.toLowerCase()
                    // Check for skin-related materials
                    if (matName.includes('skin') || matName.includes('face') || matName.includes('body')) {
                        try {
                            // Only modify if color property exists (Standard/Physical materials)
                            if (mat.color && mat.color.setHex) {
                                // Slightly warm it, don't override completely if texture exists
                                // mat.color.setHex(0xFFE0C4) // risky if texture defines color

                                // Safer approach: just minor properties
                                mat.roughness = 0.5
                                mat.metalness = 0.1
                            }
                        } catch (e) {
                            console.warn("Could not modify material:", mat.name)
                        }
                    }
                })
            }
        })

        // ... rest of init code ...

        // Relax T-Pose arms
        try {
            const deg = (a) => a * (Math.PI / 180)
            const lArm = vrmInstance.humanoid.getNormalizedBoneNode('leftUpperArm')
            const rArm = vrmInstance.humanoid.getNormalizedBoneNode('rightUpperArm')
            if (lArm) lArm.rotation.z = deg(65)
            if (rArm) rArm.rotation.z = deg(-65)

            // Modify body proportions for "bold" style (User request)
            const human = vrmInstance.humanoid
            const hips = human.getNormalizedBoneNode('hips')
            const chest = human.getNormalizedBoneNode('upperChest') || human.getNormalizedBoneNode('chest')

            // Wider hips (Bold/Curvy)
            if (hips) {
                hips.scale.x = 1.3
                hips.scale.z = 1.1
            }

            // Significantly bigger chest
            if (chest) {
                const s = 1.8 // 80% bigger
                chest.scale.set(s, s, s)

                // Inverse scale children to prevent "giant head/arms" effect
                chest.children.forEach(child => {
                    if (child.isBone || child.isObject3D) {
                        child.scale.set(1 / s, 1 / s, 1 / s)
                    }
                })
            }
        } catch (e) { }

        setVrm(vrmInstance)
        console.log('✅ VRM Model Loaded')
    }, [gltf])

    // Handle animation commands from AI
    useEffect(() => {
        if (aiState?.animation_command) {
            animationRef.current = { name: aiState.animation_command, time: 0 }
        }
    }, [aiState?.animation_command])

    // Handle emotions from AI response
    useEffect(() => {
        if (!vrm || !aiState?.last_ai_response) return

        const text = aiState.last_ai_response.toLowerCase()
        let emotion = 'neutral'
        if (text.includes('[happy]') || text.includes('[blush]')) emotion = 'happy'
        else if (text.includes('[sad]')) emotion = 'sad'
        else if (text.includes('[angry]')) emotion = 'angry'

        try {
            vrm.expressionManager?.setValue('neutral', emotion === 'neutral' ? 0.5 : 0)
            vrm.expressionManager?.setValue('happy', emotion === 'happy' ? 1 : 0)
            vrm.expressionManager?.setValue('sad', emotion === 'sad' ? 1 : 0)
            vrm.expressionManager?.setValue('angry', emotion === 'angry' ? 1 : 0)
        } catch (e) { }
    }, [vrm, aiState?.last_ai_response])

    // Animation loop
    useFrame((state, delta) => {
        if (!vrm) return

        vrm.update(delta)
        // Reset bones for procedural animation
        // Note: In a real engine we'd blend, but here we just overwrite for simplicity on each frame 
        // if we are not using an AnimationMixer.
        // Actually VRMUtils might help but manual rotation is fine for simple stuff.

        const t = state.clock.elapsedTime
        animationRef.current.time += delta

        // Blinking
        vrm.expressionManager?.setValue('blink', Math.sin(t * 1.5) > 0.98 ? 1 : 0)

        // Lip sync when speaking
        if (aiState?.is_speaking) {
            vrm.expressionManager?.setValue('aa', (Math.sin(t * 20) + 1) * 0.25)
        } else {
            vrm.expressionManager?.setValue('aa', 0)
        }

        // Get bones
        const bones = {
            hips: vrm.humanoid?.getNormalizedBoneNode('hips'),
            spine: vrm.humanoid?.getNormalizedBoneNode('spine'),
            neck: vrm.humanoid?.getNormalizedBoneNode('neck'),
            leftArm: vrm.humanoid?.getNormalizedBoneNode('leftUpperArm'),
            rightArm: vrm.humanoid?.getNormalizedBoneNode('rightUpperArm'),
            leftLeg: vrm.humanoid?.getNormalizedBoneNode('leftUpperLeg'),
            rightLeg: vrm.humanoid?.getNormalizedBoneNode('rightUpperLeg'),
            rightLowerArm: vrm.humanoid?.getNormalizedBoneNode('rightLowerArm'),
        }

        const anim = animationRef.current

        // Animations
        switch (anim.name) {
            case 'wave_back':
                // Natural Waving: Raise arm, bend elbow, rotate forearm
                const waveSpeed = 8

                if (bones.rightArm) {
                    bones.rightArm.rotation.z = Math.PI * 0.7  // Lift to side (a bit more than 90 deg)
                    bones.rightArm.rotation.x = 0.3            // Slight forward angle
                }

                if (bones.rightLowerArm) {
                    // Bend up 90 degrees
                    bones.rightLowerArm.rotation.z = Math.PI * 0.6

                    // The Wave: Rotate around the Y/X axis of the forearm (depending on bone orientation)
                    // For VRM standard: Z is flexion, X is twist? 
                    // Let's try rocking the Z slightly and X twist for "palm wave"
                    // Or actually, simple Z oscillation usually looks like a wave if elbow is bent

                    // Let's ADD to the bend to make it wave in/out or up/down relative to head
                    bones.rightLowerArm.rotation.x = Math.sin(t * waveSpeed) * 0.5
                }

                if (bones.neck) {
                    bones.neck.rotation.y = Math.sin(t * 3) * 0.1 // Look side to side slightly
                    bones.neck.rotation.z = Math.sin(t * 2) * 0.05 // Head tilt
                }
                break

            case 'dance':
                if (bones.hips) {
                    bones.hips.rotation.y = Math.sin(t * 3) * 0.2
                    bones.hips.position.y = Math.abs(Math.sin(t * 4)) * 0.08
                }
                if (bones.leftArm) bones.leftArm.rotation.z = Math.sin(t * 3) * 0.4 + 0.8
                if (bones.rightArm) bones.rightArm.rotation.z = Math.sin(t * 3 + Math.PI) * 0.4 - 0.8
                if (bones.neck) bones.neck.rotation.y = Math.sin(t * 2) * 0.15
                break

            case 'walk':
                if (bones.leftLeg) bones.leftLeg.rotation.x = Math.sin(t * 5) * 0.4
                if (bones.rightLeg) bones.rightLeg.rotation.x = Math.sin(t * 5 + Math.PI) * 0.4
                if (bones.leftArm) bones.leftArm.rotation.x = Math.sin(t * 5 + Math.PI) * 0.2
                if (bones.rightArm) bones.rightArm.rotation.x = Math.sin(t * 5) * 0.2
                if (bones.hips) bones.hips.position.y = Math.abs(Math.sin(t * 5)) * 0.02
                break

            case 'sit':
                if (bones.hips) {
                    bones.hips.position.y = -0.35
                    bones.hips.rotation.x = 0.3
                }
                if (bones.leftLeg) bones.leftLeg.rotation.x = 1.4
                if (bones.rightLeg) bones.rightLeg.rotation.x = 1.4
                if (bones.spine) bones.spine.rotation.x = -0.15
                break

            case 'idle':
            default:
                // Breathing
                const breath = Math.sin(t * 0.8) * 0.02
                if (bones.spine) bones.spine.rotation.x = breath
                if (bones.neck) bones.neck.rotation.x = breath * 0.5
                if (bones.hips) bones.hips.position.y = 0
                break
        }
    })

    if (!gltf) return null
    return <primitive object={gltf.scene} />
}
