from __future__ import annotations

import platform
import sys

from .colours import C, color
from .help_text import show_help
from .interactive import module_analyze_wordlist, module_custom_rules_editor, module_filter_wordlist, module_load_profile, module_merge_wordlists, module_new_wordlist, module_show_last_stats
from .preview import module_preview_wordlist
from .ui import banner, clear, err, now_str, pause

def main_menu() -> None:
    while True:
        clear()
        banner()
        print(color("  " + now_str(), C.DIM))
        print(color("  " + platform.node() + "  |  Python " + platform.python_version(), C.DIM))
        print()

        items = [
            ("1", "New Wordlist    ", "Full mode — all OSINT fields",             C.GREEN),
            ("2", "Quick Generate  ", "Fast mode — essential fields only",        C.GREEN),
            ("3", "Load Profile    ", "Resume from saved target profile",         C.CYAN),
            ("4", "Analyze         ", "Analyze an existing wordlist",             C.YELLOW),
            ("5", "Merge           ", "Merge & deduplicate wordlists",            C.YELLOW),
            ("6", "Filter          ", "Filter a wordlist by rules",               C.YELLOW),
            ("7", "Rule Tester     ", "Test custom rule mutations interactively", C.MAGENTA),
            ("8", "Stats           ", "View last generation statistics",          C.DIM + C.WHITE),
            ("9", "Preview         ", "Dry-run: estimate size + sample, no file",  C.GREEN),
        ]
        for num, name, desc, clr in items:
            print("  " + color(f"[{num}]", clr) + "  " +
                  color(name, C.WHITE) + " " +
                  color("─ " + desc, C.DIM))

        print()
        print(color("  [H]", C.YELLOW) + color("  Help             ", C.WHITE) +
              color("─ Usage, mutations, ethics", C.DIM))
        print(color("  [0]", C.RED)    + color("  Exit", C.WHITE))
        print()
        print(color("─" * 72, C.CYAN))

        try:
            choice = input(color("\n  [»] Select option: ", C.YELLOW)).strip().upper()
        except (EOFError, KeyboardInterrupt):
            print(color("\n\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN))
            sys.exit(0)

        if choice == "0":
            print(color("\n  [✔] Goodbye — owlsec.org  🦉\n", C.GREEN))
            sys.exit(0)
        elif choice == "H":
            clear(); banner(); show_help(); pause()
        elif choice == "1":
            module_new_wordlist(quick=False); pause()
        elif choice == "2":
            module_new_wordlist(quick=True); pause()
        elif choice == "3":
            clear(); banner(); module_load_profile(); pause()
        elif choice == "4":
            module_analyze_wordlist(); pause()
        elif choice == "5":
            module_merge_wordlists(); pause()
        elif choice == "6":
            module_filter_wordlist(); pause()
        elif choice == "7":
            module_custom_rules_editor(); pause()
        elif choice == "8":
            clear(); banner(); module_show_last_stats(); pause()
        elif choice == "9":
            module_preview_wordlist(); pause()
        else:
            err("Invalid option. Type H for help.")
            pause()
