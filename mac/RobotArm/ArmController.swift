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

    /// One joint's calibration, as the Pico holds it (firmware/main.py explains each value).
    struct Cal: Equatable {
        var trim = 0.0          // degrees added at the servo, to put its middle exactly right
        var direction = 1       // 1 or -1
        var scale = 1.0         // 1.0 if the servo's degrees are true
    }

    @Published var joints: [Joint]
    @Published var cal: [Cal]
    /// False after a change, until the Pico says it has saved it.
    @Published var calSaved = true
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
        cal = info.joints.map { _ in Cal() }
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

    // MARK: - Calibration

    /// The same bounds as TRIM_MAX, SCALE_MIN and SCALE_MAX in firmware/main.py.
    static let trimMax = 20.0
    static let scaleRange = 0.8...1.2

    var canCalibrate: Bool { link == .connected }

    func nudgeTrim(_ i: Int, by step: Double) {
        guard cal.indices.contains(i) else { return }
        var c = cal[i]
        c.trim = Swift.min(Self.trimMax, Swift.max(-Self.trimMax, c.trim + step))
        sendCal(i, c, joints[i].min, joints[i].max)
    }

    /// Only while the servos are off: a powered servo would swing to the mirrored side.
    func flipDirection(_ i: Int) {
        guard cal.indices.contains(i), !servosOn else { return }
        var c = cal[i]
        c.direction = -c.direction
        sendCal(i, c, joints[i].min, joints[i].max)
    }

    func nudgeScale(_ i: Int, by step: Double) {
        guard cal.indices.contains(i) else { return }
        var c = cal[i]
        c.scale = Swift.min(Self.scaleRange.upperBound, Swift.max(Self.scaleRange.lowerBound, c.scale + step))
        sendCal(i, c, joints[i].min, joints[i].max)
    }

    /// The joint was told to turn `asked` degrees from its middle and really turned `measured`.
    /// Returns the scale that would make them agree, or nil if the numbers make no sense.
    func scaleFix(_ i: Int, asked: Double, measured: Double) -> Double? {
        guard cal.indices.contains(i), abs(asked) >= 10, abs(measured) >= 5 else { return nil }
        let s = cal[i].scale * abs(asked) / abs(measured)
        return Self.scaleRange.contains(s) ? s : nil
    }

    func setLimits(_ i: Int, lowest: Double, highest: Double) {
        guard cal.indices.contains(i) else { return }
        let lo = Swift.max(joints[i].modelMin, lowest)      // never wider than the 3D model allows
        let hi = Swift.min(joints[i].modelMax, highest)
        guard hi - lo >= 1 else { return }
        sendCal(i, cal[i], lo, hi)
    }

    func saveCal() {
        guard canCalibrate else { return }
        port.send("SAVE")
    }

    private func sendCal(_ i: Int, _ c: Cal, _ lo: Double, _ hi: Double) {
        guard canCalibrate else { return }
        if message.hasPrefix("The Pico") { message = "" }
        port.send(String(format: "C %d %.1f %d %.3f %.1f %.1f", i, c.trim, c.direction, c.scale, lo, hi))
        calSaved = false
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
                calSaved = true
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
        case "C":
            // C <number> <trim> <direction> <scale> <lowest> <highest>
            if parts.count == 7, let i = Int(parts[1]), cal.indices.contains(i), let t = Double(parts[2]),
               let d = Int(parts[3]), let sc = Double(parts[4]), let lo = Double(parts[5]), let hi = Double(parts[6]) {
                cal[i] = Cal(trim: t, direction: d, scale: sc)
                joints[i].min = lo
                joints[i].max = hi
                target[i] = Swift.min(hi, Swift.max(lo, target[i]))
            }
        case "SAVED":
            calSaved = true
        case "ERR":
            let what = parts.dropFirst().joined(separator: " ")
            if what.hasPrefix("C ") {
                message = "The Pico refused that change. While the servos have power it only takes small steps, and no change of direction."
            } else if what == "SAVE" {
                message = "The Pico could not save the calibration."
            } else {
                message = "The Pico didn't understand: " + what
            }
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
            cal[i] = Cal()
        }
        calSaved = true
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
