<h1 align="center">🦉 OWordlist</h1>

<p align="center"><b>Hybrid Intelligent Wordlist Engine</b><br/>
OSINT profile · seeds · mutations · combos · keyboard walks · Markov · rules · dedup · hashcat</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OPass-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OPass"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 2.0.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OWordlist/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** OWordlist generates candidate wordlists for
> password-strength auditing of systems and accounts you own or are explicitly
> authorised to test. You are solely responsible for how you use it.

## 📌 Overview

OWordlist builds **targeted candidate wordlists** from a profile of a target —
the kind of personal facts people actually base passwords on (names, dates,
places, pets, teams, keywords …). It collects **seeds** from that profile, then
expands them with **leet** substitutions, **case** and **title** variants,
reverse/double transforms, **numeric and special affixes**, **padding** and
**keyboard walks**, combines keywords, and can layer a **Markov** model trained
on the seeds — all driven by a pluggable **rule engine**.

Generation streams through a chosen **deduplicator** (in-memory or a Bloom
filter for huge runs) to a **writer** (plain text, gzip, or hashcat format),
honouring length and count limits. It also **analyses** a target profile's
strength and an existing wordlist's composition, and offers **merge** and
**filter** utilities, with per-run **generation statistics**.

## 💭 Why I built this

Generic wordlists are enormous and still miss the one password that actually
matters, because real passwords are personal — a kid's name and a birth year,
the dog plus a `!`. For an authorised audit I wanted an engine that starts from
what I know about the target and expands it the way people actually mangle
passwords, while staying streaming-friendly (bloom dedup, gzip/hashcat output)
so it scales without eating all my RAM.

## ✨ Features

- **OSINT profile** — rich field set, loadable/savable JSON profiles
- **Seeds** — profile + keyword seed collection, keyboard-walk seeds
- **Mutations** — leet (partial/full), case/title, reverse/double, affixes, padding
- **Combos** — keyword combination generation
- **Markov** — optional Markov-chain candidate generation
- **Rule engine** — pluggable transformation rules
- **Dedup** — in-memory or Bloom-filter deduplication
- **Writers** — plain text, gzip, hashcat format
- **Analysis** — profile-strength scoring and wordlist composition analysis
- **Utilities** — merge and filter existing wordlists; generation statistics
- **Preview / dry-run** — estimate the total candidate count and show sample lines without writing a file (`--preview [N]`)
- Interactive menu and full CLI, with an offline self-test

## ⚙️ Requirements

- **OS:** Linux (Debian / Owl OS / Ubuntu / Kali / Arch)
- **Python:** 3.8+
- **Python packages:** `cryptography`

## 📥 Install

```bash
git clone https://github.com/owlsecx/OWordlist.git
cd OWordlist
pip install .           # installs the `OWordlist` command
# or: python3 -m owordlist
```

Local profile storage requires the cryptography package.

## 🚀 Usage

```bash
OWordlist                                   # interactive menu
OWordlist --first-name alex --birth-year 1995 --pet-name rex -o wl.txt
OWordlist --profile target.json --markov --format hashcat -o wl.hc
OWordlist --keywords acme,london --max-words 500000 --dedup bloom -o wl.txt
OWordlist --analyze existing.txt            # analyse a wordlist
OWordlist --first-name alex --birth-year 1995 --preview 20   # dry-run: estimate + samples
OWordlist --version
```

## 🗂️ Project layout

A Python package (`owordlist/`): `colours`, `ui`, `fields`, `profile`,
`transforms`, `rules`, `seeds`, `mutations`, `combos`, `markov`, `dedup`,
`writers`, `generation`, `analysis`, `interactive`, `help_text`, `menu`, `cli`,
`selftest` and `entry_point`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OWordlist/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).

## Local storage privacy

Newly saved profiles use an authenticated encrypted JSON envelope (Fernet).
Install `cryptography` when running directly from source. Existing plaintext
files remain readable and convert on their next save. Older releases cannot
read the encrypted files. Keep a separate secure backup of
`~/.local/share/owlsec-private/owordlist.key` before moving data or reinstalling.
Losing this key prevents recovery. The key is local to your Linux account.
Anyone with access to both the key and the file can read the contents.
Filenames, older copies and separate exports are outside this protection.
