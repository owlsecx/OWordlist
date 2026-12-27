from __future__ import annotations

from .colours import C, color

def show_help() -> None:
    print()
    print(color("╔" + "═" * 70 + "╗", C.CYAN))
    header = "         OWordlist v2.0.0 — Help & Usage"
    print(color("║", C.CYAN) +
          color(header + " " * (70 - len(header)), C.BOLD + C.WHITE) +
          color("║", C.CYAN))
    print(color("╠" + "═" * 70 + "╣", C.CYAN))

    sections = [
        ("DESCRIPTION", [
            "OWordlist generates intelligent targeted wordlists using OSINT",
            "data about a target. Combines seeds with smart mutation rules,",
            "Markov chains, custom rules, and keyboard walk patterns.",
        ]),
        ("MAIN MENU", [
            "[1]  New Wordlist    — Full OSINT mode, all fields",
            "[2]  Quick Generate  — Fast mode, essential fields only",
            "[3]  Load Profile    — Load a saved target JSON profile",
            "[4]  Analyze         — Analyze an existing wordlist file",
            "[5]  Merge           — Merge & deduplicate multiple wordlists",
            "[6]  Filter          — Filter a wordlist by rules",
            "[7]  Rule Tester     — Test custom rules on a word",
            "[8]  Stats           — View last generation statistics",
            "[H]  Help            — This screen",
            "[0]  Exit",
        ]),
        ("MUTATION ENGINE", [
            "Leetspeak   — a→@ o→0 i→1 s→$ e→3 t→7 g→9 (partial & full)",
            "Casing      — original / lower / UPPER / Capitalize / alternating",
            "Suffixes    — years (1990–2026), numbers, special chars, paddings",
            "Reverse     — reversed word variants",
            "Combos      — seed+seed, seed+year, seed+num, triple combos",
            "Keyboard    — qwerty, asdf, zxcvbn and common keyboard walks",
            "Patterns    — common real-world password patterns",
            "Markov      — bigram Markov chain phonetic generation",
            "Custom rules— mini hashcat-compatible rule syntax",
        ]),
        ("OUTPUT FORMATS", [
            "txt     — Plain text, one word per line (hashcat/john ready)",
            "lst     — .lst extension (same format)",
            "gz      — Gzip compressed, saves disk space",
            "hashcat — ASCII-safe output for hashcat compatibility",
        ]),
        ("DEDUPLICATION MODES", [
            "memory  — Exact dedup via Python set (default, uses RAM)",
            "bloom   — Bloom filter, ~8MB RAM, ~99.99% accuracy",
            "none    — No dedup — fastest, may contain duplicates",
        ]),
        ("ETHICAL USE", [
            "For authorized security testing ONLY.",
            "Usage against systems without permission is illegal.",
            "All activity is the sole responsibility of the user.",
        ]),
    ]

    for title, lines in sections:
        hdr = "  ┌─ " + title
        pad = 70 - len(hdr)
        print(color("║", C.CYAN) +
              color(hdr, C.YELLOW) +
              " " * max(pad, 0) +
              color("║", C.CYAN))
        for line in lines:
            padded = "  │  " + line
            p = 70 - len(padded)
            print(color("║", C.CYAN) +
                  color(padded, C.WHITE) +
                  " " * max(p, 0) +
                  color("║", C.CYAN))
        print(color("║", C.CYAN) + " " * 70 + color("║", C.CYAN))

    print(color("╚" + "═" * 70 + "╝", C.CYAN))
    print()
