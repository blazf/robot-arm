"""A pretend Pico, for testing the Mac app with nothing plugged in.

    python3 firmware/sim.py

It runs the real firmware/main.py on the Mac, with stand-ins for the Pico-only parts
(pins, pulses, the USB line), and prints the name of a port. Start the app with that
port in ARM_PORT and it will find it in its port list:

    ARM_PORT=/dev/ttys012 open -n RobotArm.app      (or set it in the Xcode scheme)

Every change of a pulse is printed, so you can see what a servo would be told.
"""
import builtins
import os
import pty
import select
import sys
import tempfile
import time
import tty
import types
from pathlib import Path

master, slave = pty.openpty()               # the app opens the slave end; the "Pico" talks on the master end
tty.setraw(slave)
os.set_blocking(master, False)
log = sys.stderr
print("port:", os.ttyname(slave), flush=True)


class Stdin:
    buf = b""

    def fileno(self):
        return master

    def readline(self):
        while b"\n" not in self.buf:
            select.select([master], [], [])
            try:
                Stdin.buf += os.read(master, 1024)
            except BlockingIOError:
                pass
        line, Stdin.buf = Stdin.buf.split(b"\n", 1)
        return line.decode(errors="replace") + "\n"


def pico_print(*args):
    try:
        os.write(master, (" ".join(str(a) for a in args) + "\r\n").encode())
    except BlockingIOError:                 # nobody is reading: drop it, as a real USB line would
        pass


class Poll:
    def register(self, *_):
        pass

    def poll(self, ms):
        if b"\n" in Stdin.buf:            # a whole line is already waiting
            return [master]
        return select.select([master], [], [], ms / 1000)[0]


class Pin:
    OUT = 1

    def __init__(self, n, *_, **__):
        self.n = n


class PWM:
    def __init__(self, pin):
        self.pin, self.ns = pin.n, 0

    def freq(self, _):
        pass

    def duty_u16(self, _):
        pass

    def duty_ns(self, ns):
        if ns != self.ns:
            self.ns = ns
            print(f"GP{self.pin}: {ns / 1000:7.1f} us" if ns else f"GP{self.pin}: no pulses", file=log, flush=True)


start = time.monotonic()
sys.modules["machine"] = types.SimpleNamespace(Pin=Pin, PWM=PWM)
sys.modules["uselect"] = types.SimpleNamespace(poll=Poll, POLLIN=1)
sys.modules["utime"] = types.SimpleNamespace(ticks_ms=lambda: int((time.monotonic() - start) * 1000),
                                             ticks_diff=lambda a, b: a - b)
sys.stdin = Stdin()
builtins.print, real_print = pico_print, print
print = real_print                          # this file's own messages still go to the terminal
code = (Path(__file__).parent / "main.py").read_text()
# The pretend Pico keeps its files (cal.json) in a folder of its own, not in the project.
# Set ARM_SIM_DIR to use the same folder again, to check that a saved calibration comes back.
home = os.environ.get("ARM_SIM_DIR") or tempfile.mkdtemp(prefix="pretend-pico-")
os.makedirs(home, exist_ok=True)
os.chdir(home)
print("files:", home, flush=True)
try:
    exec(compile(code, "main.py", "exec"), {"__name__": "__main__"})
except KeyboardInterrupt:
    pass
