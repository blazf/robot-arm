import AppKit
import SceneKit

/// The 3D picture of the arm. Each section hangs on the one before it at its joint,
/// so turning one joint carries everything further out along with it.
final class ArmScene {
    let scene = SCNScene()
    let camera = SCNNode()
    static let lookAt = SCNVector3(40, 95, 0)

    private var jointNodes: [SCNNode] = []
    private var axes: [SIMD3<Float>] = []

    init(info: ArmInfo, mesh: Data) {
        // The model is in millimetres with z up; SceneKit has y up. One turn of the whole model fixes that.
        let model = SCNNode()
        model.eulerAngles.x = -.pi / 2
        scene.rootNode.addChildNode(model)

        var sections: [String: SCNNode] = [:]
        var parent = model
        var before = SIMD3<Float>(0, 0, 0)
        for group in info.groups {
            let pivot = ArmScene.vector(info.pivots[group])
            let node = SCNNode()
            node.simdPosition = pivot - before
            parent.addChildNode(node)
            sections[group] = node
            parent = node
            before = pivot
        }
        for joint in info.joints {
            jointNodes.append(sections[joint.group] ?? SCNNode())
            axes.append(ArmScene.vector(joint.axis))
        }
        for part in info.parts {
            guard let section = sections[part.group] else { continue }
            let node = SCNNode(geometry: ArmScene.geometry(part, mesh))
            node.simdPosition = -ArmScene.vector(info.pivots[part.group])
            node.castsShadow = part.kind != "space"
            section.addChildNode(node)
        }
        scene.background.contents = NSColor(white: 0.93, alpha: 1)
        addFloor()
        addLights()

        let cam = SCNCamera()
        cam.zNear = 10
        cam.zFar = 8000
        cam.fieldOfView = 30
        camera.camera = cam
        scene.rootNode.addChildNode(camera)
        setView("3/4")
    }

    /// Turn every joint to its angle (degrees).
    func apply(_ angles: [Double]) {
        for (i, node) in jointNodes.enumerated() where i < angles.count {
            let a = axes[i]
            node.simdRotation = SIMD4<Float>(a.x, a.y, a.z, Float(angles[i] * .pi / 180))
        }
    }

    static let views = ["3/4", "Side", "Front", "Top", "Rear"]

    func setView(_ name: String) {
        let direction: SIMD3<Float>
        switch name {
        case "Side": direction = SIMD3(0, 0.08, 1)
        case "Front": direction = SIMD3(1, 0.12, 0)
        case "Top": direction = SIMD3(0.001, 1, 0)
        case "Rear": direction = SIMD3(-0.9, 0.5, 0.7)
        default: direction = SIMD3(0.8, 0.5, 0.9)
        }
        let target = SIMD3<Float>(ArmScene.lookAt)
        camera.simdPosition = target + simd_normalize(direction) * 760
        camera.simdLook(at: target, up: SIMD3(0, 1, 0), localFront: SIMD3(0, 0, -1))
    }

    // MARK: - Building

    private static func vector(_ v: [Float]?) -> SIMD3<Float> {
        guard let v, v.count == 3 else { return SIMD3(0, 0, 0) }
        return SIMD3(v[0], v[1], v[2])
    }

    /// arm.bin holds, for every triangle corner, x y z and then the direction the face points: 6 floats.
    private static func geometry(_ part: ArmInfo.Part, _ mesh: Data) -> SCNGeometry {
        let stride = 24
        let slice = mesh.subdata(in: part.offset..<(part.offset + part.vertices * stride))
        let positions = SCNGeometrySource(data: slice, semantic: .vertex, vectorCount: part.vertices,
                                          usesFloatComponents: true, componentsPerVector: 3, bytesPerComponent: 4,
                                          dataOffset: 0, dataStride: stride)
        let normals = SCNGeometrySource(data: slice, semantic: .normal, vectorCount: part.vertices,
                                        usesFloatComponents: true, componentsPerVector: 3, bytesPerComponent: 4,
                                        dataOffset: 12, dataStride: stride)
        let element = SCNGeometryElement(indices: (0..<Int32(part.vertices)).map { $0 }, primitiveType: .triangles)
        let geometry = SCNGeometry(sources: [positions, normals], elements: [element])

        let material = SCNMaterial()
        material.lightingModel = .blinn
        let c = part.colour
        material.diffuse.contents = NSColor(srgbRed: c[0], green: c[1], blue: c[2], alpha: 1)
        switch part.kind {
        case "metal":
            material.specular.contents = NSColor(white: 0.9, alpha: 1)
            material.shininess = 0.6
        case "space":
            material.transparency = 0.45
            material.specular.contents = NSColor.black
        default:
            material.specular.contents = NSColor(white: 0.18, alpha: 1)
            material.shininess = 0.15
        }
        geometry.materials = [material]
        return geometry
    }

    private func addFloor() {
        // A table top with a square every centimetre.
        let size = 32
        let image = NSImage(size: NSSize(width: size, height: size), flipped: false) { rect in
            NSColor(white: 0.97, alpha: 1).setFill()
            rect.fill()
            NSColor(white: 0.62, alpha: 1).setStroke()
            let path = NSBezierPath(rect: rect)
            path.lineWidth = 2
            path.stroke()
            return true
        }
        let plane = SCNPlane(width: 1600, height: 1600)
        let material = SCNMaterial()
        material.lightingModel = .lambert
        material.diffuse.contents = image
        material.diffuse.wrapS = .repeat
        material.diffuse.wrapT = .repeat
        material.diffuse.contentsTransform = SCNMatrix4MakeScale(160, 160, 1)
        material.diffuse.mipFilter = .linear
        plane.materials = [material]
        let floor = SCNNode(geometry: plane)
        floor.eulerAngles.x = -.pi / 2
        floor.position = SCNVector3(0, -0.3, 0)
        floor.castsShadow = false
        scene.rootNode.addChildNode(floor)
    }

    private func addLights() {
        let ambient = SCNNode()
        ambient.light = SCNLight()
        ambient.light?.type = .ambient
        ambient.light?.intensity = 380
        scene.rootNode.addChildNode(ambient)

        let sun = SCNNode()
        let light = SCNLight()
        light.type = .directional
        light.intensity = 620
        light.castsShadow = true
        light.shadowColor = NSColor(white: 0, alpha: 0.28)
        light.shadowRadius = 4
        light.shadowMapSize = CGSize(width: 2048, height: 2048)
        light.automaticallyAdjustsShadowProjection = true
        light.zNear = 10
        light.zFar = 3000
        sun.light = light
        sun.position = SCNVector3(250, 700, 350)
        sun.look(at: SCNVector3(60, 60, 0))
        scene.rootNode.addChildNode(sun)

        let fill = SCNNode()
        fill.light = SCNLight()
        fill.light?.type = .directional
        fill.light?.intensity = 220
        fill.position = SCNVector3(-400, 300, -300)
        fill.look(at: SCNVector3(0, 60, 0))
        scene.rootNode.addChildNode(fill)
    }
}
