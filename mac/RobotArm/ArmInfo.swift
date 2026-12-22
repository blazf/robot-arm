import Foundation

/// What hardware/arm/arm.py wrote about the model (Resources/arm.json).
struct ArmInfo: Decodable {
    struct Joint: Decodable {
        let name: String
        let group: String           // the section of the arm this joint turns
        let axis: [Float]           // the line it turns around
        let min: Double
        let max: Double
        let home: Double            // the angle with the servo in its middle
        let colour: [Double]
    }
    struct Part: Decodable {
        let name: String
        let group: String
        let kind: String            // print, servo, metal, or space (room kept for a part)
        let colour: [Double]
        let offset: Int             // where its triangles start in arm.bin
        let vertices: Int
    }
    struct Pose: Decodable {
        let name: String
        let angles: [Double]
    }

    let groups: [String]
    let pivots: [String: [Float]]
    let joints: [Joint]
    let parts: [Part]
    let poses: [Pose]

    static func load() throws -> (ArmInfo, Data) {
        guard let json = Bundle.main.url(forResource: "arm", withExtension: "json"),
              let bin = Bundle.main.url(forResource: "arm", withExtension: "bin") else {
            throw CocoaError(.fileNoSuchFile)
        }
        let info = try JSONDecoder().decode(ArmInfo.self, from: Data(contentsOf: json))
        return (info, try Data(contentsOf: bin))
    }
}

/// One joint's movement: speed up, cruise, slow down in time. The same rule as in firmware/main.py,
/// so the app moves the twin the way the Pico moves the servos when no Pico is connected.
struct Motion {
    var pos: Double
    var vel = 0.0

    static let accel = 240.0

    /// Returns true while it is still moving.
    mutating func step(to target: Double, speed: Double, dt: Double) -> Bool {
        let d = target - pos
        let dist = abs(d)
        if dist < 0.01 && abs(vel) < 1 {
            pos = target
            vel = 0
            return false
        }
        let want = min(speed, (2 * Motion.accel * dist).squareRoot()) * (d > 0 ? 1 : -1)
        vel += max(-Motion.accel * dt, min(Motion.accel * dt, want - vel))
        let s = vel * dt
        if abs(s) >= dist && s * d > 0 {
            pos = target
            vel = 0
        } else {
            pos += s
        }
        return true
    }
}
