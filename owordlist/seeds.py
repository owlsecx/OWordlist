from __future__ import annotations

from .profile import TargetProfile
from .transforms import KB_WALKS, normalize

def collect_seeds(profile: TargetProfile) -> set[str]:
    seeds: set[str] = set()

    for val in profile.filled_fields().values():
        v = normalize(val)
        if v:
            seeds.add(v)
            seeds.add(v.lower())

    # Date fragments
    dd = normalize(profile.data.get("birth_dd", ""))
    mm = normalize(profile.data.get("birth_mm", ""))
    yy = normalize(profile.data.get("birth_year", ""))

    for x, cond in [(dd, dd.isdigit()), (mm, mm.isdigit())]:
        if cond:
            seeds.add(x.zfill(2))

    if dd.isdigit() and mm.isdigit():
        seeds.add(f"{dd.zfill(2)}{mm.zfill(2)}")
        seeds.add(f"{mm.zfill(2)}{dd.zfill(2)}")

    if yy.isdigit():
        seeds.add(yy)
        if len(yy) == 4:
            seeds.add(yy[-2:])
            seeds.add(yy[:2])

    if dd.isdigit() and mm.isdigit() and yy.isdigit():
        seeds.add(f"{dd.zfill(2)}{mm.zfill(2)}{yy}")
        seeds.add(f"{yy}{mm.zfill(2)}{dd.zfill(2)}")
        seeds.add(f"{dd.zfill(2)}{mm.zfill(2)}{yy[-2:]}")

    # Anniversary
    ann = normalize(profile.data.get("anniversary", ""))
    if ann.isdigit() and len(ann) >= 4:
        seeds.add(ann)
        seeds.add(ann[:4])
        seeds.add(ann[-4:])

    # Phone suffix
    ph = normalize(profile.data.get("phone_suffix", ""))
    if ph.isdigit() and 2 <= len(ph) <= 6:
        seeds.add(ph)

    # ZIP
    zp = normalize(profile.data.get("zip_code", ""))
    if zp and len(zp) <= 8:
        seeds.add(zp)

    # ID suffix
    ids = normalize(profile.data.get("id_suffix", ""))
    if ids and len(ids) <= 6:
        seeds.add(ids)

    # Extra keywords
    for kw in profile.extra_keywords:
        kw = normalize(kw)
        if kw:
            seeds.add(kw)
            seeds.add(kw.lower())

    # Keyboard walks (always included if option enabled)
    # (handled separately in generate_keyboard_seeds)

    return {s for s in seeds if s and len(s) >= 1}


def generate_keyboard_seeds() -> set[str]:
    return set(KB_WALKS)
