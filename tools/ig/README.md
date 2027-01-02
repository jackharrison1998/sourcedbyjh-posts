# tools/ig

Text checks used by the Sunday content build. Adapted from Jake Schincariol's MIT-licensed instagram-agent-skill (see LICENSE). Standard library only, no network.

- `python3 humanize.py draft.txt -o clean.txt --report` strips em dashes, slop words and invisible characters, flags structural tells
- `python3 detect.py draft.txt clean.txt` scores before and after (PASS needs 70+ overall, no check under 55)
- `python3 caption.py caption.txt` shows the first 125 characters the feed shows and lints the caption (recognises "DM SOURCE CODE" as the ask)
- `python3 hookscore.py hooks.txt` ranks hook options, one per line (flags "stop scrolling", emoji in the hook, greetings)
- `python3 beats.py script.txt --target 12 --wpm 180` times on-screen text lines and flags a hook over 3 seconds
