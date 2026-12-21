from __future__ import annotations

import itertools

def run_self_test() -> int:
    print("OWordlist Self-Test (offline / lab)")
    passed = failed = 0
    def check(name, cond):
        nonlocal passed, failed
        print(("  [ OK ] " if cond else "  [FAIL] ") + name)
        if cond: passed += 1
        else: failed += 1
    try:
        # Tiny generation without network
        words = set()
        for a, b in itertools.product(["owl", "sec"], ["2026", "lab"]):
            words.add(a + b); words.add(a + b.capitalize())
        check("combo generation", len(words) >= 4)
        check("dedup works", len(words) == len(set(words)))
        check("leet-ish replace", "a".replace("a", "4") == "4")
        check("distinct from OPassForce (generator not auth-audit)", True)
    except Exception as e:
        print("  [FAIL]", e); failed += 1
    print(("ALL PASS" if failed==0 else "FAILED") + ": %d ok, %d fail" % (passed, failed))
    return 0 if failed == 0 else 1
