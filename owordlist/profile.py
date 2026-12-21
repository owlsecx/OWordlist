from __future__ import annotations

import json
from pathlib import Path

from .fields import FIELDS
from .ui import err, now_str, ok

class TargetProfile:
    def __init__(self):
        self.data: dict[str, str]     = {k: "" for k, _ in FIELDS}
        self.len_min:        int       = 4
        self.len_max:        int       = 20
        self.use_upper:      bool      = True
        self.use_special:    bool      = True
        self.use_numbers:    bool      = True
        self.use_leet:       bool      = True
        self.use_combos:     bool      = True
        self.use_markov:     bool      = False
        self.use_patterns:   bool      = True
        self.use_keyboard:   bool      = True
        self.use_reverse:    bool      = True
        self.use_doubles:    bool      = True
        self.use_paddings:   bool      = True
        self.output_path:    str       = ""
        self.output_format:  str       = "txt"   # txt / lst / gz / hashcat
        self.dedup_mode:     str       = "memory" # memory / file / none
        self.max_words:      int       = 0        # 0 = unlimited
        self.custom_rules:   list[str] = []
        self.extra_keywords: list[str] = []
        self.created_at:     str       = now_str()
        self.name:           str       = ""

    def filled_fields(self) -> dict[str, str]:
        return {k: v for k, v in self.data.items() if v.strip()}

    def to_dict(self) -> dict:
        return {
            "name":           self.name,
            "created_at":     self.created_at,
            "data":           self.data,
            "len_min":        self.len_min,
            "len_max":        self.len_max,
            "use_upper":      self.use_upper,
            "use_special":    self.use_special,
            "use_numbers":    self.use_numbers,
            "use_leet":       self.use_leet,
            "use_combos":     self.use_combos,
            "use_markov":     self.use_markov,
            "use_patterns":   self.use_patterns,
            "use_keyboard":   self.use_keyboard,
            "use_reverse":    self.use_reverse,
            "use_doubles":    self.use_doubles,
            "use_paddings":   self.use_paddings,
            "output_format":  self.output_format,
            "dedup_mode":     self.dedup_mode,
            "max_words":      self.max_words,
            "custom_rules":   self.custom_rules,
            "extra_keywords": self.extra_keywords,
        }

    def save(self, path: str) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2, ensure_ascii=False),
                              encoding="utf-8")
        ok(f"Profile saved → {path}")

    def load(self, path: str) -> bool:
        try:
            obj = json.loads(Path(path).read_text(encoding="utf-8"))
            self.name           = obj.get("name", "")
            self.created_at     = obj.get("created_at", "")
            self.data           = obj.get("data", self.data)
            self.len_min        = obj.get("len_min", 4)
            self.len_max        = obj.get("len_max", 20)
            self.use_upper      = obj.get("use_upper", True)
            self.use_special    = obj.get("use_special", True)
            self.use_numbers    = obj.get("use_numbers", True)
            self.use_leet       = obj.get("use_leet", True)
            self.use_combos     = obj.get("use_combos", True)
            self.use_markov     = obj.get("use_markov", False)
            self.use_patterns   = obj.get("use_patterns", True)
            self.use_keyboard   = obj.get("use_keyboard", True)
            self.use_reverse    = obj.get("use_reverse", True)
            self.use_doubles    = obj.get("use_doubles", True)
            self.use_paddings   = obj.get("use_paddings", True)
            self.output_format  = obj.get("output_format", "txt")
            self.dedup_mode     = obj.get("dedup_mode", "memory")
            self.max_words      = obj.get("max_words", 0)
            self.custom_rules   = obj.get("custom_rules", [])
            self.extra_keywords = obj.get("extra_keywords", [])
            return True
        except Exception as e:
            err(f"Failed to load profile: {e}")
            return False
