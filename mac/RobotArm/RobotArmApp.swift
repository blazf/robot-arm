import SwiftUI
import SceneKit

/// Robot Arm: a 3D twin of the desk arm, and its remote control.
///
/// Two extra ways to start it, for checking it without clicking:
///   RobotArm --snapshot out.png [base shoulder elbow wrist]   draw the arm to a picture and quit
///   RobotArm --window-snapshot out.png                        draw the controls to a picture and quit
///   RobotArm --selftest /dev/port                             talk to a Pico for a few seconds and quit
@main
enum Entry {
    static func main() {
        let args = CommandLine.arguments
        if let i = args.firstIndex(of: "--snapshot"), i + 1 < args.count {
            Checks.snapshot(to: args[i + 1], angles: args[(i + 2)...].compactMap(Double.init))
        } else if let i = args.firstIndex(of: "--window-snapshot"), i + 1 < args.count {
            Checks.windowSnapshot(to: args[i + 1])
        } else if let i = args.firstIndex(of: "--selftest"), i + 1 < args.count {
            Checks.selfTest(port: args[i + 1])
        } else {
            RobotArmApp.main()
        }
    }
}

struct RobotArmApp: App {
    @StateObject private var arm: ArmController
    private let scene: ArmScene

    init() {
        let (info, mesh) = Loaded.model
        scene = ArmScene(info: info, mesh: mesh)
        _arm = StateObject(wrappedValue: ArmController(info: info))
    }

    var body: some Scene {
        WindowGroup("Robot Arm") {
            ContentView(scene: scene)
                .environmentObject(arm)
                .onAppear { arm.start() }
        }
        .defaultSize(width: 1200, height: 760)
    }
}

enum Loaded {
    /// The model is built into the app. If it is missing the app can't do anything useful.
    static let model: (ArmInfo, Data) = {
        do {
            return try ArmInfo.load()
        } catch {
            fatalError("The arm model is missing from the app. Run hardware/arm/arm.py and build again. (\(error))")
        }
    }()
}

enum Checks {
    static func snapshot(to path: String, angles: [Double]) {
        let (info, mesh) = Loaded.model
        let scene = ArmScene(info: info, mesh: mesh)
        scene.apply(angles.count == info.joints.count ? angles : [30, 60, -70, -50])
        if let view = ProcessInfo.processInfo.environment["ARM_VIEW"] { scene.setView(view) }   // 3/4, Side, Front, Top or Rear
        let renderer = SCNRenderer(device: MTLCreateSystemDefaultDevice(), options: nil)
        renderer.scene = scene.scene
        renderer.pointOfView = scene.camera
        let image = renderer.snapshot(atTime: 0, with: CGSize(width: 1200, height: 900), antialiasingMode: .multisampling4X)
        guard let tiff = image.tiffRepresentation, let rep = NSBitmapImageRep(data: tiff),
              let png = rep.representation(using: .png, properties: [:]) else {
            print("could not draw the picture")
            exit(1)
        }
        do {
            try png.write(to: URL(fileURLWithPath: path))
            print("wrote", path)
        } catch {
            print("could not write \(path): \(error)")
            exit(1)
        }
    }

    /// Draw the controls (not the 3D view, which only draws on screen) to a picture, to check the layout.
    static func windowSnapshot(to path: String) {
        let (info, mesh) = Loaded.model
        let arm = ArmController(info: info)
        let view = NSHostingView(rootView: ContentView(scene: ArmScene(info: info, mesh: mesh)).environmentObject(arm))
        let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 1200, height: 760), styleMask: [.titled],
                              backing: .buffered, defer: false)
        window.contentView = view
        view.layoutSubtreeIfNeeded()
        RunLoop.main.run(until: Date().addingTimeInterval(0.5))
        guard let rep = view.bitmapImageRepForCachingDisplay(in: view.bounds) else { exit(1) }
        view.cacheDisplay(in: view.bounds, to: rep)
        try? rep.representation(using: .png, properties: [:])?.write(to: URL(fileURLWithPath: path))
        print("wrote", path)
    }

    /// Connect, look at the limits, calibrate a little, power on, move two joints, relax. Prints what happens.
    static func selfTest(port: String) {
        let (info, _) = Loaded.model
        let arm = ArmController(info: info)
        arm.selectedPort = port
        arm.start()
        arm.connect()
        func show(_ label: String) {
            let a = arm.actual.map { String(format: "%.1f", $0) }.joined(separator: " ")
            let t = arm.target.map { String(format: "%.1f", $0) }.joined(separator: " ")
            let lim = arm.joints.map { "\(Int($0.min))…\(Int($0.max))" }.joined(separator: " ")
            print("\(label): link=\(arm.link) on=\(arm.servosOn) target=[\(t)] actual=[\(a)] limits=[\(lim)] \(arm.message)")
        }
        func showCal(_ label: String) {
            let c = arm.cal.map { String(format: "%+.1f/%d/%.3f", $0.trim, $0.direction, $0.scale) }.joined(separator: " ")
            let lim = arm.joints.map { "\(Int($0.min))…\(Int($0.max))" }.joined(separator: " ")
            print("\(label): cal=[\(c)] limits=[\(lim)] saved=\(arm.calSaved) \(arm.message)")
        }
        let steps: [(Double, () -> Void)] = [
            (1.0, { show("connected"); arm.nudgeTrim(0, by: 1.5); arm.flipDirection(2); arm.setLimits(1, lowest: 20, highest: 170) }),
            (1.05, { showCal("calibrated while off") }),
            (1.1, { arm.setTarget(0, 80); arm.setTarget(1, 60) }),
            (1.5, { show("servos off, target set") }),
            (1.6, { arm.powerOn() }),
            (1.8, { arm.flipDirection(2); arm.nudgeTrim(0, by: 0.5); arm.nudgeScale(3, by: 0.3); arm.saveCal() }),
            (1.95, { showCal("while powered: flip and big scale step refused") }),
            (2.0, { show("powered"); arm.speed = 500; arm.setTarget(0, -30); arm.setTarget(2, 20) }),
            (2.6, { show("moving"); arm.stop() }),
            (3.2, { show("stopped part way") }),
            (3.3, { arm.setTarget(0, -30) }),
            (4.5, { show("arrived"); arm.relax() }),
            (5.0, { show("relaxed"); arm.disconnect(); show("disconnected"); exit(0) }),
        ]
        for (after, action) in steps {
            DispatchQueue.main.asyncAfter(deadline: .now() + after, execute: action)
        }
        RunLoop.main.run(until: Date().addingTimeInterval(7))
        print("the self-test did not finish")
        exit(1)
    }
}
