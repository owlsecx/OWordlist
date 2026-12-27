from __future__ import annotations

import argparse
import sys
from datetime import datetime

from .analysis import analyze_wordlist
from .fields import FIELDS
from .generation import run_generation
from .menu import main_menu
from .preview import preview_generation, render_preview
from .profile import TargetProfile
from .selftest import run_self_test

def cli_mode(args: argparse.Namespace) -> None:
    """Non-interactive CLI for scripting / pipeline use."""
    profile = TargetProfile()

    if args.profile:
        if not profile.load(args.profile):
            sys.exit(1)
    else:
        # Build profile from CLI args
        field_map = {k: k for k, _ in FIELDS}
        for key in field_map:
            val = getattr(args, key, None)
            if val:
                profile.data[key] = val

    if args.output:
        profile.output_path = args.output
    if not profile.output_path:
        profile.output_path = f"wordlist_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

    if args.format:
        profile.output_format = args.format
    if args.min_len:
        profile.len_min = args.min_len
    if args.max_len:
        profile.len_max = args.max_len
    if args.max_words:
        profile.max_words = args.max_words
    if args.dedup:
        profile.dedup_mode = args.dedup
    if args.no_upper:
        profile.use_upper = False
    if args.no_leet:
        profile.use_leet = False
    if args.no_numbers:
        profile.use_numbers = False
    if args.no_special:
        profile.use_special = False
    if args.no_combos:
        profile.use_combos = False
    if args.markov:
        profile.use_markov = True
    if args.keywords:
        profile.extra_keywords = args.keywords.split(",")

    if not any(profile.filled_fields().values()) and not profile.extra_keywords:
        print("[✘] No data provided. Use --profile or field arguments.", file=sys.stderr)
        sys.exit(1)

    if getattr(args, "preview", None) is not None:
        render_preview(preview_generation(profile, sample=max(1, args.preview)))
        return

    stats = run_generation(profile)
    print(f"\n[✔] Done — {stats.total_written:,} words → {profile.output_path}")
    print(f"    Duration: {stats.duration_s:.2f}s | Rate: {int(stats.rate()):,} w/s")


# ══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def _build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="owordlist",
        description="OWordlist v2.0.0 — Hybrid Intelligent Wordlist Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  owordlist                                  # interactive menu
  owordlist --profile target.json -o out.txt # from saved profile
  owordlist --first-name ahmed --last-name k --birth-year 1995 -o a.txt
  owordlist --keywords "owl,hacker,linux" --markov -o kali.txt
        """
    )
    p.add_argument("--profile",      metavar="FILE", help="Load target profile JSON")
    p.add_argument("-o","--output",  metavar="FILE", help="Output file path")
    p.add_argument("--format",       choices=["txt","lst","gz","hashcat"], default="txt")
    p.add_argument("--min-len",      type=int, default=4,  metavar="N")
    p.add_argument("--max-len",      type=int, default=20, metavar="N")
    p.add_argument("--max-words",    type=int, default=0,  metavar="N")
    p.add_argument("--dedup",        choices=["memory","bloom","none"], default="memory")
    p.add_argument("--keywords",     metavar="K1,K2", help="Comma-separated extra keywords")
    p.add_argument("--markov",       action="store_true", help="Enable Markov generation")
    p.add_argument("--no-upper",     action="store_true")
    p.add_argument("--no-leet",      action="store_true")
    p.add_argument("--no-numbers",   action="store_true")
    p.add_argument("--no-special",   action="store_true")
    p.add_argument("--no-combos",    action="store_true")
    p.add_argument("--preview",      nargs="?", type=int, const=20, metavar="N",
                   help="Dry-run: estimate total candidates + show N samples (no file written)")
    p.add_argument("--analyze",      metavar="FILE", help="Analyze an existing wordlist")
    p.add_argument("--version",      action="version", version="OWordlist v2.0.0 — owlsec.org")
    p.add_argument("--self-test",    action="store_true", help="Run offline self-test and exit")
    p.add_argument("--lab",          action="store_true", help="Acknowledge lab/authorized wordlist generation")

    # OSINT field shortcuts
    for key, label in FIELDS:
        flag = "--" + key.replace("_", "-")
        p.add_argument(flag, metavar="VALUE", dest=key, help=f"Set {label}")

    return p


def main() -> None:
    parser = _build_arg_parser()
    args   = parser.parse_args()

    if getattr(args, 'self_test', False):
        raise SystemExit(run_self_test())

    # Standalone --analyze mode
    if args.analyze:
        analyze_wordlist(args.analyze)
        return

    # Detect CLI mode: any OSINT field or --profile was passed
    is_cli = bool(
        args.profile or args.keywords or args.output or
        getattr(args, "preview", None) is not None or
        any(getattr(args, k, None) for k, _ in FIELDS)
    )

    if is_cli:
        cli_mode(args)
    else:
        main_menu()
