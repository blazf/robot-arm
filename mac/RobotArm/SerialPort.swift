import Foundation

/// The USB line to the Pico: text lines in, text lines out.
final class SerialPort {
    private var fd: Int32 = -1
    private var source: DispatchSourceRead?
    private var buffer = Data()
    private let queue = DispatchQueue(label: "robotarm.serial")

    /// Called on the main thread for every complete line the Pico sends.
    var onLine: ((String) -> Void)?
    /// Called on the main thread when the cable is pulled or the port goes away.
    var onClose: (() -> Void)?

    /// Ports a Pico could be on. ARM_PORT adds one more, for the pretend Pico (firmware/sim.py).
    static func candidates() -> [String] {
        let names = (try? FileManager.default.contentsOfDirectory(atPath: "/dev")) ?? []
        var found = names.filter { $0.hasPrefix("cu.usbmodem") }.sorted().map { "/dev/" + $0 }
        if let extra = ProcessInfo.processInfo.environment["ARM_PORT"], !extra.isEmpty, !found.contains(extra) {
            found.insert(extra, at: 0)
        }
        return found
    }

    var isOpen: Bool { fd >= 0 }

    func open(path: String) throws {
        close()
        let f = Darwin.open(path, O_RDWR | O_NOCTTY | O_NONBLOCK)
        guard f >= 0 else { throw POSIXError(POSIXErrorCode(rawValue: errno) ?? .EIO) }
        var t = termios()
        tcgetattr(f, &t)
        cfmakeraw(&t)                       // plain bytes: no echo, no line editing
        cfsetspeed(&t, speed_t(B115200))
        t.c_cflag |= tcflag_t(CLOCAL | CREAD)
        tcsetattr(f, TCSANOW, &t)
        fd = f
        buffer.removeAll()

        let src = DispatchSource.makeReadSource(fileDescriptor: f, queue: queue)
        src.setEventHandler { [weak self] in self?.readAvailable(f) }
        src.setCancelHandler { Darwin.close(f) }
        source = src
        src.resume()
    }

    private func readAvailable(_ f: Int32) {
        var chunk = [UInt8](repeating: 0, count: 2048)
        let n = Darwin.read(f, &chunk, chunk.count)
        if n > 0 {
            buffer.append(contentsOf: chunk[0..<n])
            while let nl = buffer.firstIndex(of: 0x0A) {
                let raw = buffer.subdata(in: buffer.startIndex..<nl)
                buffer.removeSubrange(buffer.startIndex...nl)
                let line = String(decoding: raw, as: UTF8.self).trimmingCharacters(in: .whitespacesAndNewlines)
                if !line.isEmpty {
                    DispatchQueue.main.async { [weak self] in self?.onLine?(line) }
                }
            }
        } else if n == 0 || (errno != EAGAIN && errno != EINTR) {
            DispatchQueue.main.async { [weak self] in
                guard let self, self.fd == f else { return }
                self.close()
                self.onClose?()
            }
        }
    }

    func send(_ line: String) {
        let f = fd
        guard f >= 0 else { return }
        let bytes = Array((line + "\n").utf8)
        queue.async {
            var sent = 0
            var tries = 0
            while sent < bytes.count && tries < 50 {
                let n = bytes[sent...].withUnsafeBytes { Darwin.write(f, $0.baseAddress, $0.count) }
                if n > 0 { sent += n } else { tries += 1; usleep(2000) }
            }
        }
    }

    func close() {
        source?.cancel()                    // the cancel handler closes the file
        source = nil
        fd = -1
    }
}
