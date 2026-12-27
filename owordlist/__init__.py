# OWordlist — Hybrid Intelligent Wordlist Engine
# Lab-oriented custom wordlist generator. Builds candidate passwords from a
# target OSINT profile (names, dates, places, pets, keywords …) via seed
# collection, leet/case/affix mutations, keyword combinations, keyboard walks
# and a Markov model, with pluggable rule engine, deduplication (memory / bloom)
# and writers (text / gzip / hashcat). Includes profile-strength and wordlist
# analysis, merge/filter utilities, and generation statistics.
# For authorized lab and password-audit use only.

__version__ = "2.0.0"
__author__  = "khaled.s.haddad"
__website__ = "owlsec.org"
__license__ = "GPL-3.0"
