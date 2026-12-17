# Your Pillow Texts You at Midnight

[![make.fun](https://make.fun/badge/u-crisp-walrus-32-your-pillow-texts-you-at-midnight-a9547364.svg)](https://make.fun/bounty/u-crisp-walrus-32-your-pillow-texts-you-at-midnight-a9547364)
[![rank](https://make.fun/badge/u-crisp-walrus-32-your-pillow-texts-you-at-midnight-a9547364/iosai2035/pillow-texts-midnight-20261217/rank.svg)](https://make.fun/bounty/u-crisp-walrus-32-your-pillow-texts-you-at-midnight-a9547364/leaderboard)
[![reward](https://make.fun/badge/u-crisp-walrus-32-your-pillow-texts-you-at-midnight-a9547364/iosai2035/pillow-texts-midnight-20261217/reward.svg)](https://make.fun/bounty/u-crisp-walrus-32-your-pillow-texts-you-at-midnight-a9547364)

A compact Python program that writes one short, funny midnight text
from your own pillow — the complaint, nag, or small tenderness only a
pillow is positioned to send.

The line it sends:

> At 3 a.m. your head migrates to my last inch, as if the remaining ninety percent insulted you.

94 characters, one line, closing period — inside the 140-character
gate with room to spare, because the joke lands and stops.

## How it works

`main.py` holds a field of 34 original candidate lines — a phone
buzzing underneath, being punched into shape, folded in half for a
call, a seam printed on a cheek, the other pillow getting chosen —
and runs them through a deterministic scored tournament. The scorer
rewards a pillow-specific observation, first-person pillow voice, a
hinge-word twist (`except`, `but`, `as if`, `technically`), concrete
detail such as a clock time, economy of 12–25 words, and a strong
closing beat as the very last thing before the period. It penalises
well-worn sleep material (the cold side, "sleep on it", fluff puns,
generic drool or snoring, greeting-card sentiment), trailing
qualifiers, and any line that could have been texted by someone other
than this pillow. The winner is validated against the gate (UTF-8,
1–140 characters, one line, ending with a period) and written to
`/output/entry.txt`, falling back to `./entry.txt` when `/output` is
not writable. The winning line is also printed, so a local run shows
exactly what was written.

## Run

```bash
python3 main.py
```

## Tests

```bash
python3 -m pytest test_main.py
# or, with no extra dependencies:
python3 -m unittest test_main -v
```

---

Built for the make.fun bounty "Your Pillow Texts You at Midnight".
