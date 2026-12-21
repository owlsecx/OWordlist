from __future__ import annotations

import gzip
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from . import generation as generation
from .analysis import analyze_profile_strength, analyze_wordlist
from .colours import C, color
from .dedup import MemoryDeduplicator
from .fields import FIELDS, QUICK_FIELDS
from .generation import GenerationStats, run_generation
from .profile import TargetProfile
from .rules import RuleEngine
from .ui import banner, clear, err, nfo, ok, print_header, prompt, prompt_bool, row, section, warn
from .writers import TextWriter

def show_stats(stats: GenerationStats) -> None:
    print_header("Generation Statistics")
    section("Results")
    row("Output file",     stats.output_path)
    row("Seeds used",      f"{stats.seeds_count:,}",   val_color=C.CYAN)
    row("Combo base",      f"{stats.combos_count:,}",  val_color=C.CYAN)
    row("Markov words",    f"{stats.markov_count:,}",  val_color=C.CYAN)
    row("Words written",   f"{stats.total_written:,}", val_color=C.GREEN)
    row("Skipped",         f"{stats.skipped:,}",       val_color=C.DIM)
    row("Dedup mode",      stats.dedup_mode,            val_color=C.WHITE)
    row("Duration",        f"{stats.duration_s:.2f}s", val_color=C.YELLOW)
    row("Average rate",    f"{int(stats.rate()):,} w/s",val_color=C.YELLOW)

    if stats.stopped_early:
        warn("Generation was interrupted — partial file saved.")
    else:
        ok("Generation completed successfully.")

    p = Path(stats.output_path)
    if p.exists():
        # Handle .gz extension variation
        if not p.exists() and Path(stats.output_path + ".gz").exists():
            p = Path(stats.output_path + ".gz")
        if p.exists():
            size = p.stat().st_size
            row("File size", f"{size:,} bytes  ({size/1024:.1f} KB  /  {size/1024/1024:.2f} MB)",
                val_color=C.MAGENTA)


# ══════════════════════════════════════════════════════════════════════════════
#  INTERACTIVE MODULES
# ══════════════════════════════════════════════════════════════════════════════

