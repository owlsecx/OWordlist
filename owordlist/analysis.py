from __future__ import annotations

import gzip
from pathlib import Path

from .colours import C, color
from .profile import TargetProfile
from .ui import err, print_header, row, section, warn

def analyze_profile_strength(profile: TargetProfile) -> tuple[int, str, list[str]]:
    """Returns (score 0–100, rating, tips)."""
    score = 0
    tips: list[str] = []
    filled = profile.filled_fields()

    score += min(len(filled) * 4, 40)
    if len(filled) < 5:
        tips.append("Add more OSINT fields for better coverage")

    if profile.use_upper:   score += 5
    else: tips.append("Enable uppercase variants")
    if profile.use_leet:    score += 8
    else: tips.append("Enable leet mutations — very common in passwords")
    if profile.use_numbers: score += 7
    else: tips.append("Enable number suffixes")
    if profile.use_special: score += 8
    else: tips.append("Enable special char variants")
    if profile.use_combos:  score += 10
    else: tips.append("Enable seed combinations for compound passwords")
    if profile.use_markov:  score += 8
    if profile.use_patterns:score += 5
    if profile.use_reverse: score += 3
    if profile.use_doubles: score += 2
    if profile.use_paddings:score += 4

    if profile.len_max < 12:
        tips.append("Consider extending max length to 16+")
    if profile.len_min > 6:
        tips.append("Consider lowering min length to catch short passwords")

    score = min(score, 100)
    if score >= 85:   rating = "EXCELLENT"
    elif score >= 65: rating = "GOOD"
    elif score >= 45: rating = "FAIR"
    else:             rating = "WEAK"

    return score, rating, tips


# ══════════════════════════════════════════════════════════════════════════════
#  WORDLIST ANALYSIS TOOL
# ══════════════════════════════════════════════════════════════════════════════

def analyze_wordlist(path: str) -> None:
    print_header(f"Wordlist Analysis — {path}")
    p = Path(path)
    if not p.exists():
        err(f"File not found: {path}")
        return

    lengths: dict[int, int] = {}
    char_classes: dict[str, int] = {"alpha": 0, "digit": 0, "special": 0, "mixed": 0}
    total = 0
    min_len = 9999
    max_len = 0
    has_upper = 0
    has_leet  = 0

    try:
        opener = gzip.open if path.endswith(".gz") else open
        with opener(path, "rt", encoding="utf-8", errors="ignore") as f:
            for line in f:
                word = line.rstrip("\n")
                if not word:
                    continue
                total += 1
                ln = len(word)
                lengths[ln] = lengths.get(ln, 0) + 1
                min_len = min(min_len, ln)
                max_len = max(max_len, ln)

                has_a = any(c.isalpha() for c in word)
                has_d = any(c.isdigit() for c in word)
                has_s = any(not c.isalnum() for c in word)

                if has_a and has_d and has_s:
                    char_classes["mixed"] += 1
                elif has_a and not has_d:
                    char_classes["alpha"] += 1
                elif has_d and not has_a:
                    char_classes["digit"] += 1
                else:
                    char_classes["special"] += 1

                if any(c.isupper() for c in word):
                    has_upper += 1
                if any(c in "@013$7!8" for c in word):
                    has_leet += 1

    except Exception as e:
        err(f"Analysis error: {e}")
        return

    if total == 0:
        warn("File is empty.")
        return

    section("File Info")
    size = p.stat().st_size
    row("File",       path)
    row("Size",       f"{size:,} bytes  ({size/1024:.1f} KB)")
    row("Total words",f"{total:,}", val_color=C.GREEN)

    section("Length Distribution")
    if lengths:
        common = sorted(lengths.items(), key=lambda x: -x[1])[:8]
        for ln, cnt in common:
            bar_len = int(cnt / total * 40)
            bar = color("█" * bar_len, C.CYAN) + color("░" * (40 - bar_len), C.DIM)
            pct = cnt / total * 100
            row(f"len={ln}", f"{bar}  {cnt:,}  ({pct:.1f}%)", val_color="")
    row("Min length",  min_len)
    row("Max length",  max_len)

    section("Character Class Breakdown")
    for cls, cnt in char_classes.items():
        row(cls.capitalize(), f"{cnt:,}  ({cnt/total*100:.1f}%)", val_color=C.CYAN)

    section("Complexity Indicators")
    row("Has uppercase",  f"{has_upper:,}  ({has_upper/total*100:.1f}%)", val_color=C.YELLOW)
    row("Has leet chars", f"{has_leet:,}  ({has_leet/total*100:.1f}%)", val_color=C.YELLOW)
    print()
