from __future__ import annotations

from .profile import TargetProfile
from .rules import RuleEngine
from .transforms import NUM_SUFFS, PADDINGS, SPECIALS, YEARS, double_word, leet_full, leet_partial, reverse_word

def generate_mutations(word: str, profile: TargetProfile) -> set[str]:
    variants: set[str] = set()
    w = word.strip()
    if not w:
        return variants

    # Base
    variants.add(w)
    variants.add(w.lower())

    if profile.use_upper:
        variants.add(w.upper())
        variants.add(w.capitalize())
        if len(w) > 1:
            variants.add(w[0].upper() + w[1:].lower())
            # alternating case: hElLo
            alt = "".join(c.upper() if idx % 2 == 0 else c.lower()
                          for idx, c in enumerate(w))
            variants.add(alt)

    # Reverse
    if profile.use_reverse:
        rv = reverse_word(w)
        variants.add(rv)
        variants.add(rv.capitalize())

    # Double
    if profile.use_doubles:
        variants.add(double_word(w))
        variants.add(double_word(w.lower()))

    # Leet — partial
    if profile.use_leet:
        lt = leet_partial(w)
        variants.add(lt)
        variants.add(lt.lower())
        fl = leet_full(w)
        variants.add(fl)
        if profile.use_upper:
            variants.add(lt.capitalize())
            variants.add(lt.upper())
            variants.add(fl.capitalize())

    # Number suffixes
    if profile.use_numbers:
        for suf in NUM_SUFFS:
            variants.add(w + suf)
            variants.add(w.lower() + suf)
            if profile.use_upper:
                variants.add(w.capitalize() + suf)
            if profile.use_leet:
                variants.add(leet_partial(w) + suf)

        # Prefix numbers too
        for pre in ["1", "0", "00"]:
            variants.add(pre + w)
            variants.add(pre + w.lower())

    # Year suffixes
    for y in YEARS:
        variants.add(w + y)
        variants.add(w.lower() + y)
        if profile.use_upper:
            variants.add(w.capitalize() + y)

    # Special chars
    if profile.use_special:
        for sp in SPECIALS:
            variants.add(w + sp)
            variants.add(sp + w)
            variants.add(w.lower() + sp)
            if profile.use_upper:
                variants.add(w.capitalize() + sp)
            if profile.use_numbers:
                variants.add(w + sp + "123")
                variants.add(w.lower() + sp + "1")
                variants.add(w + sp + "2024")
            if profile.use_leet:
                variants.add(leet_partial(w) + sp)

    # Paddings
    if profile.use_paddings:
        for pad in PADDINGS:
            variants.add(w + pad)
            variants.add(pad + w)
            variants.add(w.lower() + pad)

    # Mixed combos: upper + number + special
    if profile.use_upper and profile.use_numbers and profile.use_special:
        for combo in ["!1","@123","#1","_123","!@#","_1","!","@1","$1"]:
            variants.add(w.capitalize() + combo)
        if profile.use_leet:
            lt = leet_partial(w)
            for combo in ["!", "@1", "_123", "!1"]:
                variants.add(lt.capitalize() + combo)

    # Pattern-based (common password patterns)
    if profile.use_patterns:
        # Word + 4-digit year
        for y in ["2024","2025","2023","1999","2000"]:
            variants.add(w.capitalize() + y + "!")
            variants.add(w.capitalize() + y + "@")
            variants.add(w.lower() + y)
        # Word surrounded
        variants.add(w.capitalize() + "123!")
        variants.add(w.lower() + "_" + w.lower())
        variants.add(w.capitalize() + "." + w.lower())
        # CamelCase with number
        if len(w) >= 3:
            variants.add(w.capitalize() + w[-1] + "1")
            variants.add(w[0].upper() + w[1:] + "01")

    # Custom rules
    for rule in profile.custom_rules:
        result = RuleEngine.apply(w, rule)
        if result:
            variants.add(result)

    return variants