def collect_profile_interactive(quick: bool = False) -> Optional[TargetProfile]:
    profile = TargetProfile()

    print_header("Target Information", "OSINT Data Collection")
    warn("For authorized penetration testing ONLY.")
    print()

    if quick:
        fields_to_ask = [(k, l) for k, l in FIELDS if k in QUICK_FIELDS]
    else:
        fields_to_ask = FIELDS

    for key, label in fields_to_ask:
        val = prompt(f"{label}:", "")
        profile.data[key] = val

    # Extra keywords
    print()
    add_extra = prompt_bool("Add extra custom keywords (aliases, nicknames, etc.)?", False)
    if add_extra:
        section("Extra Keywords")
        nfo("Enter keywords one per line. Empty line to finish.")
        while True:
            kw = prompt("Keyword:", "")
            if not kw:
                break
            profile.extra_keywords.append(kw)

    filled = len(profile.filled_fields()) + len(profile.extra_keywords)
    if filled == 0:
        err("No data entered. At least one field is required.")
        return None

    ok(f"{filled} value(s) collected.")

    # ── Mutation options ──────────────────────────────────────────────────────
    section("Mutation Engine Options")
    profile.use_upper    = prompt_bool("Uppercase variants?",        True)
    profile.use_leet     = prompt_bool("Leet mutations?",            True)
    profile.use_numbers  = prompt_bool("Number suffixes?",           True)
    profile.use_special  = prompt_bool("Special char variants?",     True)
    profile.use_combos   = prompt_bool("Seed combinations?",         True)
    profile.use_reverse  = prompt_bool("Reverse words?",             True)
    profile.use_doubles  = prompt_bool("Double words (e.g. passpass)?", False)
    profile.use_paddings = prompt_bool("Padding variants?",          True)
    profile.use_keyboard = prompt_bool("Keyboard walk patterns?",    True)
    profile.use_patterns = prompt_bool("Pattern-based mutations?",   True)
    profile.use_markov   = prompt_bool("Markov chain generation?",   False)

    # Custom rules
    add_rules = prompt_bool("Add custom rules (hashcat-like)?", False)
    if add_rules:
        section("Custom Rules")
        nfo("Example rules:  c$!  (capitalize + append !)   r  (reverse)")
        nfo("Supported: l u c r d t [ ] { } $X ^X sXY iNX DN")
        while True:
            rule = prompt("Rule (empty to finish):", "")
            if not rule:
                break
            profile.custom_rules.append(rule)
        if profile.custom_rules:
            ok(f"{len(profile.custom_rules)} custom rule(s) added.")

    # ── Length range ──────────────────────────────────────────────────────────
    section("Length Filter")
    while True:
        raw = prompt("Length range (min:max):", "4:20")
        try:
            parts = raw.split(":")
            mn, mx = int(parts[0].strip()), int(parts[1].strip())
            if 1 <= mn <= mx <= 256:
                profile.len_min = mn
                profile.len_max = mx
                break
        except Exception:
            pass
        err("Invalid format. Use min:max (e.g. 4:20)")

    # ── Word limit ────────────────────────────────────────────────────────────
    raw_limit = prompt("Max words to generate (0 = unlimited):", "0")
    try:
        profile.max_words = max(0, int(raw_limit))
    except ValueError:
        profile.max_words = 0

    # ── Output format ─────────────────────────────────────────────────────────
    section("Output Format")
    print("  " + color("[1]", C.CYAN) + "  txt      — Plain text (default, hashcat/john compatible)")
    print("  " + color("[2]", C.CYAN) + "  lst      — .lst format (same as txt, different extension)")
    print("  " + color("[3]", C.CYAN) + "  gz       — Gzip compressed wordlist")
    print("  " + color("[4]", C.CYAN) + "  hashcat  — ASCII-safe for hashcat")
    fmt_choice = prompt("Format [1-4]:", "1")
    fmt_map = {"1": "txt", "2": "lst", "3": "gz", "4": "hashcat"}
    profile.output_format = fmt_map.get(fmt_choice, "txt")

    # ── Dedup mode ────────────────────────────────────────────────────────────
    section("Deduplication Mode")
    print("  " + color("[1]", C.CYAN) + "  memory  — Exact dedup, uses RAM (default)")
    print("  " + color("[2]", C.CYAN) + "  bloom   — Space-efficient, ~99.99% accurate")
    print("  " + color("[3]", C.CYAN) + "  none    — No dedup (fastest, may have duplicates)")
    dedup_choice = prompt("Mode [1-3]:", "1")
    dedup_map = {"1": "memory", "2": "bloom", "3": "none"}
    profile.dedup_mode = dedup_map.get(dedup_choice, "memory")

    # ── Output path ───────────────────────────────────────────────────────────
    section("Output File")
    ext = "gz" if profile.output_format == "gz" else ("lst" if profile.output_format == "lst" else "txt")
    default_name = f"wordlist_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{ext}"
    out = prompt("Output file path:", default_name)
    profile.output_path = out

    # ── Profile strength ──────────────────────────────────────────────────────
    score, rating, tips = analyze_profile_strength(profile)
    section("Profile Strength Analysis")
    bar_len = int(score * 40 / 100)
    bar_clr = C.GREEN if score >= 70 else (C.YELLOW if score >= 45 else C.RED)
    bar = color("█" * bar_len, bar_clr) + color("░" * (40 - bar_len), C.DIM)
    row("Score",  f"{bar}  {score}/100", val_color=bar_clr)
    row("Rating", rating, val_color=bar_clr)
    if tips:
        for tip in tips[:3]:
            warn(tip)

    return profile


def show_full_stats(stats: GenerationStats) -> None:
    show_stats(stats)


