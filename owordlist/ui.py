from __future__ import annotations

import os
import threading
import time
from datetime import datetime

from .colours import C, color

def banner() -> None:
    print(color(r"""
  ██████╗ ██╗    ██╗ ██████╗ ██████╗ ██████╗ ██╗     ██╗███████╗████████╗
 ██╔═══██╗██║    ██║██╔═══██╗██╔══██╗██╔══██╗██║     ██║██╔════╝╚══██╔══╝
 ██║   ██║██║ █╗ ██║██║   ██║██████╔╝██║  ██║██║     ██║███████╗   ██║
 ██║   ██║██║███╗██║██║   ██║██╔══██╗██║  ██║██║     ██║╚════██║   ██║
 ╚██████╔╝╚███╔███╔╝╚██████╔╝██║  ██║██████╔╝███████╗██║███████║   ██║
  ╚═════╝  ╚══╝╚══╝  ╚═════╝ ╚═╝  ╚═╝╚═════╝ ╚══════╝╚═╝╚══════╝   ╚═╝
""", C.CYAN))
    print(color("    Hybrid Intelligent Wordlist Engine  v2.0.0", C.MAGENTA + C.BOLD))
    print(color("  OSINT · Smart Mutations · Markov · Rules · Hashcat · CLI", C.WHITE))
    print()
    print(
        color("  Developer : ", C.DIM) + color("khaled.s.haddad", C.CYAN) +
        color("   |   Website : ", C.DIM) + color("owlsec.org", C.CYAN)
    )
    print(color("─" * 72, C.CYAN))
    print()

def print_header(title: str, subtitle: str = "") -> None:
    print()
    print(color("─" * 72, C.CYAN))
    print(color("  " + title, C.BOLD + C.CYAN))
    if subtitle:
        print(color("  " + subtitle, C.DIM))
    print(color("─" * 72, C.CYAN))

def section(title: str) -> None:
    print()
    print(color("  ┌─ " + title, C.YELLOW + C.BOLD))

def row(key: str, val: object, width: int = 26, val_color: str = "") -> None:
    vc  = val_color or C.WHITE
    pad = width - len(str(key))
    print("  " + color("│", C.YELLOW) + "  " +
          color(str(key) + ":" + " " * max(pad, 1), C.CYAN) +
          color(str(val), vc))

def ok(msg: str)   -> None: print("  " + color("[✔]", C.GREEN)  + "  " + color(msg, C.WHITE))
def err(msg: str)  -> None: print("  " + color("[✘]", C.RED)    + "  " + color(msg, C.RED))
def warn(msg: str) -> None: print("  " + color("[!]", C.ORANGE) + "  " + color(msg, C.YELLOW))
def nfo(msg: str)  -> None: print("  " + color("[*]", C.CYAN)   + "  " + color(msg, C.DIM + C.WHITE))

def prompt(msg: str, default: str = "") -> str:
    hint = color(f" [{default}]", C.DIM) if default else ""
    try:
        val = input(color("  [»] ", C.YELLOW) + color(msg, C.WHITE) + hint + " ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    return val if val else default

def prompt_bool(msg: str, default: bool = False) -> bool:
    hint = "Y/n" if default else "y/N"
    try:
        val = input(
            color("  [»] ", C.YELLOW) +
            color(msg, C.WHITE) +
            color(f" [{hint}]: ", C.DIM)
        ).strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    if not val:
        return default
    return val in ("y", "yes")

def prompt_choice(msg: str, choices: list[str], default: str = "") -> str:
    opts = "/".join(choices)
    try:
        val = input(
            color("  [»] ", C.YELLOW) +
            color(msg, C.WHITE) +
            color(f" [{opts}]: ", C.DIM)
        ).strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    return val if val in choices else default

def spinner(msg: str, stop_event: threading.Event) -> None:
    chars = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    i = 0
    while not stop_event.is_set():
        print(color(f"  [{chars[i % len(chars)]}] ", C.CYAN) +
              color(msg, C.DIM + C.WHITE), end="\r", flush=True)
        time.sleep(0.08)
        i += 1
    print(" " * (len(msg) + 18), end="\r")

def clear() -> None:
    os.system("clear")

def pause() -> None:
    try:
        input(color("\n  [↩] Press Enter to continue...", C.YELLOW))
    except (EOFError, KeyboardInterrupt):
        print()

def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def hr(char: str = "─", width: int = 72) -> None:
    print(color(char * width, C.DIM))
