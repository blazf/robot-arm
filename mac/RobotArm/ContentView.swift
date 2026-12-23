import SwiftUI
import SceneKit

struct ContentView: View {
    @EnvironmentObject var arm: ArmController
    let scene: ArmScene

    @State private var askPowerOn = false
    @State private var askRelax = false
    /// "move" or "calibrate". ARM_PAGE=calibrate starts on the second one (for the layout check).
    @State private var page = ProcessInfo.processInfo.environment["ARM_PAGE"] == "calibrate" ? "calibrate" : "move"

    var body: some View {
        HStack(spacing: 0) {
            sidebar
                .frame(width: 300)
                .background(.regularMaterial)
            Divider()
            ZStack(alignment: .topLeading) {
                ArmSceneView(scene: scene, angles: arm.actual, smooth: arm.link == .connected)
                HStack(spacing: 6) {
                    ForEach(ArmScene.views, id: \.self) { name in
                        Button(name) { scene.setView(name) }
                    }
                }
                .padding(10)
            }
        }
        .frame(minWidth: 900, minHeight: 600)
        .confirmationDialog("Power the servos?", isPresented: $askPowerOn) {
            Button("Power on") { arm.powerOn() }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("Every connected servo will jump, at full speed, to the pose shown. Check that the arm is clear and nobody's fingers are near it.")
        }
        .confirmationDialog("Relax the servos?", isPresented: $askRelax) {
            Button("Relax", role: .destructive) { arm.relax() }
            Button("Cancel", role: .cancel) {}
        } message: {
            Text("The servos stop holding and the arm drops. Hold it, or park it in a resting pose first.")
        }
    }

