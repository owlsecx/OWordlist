from __future__ import annotations

import re
import unicodedata

LEET_MAP: dict[str, str] = {
    'a': '@', 'o': '0', 'i': '1', 's': '$', 'e': '3',
    't': '7', 'g': '9', 'b': '8', 'z': '2', 'l': '1',
    'h': '#', 'x': '%', 'u': 'ü', 'A': '4', 'O': '0',
}
LEET_FULL: dict[str, str] = {
    'a':'@','e':'3','i':'1','o':'0','s':'$','t':'7','g':'9',
    'b':'8','z':'2','l':'1','h':'#','A':'4','E':'3','I':'1',
    'O':'0','S':'$','T':'7','G':'9','B':'8','Z':'2','L':'1',
}

YEARS     = ["2020","2021","2022","2023","2024","2025","2026",
             "20","21","22","23","24","25","26","1990","1991",
             "1992","1993","1994","1995","1996","1997","1998","1999",
             "2000","2001","2002","2003","2004","2005","2006","2007",
             "2008","2009","2010","2011","2012"]
SPECIALS  = ["!","@","#","$","%","^","&","*","_",".","?","-","+","~"]
NUM_SUFFS = ["1","12","123","1234","12345","123456","007","0","99",
             "69","01","2024","2025","2026","111","000","321","666","777","88","9"]
PADDINGS  = ["!","!!","!!!","1","11","111","123","@","@!","_","__","...","#","##"]

# Common keyboard walks
KB_WALKS  = [
    "qwerty","qwert","qwer","asdf","asdfgh","zxcvbn","qwertyuiop",
    "1234567890","123456","12345678","pass","password","abc","abcd","abcde",
    "1q2w3e","1q2w3e4r","!@#$%","qazwsx","wsxedc","4rfvbgt",
]

def leet_partial(word: str) -> str:
    """Replace only common leet chars."""
    return "".join(LEET_MAP.get(c, c) for c in word)

def leet_full(word: str) -> str:
    """Replace all possible leet chars."""
    return "".join(LEET_FULL.get(c, c) for c in word)

def normalize(s: str) -> str:
    s = (s or "").strip()
    # Transliterate accented chars to ASCII
    try:
        s = unicodedata.normalize("NFD", s)
        s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    except Exception:
        pass
    return s.replace(" ", "")

def reverse_word(w: str) -> str:
    return w[::-1]

def double_word(w: str) -> str:
    return w + w

def title_case_variants(w: str) -> list[str]:
    parts = re.findall(r'[A-Za-z]+|\d+', w)
    if len(parts) > 1:
        return [p.capitalize() for p in parts]
    return []
