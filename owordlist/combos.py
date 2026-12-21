from __future__ import annotations

import itertools

from .profile import TargetProfile
from .transforms import YEARS, normalize

def generate_combos(seeds: set[str], profile: TargetProfile) -> set[str]:
    combos: set[str] = set()
    if not profile.use_combos:
        return combos

    word_seeds = sorted(
        [s for s in seeds if not s.isdigit() and 1 < len(s) <= 20],
        key=len
    )
    num_seeds  = [s for s in seeds if s.isdigit() and len(s) <= 6]
    seps       = ["", "_", ".", "-", "@", "+"]

    # Build expanded year set from birth year
    extra_years = set(YEARS)
    by = normalize(profile.data.get("birth_year", ""))
    if by.isdigit() and len(by) == 4:
        extra_years.add(by)
        extra_years.add(by[-2:])
        extra_years.add(by[:2])

    # word + word pairs (limit to first 14 words for performance)
    limited = word_seeds[:14]
    for a, b in itertools.permutations(limited, 2):
        for sep in seps:
            combos.add(f"{a}{sep}{b}")
            combos.add(f"{a.lower()}{sep}{b.lower()}")
            if profile.use_upper:
                combos.add(f"{a.capitalize()}{sep}{b}")
                combos.add(f"{a.capitalize()}{sep}{b.capitalize()}")
            # With special suffix
            if profile.use_special:
                combos.add(f"{a.capitalize()}{sep}{b}!")
                combos.add(f"{a.lower()}{sep}{b.lower()}@1")

    # word + year
    for a in word_seeds[:20]:
        for y in extra_years:
            combos.add(f"{a}{y}")
            combos.add(f"{a.lower()}{y}")
            for sep in ["", "_", "@", ".", "-"]:
                combos.add(f"{a}{sep}{y}")
                combos.add(f"{a.lower()}{sep}{y}")
            if profile.use_upper:
                combos.add(f"{a.capitalize()}{y}")
                combos.add(f"{a.capitalize()}{y}!")
            if profile.use_special:
                combos.add(f"{a.lower()}{y}@")
                combos.add(f"{a.lower()}{y}!")

    # word + num_seed
    for a in word_seeds[:15]:
        for n in num_seeds:
            for sep in ["", "_", "@", "."]:
                combos.add(f"{a}{sep}{n}")
                combos.add(f"{a.lower()}{sep}{n}")
            if profile.use_upper:
                combos.add(f"{a.capitalize()}{n}")
            if profile.use_special:
                combos.add(f"{a.capitalize()}{n}!")

    # Three-word combos (limited)
    if len(word_seeds) >= 3:
        triples = list(itertools.permutations(word_seeds[:6], 3))[:60]
        for a, b, c in triples:
            combos.add(f"{a}{b}{c}")
            combos.add(f"{a.capitalize()}{b.lower()}{c.lower()}")
            combos.add(f"{a}_{b}_{c}")

    return combos