def module_new_wordlist(quick: bool = False) -> None:
    clear(); banner()
    label = "Quick Generate — Essential Fields" if quick else "New Wordlist — Full OSINT Mode"
    print_header(label)

    profile = collect_profile_interactive(quick=quick)
    if not profile:
        return

    section("Summary — Pre-Generation Review")
    row("Output",   profile.output_path)
    row("Format",   profile.output_format.upper())
    row("Dedup",    profile.dedup_mode)
    row("Length",   f"{profile.len_min}–{profile.len_max}")
    row("Max words",f"{profile.max_words:,}" if profile.max_words else "Unlimited")
    opts = []
    for attr, label in [
        ("use_upper","Upper"), ("use_leet","Leet"), ("use_numbers","Numbers"),
        ("use_special","Special"), ("use_combos","Combos"), ("use_reverse","Reverse"),
        ("use_doubles","Doubles"), ("use_paddings","Paddings"),
        ("use_keyboard","Keyboard"), ("use_patterns","Patterns"), ("use_markov","Markov"),
    ]:
        val = getattr(profile, attr)
        clr = C.GREEN if val else C.RED
        opts.append(color(label, clr))
    row("Mutations", "  ".join(opts), val_color="")
    if profile.custom_rules:
        row("Rules", f"{len(profile.custom_rules)} custom rule(s)", val_color=C.CYAN)

    print()
    go = prompt_bool("Start generation?", True)
    if not go:
        warn("Cancelled.")
        return

    print()
    stats = run_generation(profile)

    print()
    show_full_stats(stats)

    save_p = prompt_bool("Save target profile?", False)
    if save_p:
        pname = prompt("Profile filename:", f"profile_{datetime.now().strftime('%Y%m%d')}.json")
        profile.name = prompt("Profile name/alias:", "target")
        profile.save(pname)


def module_load_profile() -> None:
    print_header("Load Profile")
    path = prompt("Profile file path:", "target_profile.json")
    if not Path(path).exists():
        err(f"File not found: {path}")
        return

    profile = TargetProfile()
    if not profile.load(path):
        return

    ok(f"Profile loaded: {color(profile.name or path, C.CYAN)}")
    section("Profile Contents")
    for key, label in FIELDS:
        val = profile.data.get(key, "")
        if val:
            row(label, val)
    if profile.extra_keywords:
        row("Extra keywords", ", ".join(profile.extra_keywords), val_color=C.CYAN)

    print()
    ext = "gz" if profile.output_format == "gz" else ("lst" if profile.output_format == "lst" else "txt")
    out = prompt("Output file path:", f"wordlist_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{ext}")
    profile.output_path = out

    go = prompt_bool("Start generation with this profile?", True)
    if not go:
        warn("Cancelled.")
        return

    print()
    stats = run_generation(profile)
    print()
    show_full_stats(stats)


def module_show_last_stats() -> None:
    print_header("Last Generation Statistics")
    if generation._last_stats is None:
        warn("No generation has been run yet in this session.")
        return
    show_stats(generation._last_stats)


def module_analyze_wordlist() -> None:
    clear(); banner()
    print_header("Wordlist Analyzer")
    path = prompt("Wordlist file path (.txt or .gz):", "wordlist.txt")
    analyze_wordlist(path)