    private var sidebar: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                Button { arm.stop() } label: {
                    VStack(spacing: 2) {
                        Text("STOP").font(.title2.bold())
                        Text("or press the space bar").font(.caption)
                    }
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 10)
                    .foregroundStyle(.white)
                    .background(Color(red: 0.82, green: 0.12, blue: 0.10), in: RoundedRectangle(cornerRadius: 10))
                    .contentShape(RoundedRectangle(cornerRadius: 10))
                }
                .buttonStyle(.plain)                // always red, also when the window is in the background
                .keyboardShortcut(.space, modifiers: [])
                .help("Halts every joint where it is. The servos keep holding.")
                connection
                Picker("Page", selection: $page) {
                    Text("Move").tag("move")
                    Text("Calibrate").tag("calibrate")
                }
                .pickerStyle(.segmented)
                .labelsHidden()
                if page == "calibrate" {
                    CalibrateView()
                } else {
                    movePage
                }
                if !arm.message.isEmpty {
                    Text(arm.message)
                        .font(.callout)
                        .foregroundStyle(.secondary)
                        .fixedSize(horizontal: false, vertical: true)
                }
            }
            .padding(16)
        }
    }

    @ViewBuilder private var movePage: some View {
        jointSliders
        Divider()
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Text("Speed").font(.headline)
                Spacer()
                Text("\(Int(arm.speed))° a second").foregroundStyle(.secondary).monospacedDigit()
            }
            Slider(value: $arm.speed, in: 10...ArmController.maxSpeed, step: 5)
        }
        Divider()
        VStack(alignment: .leading, spacing: 8) {
            Text("Poses").font(.headline)
            LazyVGrid(columns: [GridItem(.adaptive(minimum: 120), spacing: 6)], alignment: .leading, spacing: 6) {
                ForEach(arm.poses, id: \.name) { pose in
                    Button { arm.go(to: pose) } label: {
                        Text(pose.name).frame(maxWidth: .infinity)
                    }
                }
            }
        }
    }

    private var connection: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 6) {
                Circle().fill(statusColour).frame(width: 10, height: 10)
                Text(statusText).font(.headline)
            }
            Text(statusDetail)
                .font(.callout)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)

            if arm.link == .connected {
                HStack {
                    if arm.servosOn {
                        Button("Relax servos…") { askRelax = true }
                    } else {
                        Button("Power servos…") { askPowerOn = true }
                            .buttonStyle(.borderedProminent)
                    }
                    Spacer()
                    Button("Disconnect") { arm.disconnect() }
                }
            } else {
                HStack {
                    Picker("Port", selection: $arm.selectedPort) {
                        if arm.ports.isEmpty { Text("No Pico found").tag("") }
                        ForEach(arm.ports, id: \.self) { p in
                            Text(p.replacingOccurrences(of: "/dev/", with: "")).tag(p)
                        }
                    }
                    .labelsHidden()
                    Button("Connect") { arm.connect() }
                        .disabled(arm.selectedPort.isEmpty || arm.link == .connecting)
                }
            }
        }
    }

    private var statusColour: Color {
        switch arm.link {
        case .practice: return .gray
        case .connecting: return .yellow
        case .connected: return arm.servosOn ? .green : .orange
        }
    }

    private var statusText: String {
        switch arm.link {
        case .practice: return "Practice"
        case .connecting: return "Connecting…"
        case .connected: return arm.servosOn ? "Connected, servos holding" : "Connected, servos off"
        }
    }

    private var statusDetail: String {
        switch arm.link {
        case .practice:
            return "No Pico connected. Only the picture moves."
        case .connecting:
            return "Waiting for the Pico to answer."
        case .connected:
            return arm.servosOn
                ? "The picture shows where the Pico is telling the servos to be."
                : "Nothing moves yet. The picture shows where the servos will go when they get power."
        }
    }

    private var jointSliders: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Joints").font(.headline)
            ForEach(arm.joints) { joint in
                VStack(alignment: .leading, spacing: 2) {
                    HStack(spacing: 6) {
                        Circle()
                            .fill(Color(red: joint.colour[0], green: joint.colour[1], blue: joint.colour[2]))
                            .frame(width: 10, height: 10)
                        Text(joint.name)
                        Spacer()
                        Text("\(Int(arm.target[joint.id].rounded()))°")
                            .monospacedDigit()
                        Text("now \(Int(arm.actual[joint.id].rounded()))°")
                            .monospacedDigit()
                            .foregroundStyle(.secondary)
                            .frame(width: 70, alignment: .trailing)
                    }
                    Slider(value: Binding(get: { arm.target[joint.id] },
                                          set: { arm.setTarget(joint.id, $0) }),
                           in: joint.min...max(joint.max, joint.min + 1))
                    HStack {
                        Text("\(Int(joint.min))°")
                        Spacer()
                        Text("\(Int(joint.max))°")
                    }
                    .font(.caption)
                    .foregroundStyle(.tertiary)
                }
            }
        }
    }
}

/// The 3D view. Drag to turn it, scroll or pinch to zoom.
struct ArmSceneView: NSViewRepresentable {
    let scene: ArmScene
    let angles: [Double]
    let smooth: Bool

    func makeNSView(context: Context) -> SCNView {
        let view = SCNView()
        view.scene = scene.scene
        view.pointOfView = scene.camera
        view.backgroundColor = NSColor(white: 0.95, alpha: 1)
        view.antialiasingMode = .multisampling4X
        view.allowsCameraControl = true
        view.defaultCameraController.interactionMode = .orbitTurntable
        view.defaultCameraController.target = ArmScene.lookAt
        view.defaultCameraController.maximumVerticalAngle = 89
        view.defaultCameraController.minimumVerticalAngle = 2
        scene.apply(angles)
        return view
    }

    func updateNSView(_ view: SCNView, context: Context) {
        // Reports from the Pico come 20 times a second: glide between them.
        SCNTransaction.begin()
        SCNTransaction.animationDuration = smooth ? 0.06 : 0
        scene.apply(angles)
        SCNTransaction.commit()
    }
}
