from __future__ import annotations

from .colours import C, color
from .combos import generate_combos
from .markov import MarkovChain
from .mutations import generate_mutations
from .profile import TargetProfile
from .seeds import collect_seeds, generate_keyboard_seeds
from .ui import ok, print_header, row, section, warn

# ═══════════════════════════════════════════════════════════════
#  PREVIEW / DRY-RUN  (estimate before generating) — v2.0
# ═══════════════════════════════════════════════════════════════

def preview_generation(profile: TargetProfile, sample: int = 20,
                       hard_cap: int = 5_000_000) -> dict:
    """
    Dry-run: count the unique candidates a profile would produce and return a
    small sample — without writing anything.
    """
    seeds = collect_seeds(profile)
    if profile.use_keyboard:
        seeds |= generate_keyboard_seeds()
    combos = generate_combos(seeds, profile)
    markov_words: set[str] = set()
    if profile.use_markov and len(seeds) >= 3:
        mc = MarkovChain(order=2)
        wl = [s for s in seeds if not s.isdigit()]
        mc.train(wl)
        for seed in wl[:30]:
            for length in range(profile.len_min, min(profile.len_max + 1, 14)):
                markov_words |= mc.generate(length, [seed])

    all_bases = seeds | combos | markov_words
    seen: set[str] = set()
    total = 0
    samples: list[str] = []
    capped = False
    limit = profile.max_words if profile.max_words else hard_cap

    for base in all_bases:
        for word in generate_mutations(base, profile):
            if not (profile.len_min <= len(word) <= profile.len_max):
                continue
            if word in seen:
                continue
            seen.add(word)
            total += 1
            if len(samples) < sample:
                samples.append(word)
            if total >= limit:
                capped = not bool(profile.max_words)
                break
        if total >= limit:
            break

    avg_len = (sum(len(s) for s in samples) // max(len(samples), 1)) + 1
    return {"seeds": len(seeds), "combos": len(combos), "markov": len(markov_words),
            "total": total, "samples": samples, "capped": capped,
            "approx_bytes": total * avg_len}


def render_preview(pv: dict) -> None:
    def human_bytes(n: int) -> str:
        x = float(n)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if abs(x) < 1024:
                return f"{x:.1f} {unit}"
            x /= 1024
        return f"{x:.1f} PB"

    print_header("Wordlist Preview (dry-run)", "nothing written to disk")
    section("Estimated Keyspace")
    row("Seeds",           f"{pv['seeds']:,}",   val_color=C.CYAN)
    row("Combo base",      f"{pv['combos']:,}",  val_color=C.CYAN)
    row("Markov words",    f"{pv['markov']:,}",  val_color=C.CYAN)
    total_lbl = f"{pv['total']:,}" + ("+  (capped — real total is larger)" if pv["capped"] else "")
    row("Total candidates", total_lbl, val_color=C.GREEN)
    row("Approx file size", human_bytes(pv["approx_bytes"]), val_color=C.YELLOW)
    print()
    section("Sample")
    for w in pv["samples"]:
        print("    " + color(w, C.WHITE))
    print()
    if pv["capped"]:
        warn("Estimate hit the safety cap — set --max-words to bound the real run.")
    else:
        ok("Preview complete — re-run without --preview to write the full list.")


def module_preview_wordlist() -> None:
    from .interactive import collect_profile_interactive
    from .ui import banner, clear
    clear(); banner()
    print_header("Preview (dry-run)", "estimate before generating")
    profile = collect_profile_interactive(quick=True)
    if not profile:
        return
    render_preview(preview_generation(profile, sample=15))