def module_merge_wordlists() -> None:
    clear(); banner()
    print_header("Merge Wordlists", "Combine & deduplicate multiple wordlists")
    files: list[str] = []
    nfo("Enter file paths to merge. Empty line when done.")
    while True:
        f = prompt("File path:", "")
        if not f:
            break
        if not Path(f).exists():
            err(f"Not found: {f}")
        else:
            files.append(f)

    if not files:
        warn("No files provided.")
        return

    out = prompt("Output file:", f"merged_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
    dedup  = MemoryDeduplicator()
    writer = TextWriter(out)
    total_in  = 0
    total_out = 0

    for fpath in files:
        nfo(f"Processing: {fpath}")
        opener = gzip.open if fpath.endswith(".gz") else open
        try:
            with opener(fpath, "rt", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    word = line.rstrip("\n")
                    if not word:
                        continue
                    total_in += 1
                    if dedup.seen(word):
                        continue
                    dedup.add(word)
                    writer.write(word)
                    total_out += 1
        except Exception as e:
            err(f"Error reading {fpath}: {e}")

    writer.close()
    print()
    ok(f"Merge complete!")
    row("Input words",  f"{total_in:,}", val_color=C.CYAN)
    row("After dedup",  f"{total_out:,}", val_color=C.GREEN)
    row("Duplicates",   f"{total_in - total_out:,}", val_color=C.DIM)
    row("Output",       out)


def module_filter_wordlist() -> None:
    clear(); banner()
    print_header("Filter Wordlist", "Apply length / charset / pattern filters")

    src = prompt("Source wordlist:", "wordlist.txt")
    if not Path(src).exists():
        err(f"Not found: {src}")
        return

    dst = prompt("Output file:", f"filtered_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")

    section("Filter Options")
    raw = prompt("Length range (min:max):", "6:16")
    try:
        mn, mx = map(int, raw.split(":"))
    except Exception:
        mn, mx = 6, 16

    only_alpha   = prompt_bool("Only alphabetic words?",            False)
    only_alnum   = prompt_bool("Only alphanumeric words?",          False)
    require_upper= prompt_bool("Require at least one uppercase?",   False)
    require_digit= prompt_bool("Require at least one digit?",       False)
    require_spec = prompt_bool("Require at least one special char?",False)
    pattern_raw  = prompt("Regex pattern to match (empty=any):", "")

    try:
        pat = re.compile(pattern_raw) if pattern_raw else None
    except re.error as e:
        err(f"Invalid regex: {e}")
        pat = None

    opener = gzip.open if src.endswith(".gz") else open
    writer = TextWriter(dst)
    total_in  = 0
    total_out = 0

    try:
        with opener(src, "rt", encoding="utf-8", errors="ignore") as f:
            for line in f:
                word = line.rstrip("\n")
                if not word:
                    continue
                total_in += 1
                if not (mn <= len(word) <= mx):
                    continue
                if only_alpha and not word.isalpha():
                    continue
                if only_alnum and not word.isalnum():
                    continue
                if require_upper and not any(c.isupper() for c in word):
                    continue
                if require_digit and not any(c.isdigit() for c in word):
                    continue
                if require_spec and all(c.isalnum() for c in word):
                    continue
                if pat and not pat.search(word):
                    continue
                writer.write(word)
                total_out += 1
    except Exception as e:
        err(f"Filter error: {e}")
    finally:
        writer.close()

    print()
    ok("Filter complete!")
    row("Input words",   f"{total_in:,}", val_color=C.CYAN)
    row("Passed filter", f"{total_out:,}", val_color=C.GREEN)
    row("Filtered out",  f"{total_in - total_out:,}", val_color=C.DIM)
    row("Output",        dst)


def module_custom_rules_editor() -> None:
    clear(); banner()
    print_header("Custom Rule Tester", "Test hashcat-like rules on a word")
    section("Rule Syntax Reference")
    rules_ref = [
        ("l", "lowercase"),  ("u", "uppercase"), ("c", "capitalize"),
        ("r", "reverse"),    ("d", "duplicate"), ("t", "toggle case"),
        ("[", "delete first"),  ("]", "delete last"),
        ("{", "rotate left"),   ("}", "rotate right"),
        ("$X", "append X"),  ("^X", "prepend X"),
        ("sXY", "replace X→Y"), ("iNX", "insert X at pos N"),
        ("DN", "delete at pos N"),
    ]
    for sym, desc in rules_ref:
        print("  " + color(f"  {sym:<6}", C.CYAN) + color(desc, C.WHITE))
    print()

    word = prompt("Test word:", "password")
    while True:
        rule = prompt("Rule (empty to quit):", "")
        if not rule:
            break
        result = RuleEngine.apply(word, rule)
        if result:
            print("  " + color(f"  {word}", C.YELLOW) +
                  color("  →  ", C.DIM) +
                  color(result, C.GREEN))
        else:
            warn("Rule produced empty result.")
