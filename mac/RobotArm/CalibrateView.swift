import SwiftUI

/// The Calibrate page: make the model's degrees and the real arm agree, one joint at a time.
///
/// Four steps per joint, in this order: middle (trim), direction, scale, limits.
/// Every change goes to the Pico at once; "Save on the Pico" makes it survive unplugging.
struct CalibrateView: View {
    @EnvironmentObject var arm: ArmController
    @State private var joint = 0
    @State private var measured = ""

    /// How far from the middle the scale check sends the joint.
    private static let checkAngle = 45.0

    private var j: ArmController.Joint { arm.joints[joint] }
    private var c: ArmController.Cal { arm.cal[joint] }

    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            if !arm.canCalibrate {
                Text("Connect the Pico to calibrate. The numbers live on the Pico, so there is nothing to set in Practice.")
                    .font(.callout)
                    .foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
            }
            Picker("Joint", selection: $joint) {
                ForEach(arm.joints) { Text($0.name).tag($0.id) }
            }
            .pickerStyle(.segmented)
            .labelsHidden()
            .onChange(of: joint) { measured = "" }

            position
            Divider()
            step(1, "Middle", "Send the joint to its middle. If it isn't exactly there, nudge it until it is.") {
                HStack {
                    Button("Go to middle") { arm.setTarget(joint, j.home) }
                    Spacer()
                    Text(String(format: "trim %+.1f°", c.trim)).monospacedDigit().foregroundStyle(.secondary)
                }
                HStack(spacing: 6) {
                    ForEach([-1.0, -0.5, 0.5, 1.0], id: \.self) { d in
                        Button(String(format: "%+g°", d)) { arm.nudgeTrim(joint, by: d) }
                    }
                }
                if abs(c.trim) > 7.5 {
                    hint("More than 7° off: take the horn off and put it back one tooth further round.")
                }
            }
            step(2, "Direction", "Move a little to the plus side. If the joint goes the wrong way, flip it.") {
                HStack {
                    Button("Move +10°") { arm.setTarget(joint, arm.target[joint] + 10) }
                    Spacer()
                    Button(c.direction == 1 ? "Flip direction" : "Flip back") { arm.flipDirection(joint) }
                        .disabled(arm.servosOn)
                }
                if arm.servosOn {
                    hint("To flip: relax the servos first. A powered servo would swing to the other side.")
                }
            }
            step(3, "Scale", "Send it \(Int(Self.checkAngle))° from the middle, measure how far it really turned, and type that in.") {
                HStack(spacing: 6) {
                    Button("Middle −\(Int(Self.checkAngle))°") { arm.setTarget(joint, j.home - Self.checkAngle) }
                    Button("Middle +\(Int(Self.checkAngle))°") { arm.setTarget(joint, j.home + Self.checkAngle) }
                    Spacer()
                    Text(String(format: "× %.3f", c.scale)).monospacedDigit().foregroundStyle(.secondary)
                }
                HStack(spacing: 6) {
                    Text("It really turned")
                    TextField("45", text: $measured).frame(width: 54)
                    Text("°")
                    Spacer()
                    Button("Use") {
                        if let s = fix { arm.nudgeScale(joint, by: s - c.scale) }
                        measured = ""
                    }
                    .disabled(fix == nil)
                }
                if !measured.isEmpty && fix == nil {
                    hint("That doesn't look right. Type the angle it turned from the middle, like 43.5. While the servos have power, the scale changes in small steps: fix a big difference with the servos relaxed.")
                }
            }
            step(4, "Limits", "How far this joint may go. Walk slowly towards each end and stop before anything touches.") {
                limit("Lowest", j.min, range: j.modelMin...max(j.modelMin, j.max - 5)) { arm.setLimits(joint, lowest: $0, highest: j.max) }
                limit("Highest", j.max, range: min(j.modelMax, j.min + 5)...j.modelMax) { arm.setLimits(joint, lowest: j.min, highest: $0) }
                hint("The 3D model allows \(Int(j.modelMin))° to \(Int(j.modelMax))°. Two joints bent together can still hit each other or the table.")
            }
            Divider()
            HStack {
                Button("Save on the Pico") { arm.saveCal() }
                    .buttonStyle(.borderedProminent)
                    .disabled(arm.calSaved || !arm.canCalibrate)
                Spacer()
                Text(arm.calSaved ? "Saved" : "Not saved yet")
                    .foregroundStyle(arm.calSaved ? Color.secondary : Color.orange)
            }
            if !arm.calSaved {
                hint("Changes work right away, but are forgotten when the Pico loses power, until you save.")
            }
        }
        .disabled(!arm.canCalibrate)
    }

    /// The scale that the typed-in angle asks for, if it makes sense and the Pico would take it now.
    private var fix: Double? {
        guard let m = Double(measured.replacingOccurrences(of: ",", with: ".")),
              let s = arm.scaleFix(joint, asked: Self.checkAngle, measured: m) else { return nil }
        return arm.servosOn && abs(s - c.scale) > 0.05 ? nil : s
    }

    private var position: some View {
        VStack(alignment: .leading, spacing: 2) {
            HStack {
                Text("\(j.name) is told to be at")
                Spacer()
                Text(String(format: "%.1f°", arm.actual[joint])).monospacedDigit().bold()
            }
            Slider(value: Binding(get: { arm.target[joint] }, set: { arm.setTarget(joint, $0) }),
                   in: j.min...max(j.max, j.min + 1))
        }
    }

    private func step<Content: View>(_ n: Int, _ title: String, _ what: String,
                                     @ViewBuilder content: () -> Content) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("\(n). \(title)").font(.headline)
            hint(what)
            content()
        }
    }

    private func limit(_ label: String, _ value: Double, range: ClosedRange<Double>,
                       set: @escaping (Double) -> Void) -> some View {
        HStack {
            Text(label)
            Spacer()
            Text("\(Int(value))°").monospacedDigit()
            Stepper(label, value: Binding(get: { value }, set: { set(min(range.upperBound, max(range.lowerBound, $0))) }),
                    in: range, step: 5)
                .labelsHidden()
        }
    }

    private func hint(_ text: String) -> some View {
        Text(text)
            .font(.caption)
            .foregroundStyle(.secondary)
            .fixedSize(horizontal: false, vertical: true)
    }
}
