from __future__ import annotations

import signal
import sys
import time
import traceback

from .cli import main as _main
from .colours import C, color
from .generation import _stop_flag


def _sigint_handler(sig, frame):
    _stop_flag.set()
    print(
        color("\n\n  [!]", C.ORANGE) +
        color(" Interrupted — saving partial output...\n", C.YELLOW)
    )
    time.sleep(0.4)
    print(color("  [✔] Done — owlsec.org  🦉\n", C.GREEN))
    sys.exit(0)


def main() -> None:
    signal.signal(signal.SIGINT, _sigint_handler)
    try:
        _main()
    except KeyboardInterrupt:
        print(color("\n\n  [✔] Terminated — owlsec.org  🦉\n", C.YELLOW))
    except Exception as e:
        print(color(f"\n  [✘] Fatal error: {e}", C.RED))
        traceback.print_exc()
        sys.exit(1)
