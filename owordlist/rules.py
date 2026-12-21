from __future__ import annotations

from typing import Optional

class RuleEngine:
    """
    Supports a mini hashcat-compatible rule syntax subset:
      l  → lowercase      u  → uppercase     c  → capitalize
      r  → reverse        d  → duplicate     $X → append X
      ^X → prepend X      t  → toggle case   i<N><X> → insert X at pos N
      D<N> → delete at N  [  → delete first  ] → delete last
      {  → rotate left    }  → rotate right  s<X><Y> → replace X with Y
    """
    @staticmethod
    def apply(word: str, rule: str) -> Optional[str]:
        w = word
        i = 0
        try:
            while i < len(rule):
                ch = rule[i]
                if   ch == 'l': w = w.lower()
                elif ch == 'u': w = w.upper()
                elif ch == 'c': w = w.capitalize()
                elif ch == 'r': w = w[::-1]
                elif ch == 'd': w = w + w
                elif ch == 't': w = "".join(c.upper() if c.islower() else c.lower() for c in w)
                elif ch == '[': w = w[1:] if w else w
                elif ch == ']': w = w[:-1] if w else w
                elif ch == '{': w = w[1:] + w[0] if w else w
                elif ch == '}': w = w[-1] + w[:-1] if w else w
                elif ch == '$':
                    i += 1
                    if i < len(rule): w = w + rule[i]
                elif ch == '^':
                    i += 1
                    if i < len(rule): w = rule[i] + w
                elif ch == 's':
                    i += 1
                    if i + 1 < len(rule):
                        w = w.replace(rule[i], rule[i+1])
                        i += 1
                elif ch == 'i':
                    i += 1
                    if i + 1 < len(rule):
                        try:
                            pos = int(rule[i])
                            w = w[:pos] + rule[i+1] + w[pos:]
                            i += 1
                        except ValueError:
                            pass
                elif ch == 'D':
                    i += 1
                    if i < len(rule):
                        try:
                            pos = int(rule[i])
                            w = w[:pos] + w[pos+1:]
                        except ValueError:
                            pass
                i += 1
            return w or None
        except Exception:
            return None
