"""Descriptions of HS codes for the coder inputs: every bare "Other" subheading gets its context, in every vintage (Round 1 version of PTA_11_15/_work/05c).

The HS files have no text for 5-digit groups, so a bare "Other" is described by what it excludes: the other subheadings of its 5-digit group (level 2, "- --") or of its heading (level 1, "- -"), e.g.
  284169: Other [salts of heading 2841, group 2841.6x, other than: potassium permanganate]
Texts by edition: HS1992 and HS1996 carry the group text inline ("Greasy :-- Shorn wool"); HS2002, HS2007, HS2012 do not; HS2017 and HS2022 word the whole good in one sentence, so nothing there is a bare "Other".
A code that is not a leaf of the vintage (an agreement's stray code of another edition) takes the text of the nearest edition, marked in the description.
In Round 1 05_build_coder_inputs.py describes every code through this class when it writes a file, so main() only checks that the files are enriched: a second run changes nothing.
README change 4 (real 5-digit group texts) has no source in the project: raised at C0; this exclusion text is the stand-in.

Run: /usr/local/bin/python3 -I _work/05c_enrich_other_texts.py
"""
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import AI, EDITIONS, hs_leaves, raw_texts, texts  # noqa: E402

MAX_SIB = 8


def clean(t):
    return re.sub(r'^\d+\s*-\s*', '', t).lstrip('- ').strip()


class Context:
    def __init__(self, ed):
        self.vintage = EDITIONS[ed]
        self.raw = raw_texts(ed)
        self.txt = texts(self.vintage)
        self.own = hs_leaves(ed)
        self.leaves = sorted(self.own)

    def bare(self, c):
        return bool(re.fullmatch(r'(?i)other\.?', self.txt.get(c, '')))

    def describe(self, c):
        t = self.txt.get(c, '')
        if c not in self.own and len(c) == 6:
            return f'{t} [code not in {self.vintage}: text of another HS version]' if t else f'[code in no HS version; heading {c[:4]}: {self.txt.get(c[:4], "")}]'
        if not self.bare(c):
            return t
        level2 = bool(re.match(r'^\d{6}\s*-\s*--', self.raw.get(c, '')))
        key = c[:5] if level2 else c[:4]
        sib = [k for k in self.leaves if k[:len(key)] == key and k != c and not self.bare(k)]
        head = self.txt.get(c[:4], '').rstrip('.')
        head = head if len(head) <= 70 else head[:67] + '...'
        names = [self.txt[k] if len(self.txt[k]) <= 50 else self.txt[k][:47] + '...' for k in sib[:MAX_SIB]]
        more = f' and {len(sib) - MAX_SIB} more' if len(sib) > MAX_SIB else ''
        grp = f', group {c[:4]}.{c[4]}x' if level2 else ''
        return (f'Other [{head}{grp}, other than: {"; ".join(names)}{more}]' if names else f'Other [{head}{grp}]')


def main():
    bad = 0
    for f in sorted((AI / 'input').glob('*.csv')):
        d = pd.read_csv(f, dtype=str, keep_default_na=False)
        cols = [c for c in d.columns if c in ('input_description', 'output_description', 'input_codes', 'output_codes')]
        bad += int(d[cols].apply(lambda s: s.str.contains(r'(?:^|\| |: )Other\.?(?: ;|$)', regex=True)).any(axis=1).sum())
    print(f'rows with a bare "Other" left in the coder inputs: {bad}')
    sys.exit(0 if bad == 0 else 1)


if __name__ == '__main__':
    main()
