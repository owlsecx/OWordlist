from __future__ import annotations

import threading
import time
from typing import Optional

from .colours import C, color
from .combos import generate_combos
from .dedup import make_deduplicator
from .markov import MarkovChain
from .mutations import generate_mutations
from .profile import TargetProfile
from .seeds import collect_seeds, generate_keyboard_seeds
from .ui import err, nfo, ok, section, spinner
from .writers import make_writer

class GenerationStats:
    def __init__(self):
        self.seeds_count:   int   = 0
        self.combos_count:  int   = 0
        self.markov_count:  int   = 0
        self.total_written: int   = 0
        self.skipped:       int   = 0
        self.duration_s:    float = 0.0
        self.output_path:   str   = ""
        self.stopped_early: bool  = False
        self.dedup_mode:    str   = "memory"

    def rate(self) -> float:
        return self.total_written / max(self.duration_s, 0.001)

_last_stats: Optional[GenerationStats] = None
_stop_flag = threading.Event()


# ══════════════════════════════════════════════════════════════════════════════
#  CORE GENERATION ENGINE
# ══════════════════════════════════════════════════════════════════════════════

def run_generation(profile: TargetProfile) -> GenerationStats:
    global _last_stats
    stats = GenerationStats()
    stats.output_path = profile.output_path
    stats.dedup_mode  = profile.dedup_mode
    _stop_flag.clear()
    t_start = time.time()

    # ── Phase 1: Seeds ────────────────────────────────────────────────────────
    stop_ev = threading.Event()
    th = threading.Thread(target=spinner, args=("Collecting seeds & keyboard walks...", stop_ev), daemon=True)
    th.start()
    seeds = collect_seeds(profile)
    if profile.use_keyboard:
        seeds |= generate_keyboard_seeds()
    stop_ev.set(); th.join()
    stats.seeds_count = len(seeds)
    ok(f"Seeds collected: {color(len(seeds), C.CYAN)}")

    # ── Phase 2: Combos ───────────────────────────────────────────────────────
    stop_ev2 = threading.Event()
    th2 = threading.Thread(target=spinner, args=("Building combinations...", stop_ev2), daemon=True)
    th2.start()
    combos = generate_combos(seeds, profile)
    stop_ev2.set(); th2.join()
    stats.combos_count = len(combos)
    ok(f"Combo base built: {color(len(combos), C.CYAN)}")

    # ── Phase 3: Markov ───────────────────────────────────────────────────────
    markov_words: set[str] = set()
    if profile.use_markov and len(seeds) >= 3:
        stop_ev3 = threading.Event()
        th3 = threading.Thread(target=spinner, args=("Training Markov chain...", stop_ev3), daemon=True)
        th3.start()
        mc = MarkovChain(order=2)
        word_list = [s for s in seeds if not s.isdigit()]
        mc.train(word_list)
        for seed in word_list[:30]:
            for length in range(profile.len_min, min(profile.len_max + 1, 14)):
                markov_words |= mc.generate(length, [seed])
        stop_ev3.set(); th3.join()
        stats.markov_count = len(markov_words)
        ok(f"Markov candidates: {color(len(markov_words), C.CYAN)}")

    all_bases = seeds | combos | markov_words

    # ── Phase 4: Write ────────────────────────────────────────────────────────
    section("Generating Wordlist")
    nfo(f"Output  → {profile.output_path}")
    nfo(f"Format  → {profile.output_format.upper()}")
    nfo(f"Dedup   → {profile.dedup_mode}")
    nfo(f"Length  → {profile.len_min}–{profile.len_max} chars")
    if profile.max_words:
        nfo(f"Limit   → {profile.max_words:,} words")
    print()

    dedup   = make_deduplicator(profile)
    writer  = make_writer(profile)
    written = 0
    skipped = 0
    last_print = time.time()

    try:
        for base in all_bases:
            if _stop_flag.is_set():
                stats.stopped_early = True
                break

            for word in generate_mutations(base, profile):
                if _stop_flag.is_set():
                    stats.stopped_early = True
                    break
                if not (profile.len_min <= len(word) <= profile.len_max):
                    skipped += 1
                    continue
                if dedup.seen(word):
                    skipped += 1
                    continue
                dedup.add(word)
                writer.write(word)
                written += 1

                if profile.max_words and written >= profile.max_words:
                    stats.stopped_early = True
                    break

                now = time.time()
                if now - last_print >= 0.4:
                    last_print = now
                    rate = written / max(now - t_start, 0.001)
                    pct  = ""
                    print(
                        color("  [»] ", C.YELLOW) +
                        color(f"Generated: {written:>8,}", C.WHITE) +
                        color(f"  |  Rate: {int(rate):>7,}/s", C.CYAN) +
                        color(f"  |  Skipped: {skipped:,}", C.DIM) +
                        pct,
                        end="\r", flush=True
                    )

            if stats.stopped_early:
                break

    except PermissionError:
        err(f"Cannot write to: {profile.output_path}")
    except OSError as e:
        err(f"Write error: {e}")
    finally:
        writer.close()
        dedup.close()

    # Clear live line
    print(" " * 80, end="\r")

    stats.total_written = written
    stats.skipped       = skipped
    stats.duration_s    = time.time() - t_start
    _last_stats = stats
    return stats
