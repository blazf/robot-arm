import Foundation
import Combine

/// Knows where the joints should go and where they are, and talks to the Pico.
///
/// With no Pico connected it moves the twin by itself, the way the Pico would ("Practice").
/// With a Pico connected the twin shows what the Pico reports. A hobby servo can't tell
/// anyone where it really is, so "where it is" means: where the Pico is telling it to be.
final class ArmController: ObservableObject {
    enum Link: Equatable {
        case practice           // no Pico: the app moves the twin itself
        case connecting
        case connected
    }

    struct Joint: Identifiable {
        let id: Int
        let name: String
        let colour: [Double]
        let home: Double
        let modelMin: Double    // what the 3D model allows
        let modelMax: Double
        var min: Double         // what is allowed right now (the Pico's limits when connected)
        var max: Double
    }

    @Published var joints: [Joint]
    @Published var target: [Double]
    @Published var actual: [Double]
    @Published var link: Link = .practice
    @Published var servosOn = false
    @Published var speed = 40.0 { didSet { speedDirty = true } }
    /// The same cap as MAX_SPEED in firmware/main.py.
    static let maxSpeed = 60.0
    @Published var ports: [String] = []
    @Published var selectedPort = ""
    @Published var message = ""

    let poses: [ArmInfo.Pose]

    private let port = SerialPort()
    private var motions: [Motion]
    private var timer: Timer?
    private var lastTick = Date()
    private var targetDirty = false
    private var speedDirty = false
    private var sinceSend = 0.0
    private var sincePortScan = 10.0
    private var waitingForPico = 0.0
    private var adoptNextReport = false

    init(info: ArmInfo) {
        joints = info.joints.enumerated().map { i, j in
            Joint(id: i, name: j.name, colour: j.colour, home: j.home,
                  modelMin: j.min, modelMax: j.max, min: j.min, max: j.max)
        }
        let home = info.joints.map(\.home)
        target = home
        actual = home
        motions = home.map { Motion(pos: $0) }
        poses = info.poses

        port.onLine = { [weak self] in self?.handle(line: $0) }
        port.onClose = { [weak self] in self?.lost() }
    }

    func start() {
        guard timer == nil else { return }
        lastTick = Date()
        let t = Timer(timeInterval: 1.0 / 60, repeats: true) { [weak self] _ in self?.tick() }
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    // MARK: - What the person asks for

    func setTarget(_ index: Int, _ angle: Double) {
        guard joints.indices.contains(index) else { return }
        target[index] = Swift.min(joints[index].max, Swift.max(joints[index].min, angle))
        targetDirty = true
        if message == "Stopped." { message = "" }
    }

    func go(to pose: ArmInfo.Pose) {
        for (i, a) in pose.angles.enumerated() { setTarget(i, a) }
    }

    /// Halt every joint where it is. The servos keep holding; nothing drops.
    func stop() {
        target = actual
        targetDirty = false
        for i in motions.indices { motions[i] = Motion(pos: actual[i]) }
        if link == .connected {
            port.send("STOP")
            adoptNextReport = true          // take the exact spot the Pico stopped at
        }
        message = "Stopped."
    }

    func connect() {
        guard !selectedPort.isEmpty else { return }
        do {
            try port.open(path: selectedPort)
            link = .connecting
            waitingForPico = 0
            message = "Asking the Pico…"
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) { [weak self] in self?.port.send("P") }
        } catch {
            message = "Can't open \(selectedPort): \(error.localizedDescription)"
        }
    }

    func disconnect() {
        port.close()
        endConnection(note: servosOn ? "Disconnected. The servos keep holding their position." : "Disconnected.")
    }

    /// Start the pulses. The servos jump to the pose shown, so the app asks first (ContentView).
    func powerOn() {
        guard link == .connected else { return }
        port.send(jLine())
        port.send("ON")
    }

    /// Stop the pulses. The servos stop holding and the arm drops.
    func relax() {
        guard link == .connected else { return }
        port.send("OFF")
    }

    // MARK: - The Pico

    private func jLine() -> String {
        "J " + target.map { String(format: "%.1f", $0) }.joined(separator: " ")
    }

    private func handle(line: String) {
        let parts = line.split(separator: " ").map(String.init)
        guard let first = parts.first else { return }
        switch first {
        case "PONG", "ARM":
            if link == .connecting {
                link = .connected
                adoptNextReport = true
                speedDirty = true
                message = ""
                port.send("?")
            }
        case "L":
            // L <number> <name> <lowest> <highest>
            if parts.count == 5, let i = Int(parts[1]), joints.indices.contains(i),
               let lo = Double(parts[3]), let hi = Double(parts[4]) {
                joints[i].min = lo
                joints[i].max = hi
            }
        case "A":
            // A <on> <angle> <angle> …
            guard parts.count == 2 + joints.count else { return }
            let angles = parts.dropFirst(2).compactMap(Double.init)
            guard angles.count == joints.count else { return }
            servosOn = parts[1] == "1"
            actual = angles
            if adoptNextReport {            // just connected: take over the Pico's pose, so nothing moves
                adoptNextReport = false
                target = angles
                targetDirty = false
            } else if !servosOn && !targetDirty {
                target = angles             // the Pico clipped a target to its limits
            }
        case "ERR":
            message = "The Pico didn't understand: " + parts.dropFirst().joined(separator: " ")
        default:
            break
        }
    }

    private func lost() {
        endConnection(note: "The connection to the Pico was lost. If the servos have power, they keep holding.")
    }

    private func endConnection(note: String) {
        link = .practice
        servosOn = false
        message = note
        motions = actual.map { Motion(pos: $0) }
        target = actual
        for i in joints.indices {
            joints[i].min = joints[i].modelMin
            joints[i].max = joints[i].modelMax
        }
    }

    // MARK: - 60 times a second

    private func tick() {
        let now = Date()
        let dt = Swift.min(now.timeIntervalSince(lastTick), 0.1)
        lastTick = now

        sincePortScan += dt
        if sincePortScan > 1.5 {
            sincePortScan = 0
            let found = SerialPort.candidates()
            if found != ports { ports = found }
            if !ports.contains(selectedPort) { selectedPort = ports.first ?? "" }
        }

        switch link {
        case .practice:
            var next = actual
            var changed = false
            for i in motions.indices {
                if motions[i].step(to: target[i], speed: speed, dt: dt) { changed = true }
                next[i] = motions[i].pos
            }
            if changed || next != actual { actual = next }
        case .connecting:
            waitingForPico += dt
            if waitingForPico > 1.2 && waitingForPico - dt <= 1.2 { port.send("P") }
            if waitingForPico > 3 {
                port.close()
                endConnection(note: "The Pico didn't answer. Is the arm program (firmware/main.py) on it?")
            }
        case .connected:
            sinceSend += dt
            if sinceSend >= 1.0 / 30 {      // at most 30 lines a second
                if speedDirty {
                    speedDirty = false
                    port.send(String(format: "V %.0f", speed))
                    sinceSend = 0
                }
                if targetDirty {
                    targetDirty = false
                    port.send(jLine())
                    sinceSend = 0
                }
            }
        }
    }
}
