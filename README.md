# ✍️ Essay a Week

Part of the Omega Home Library, Scholar Shelf (ages 13 and up), by Omega Games. A Grok Bot template that brings a writer one essay prompt a week, tied to a short passage from a classic essay, with an outline helper, a mid-week draft check-in and a revision checklist. The writer does the writing; the bot coaches and never writes the essay.

## What the bot loads
- `plans/essays.json`: the 24-week plan. Raw URL: https://raw.githubusercontent.com/Play-Omega-Games/essay-a-week/main/plans/essays.json

## The plan
- 24 weeks in a mixed rotation: 8 persuasive, 8 reflective and 8 compare weeks (Bacon and Emerson side by side).
- Each week: a title, one or two model passages (author, essay, excerpt word for word, an original plain-words note, a read link), an original prompt, a "Go deeper" line for older writers, two outline starter questions, the skill practiced and one week-specific revision item.
- `meta`: outline steps by essay type, the check-in questions, the revision checklist, length goals (300, 500, 800 words), the sources line, the rights records and the Next shelf picks.

## Sources and rights
- Francis Bacon, Essays or Counsels, Civil and Moral (1625), Project Gutenberg eBook #575.
- Ralph Waldo Emerson, Essays, First Series (1841), Project Gutenberg eBook #2944.
- Both catalog records state "Public domain in the USA." (checked by `scripts/check_links.py` from each book's RDF record). Excerpts are short and quoted word for word. Prompts, notes and helpers are original to Omega Games.

## Build and check
```
python3 scripts/check_links.py --save-src   # fetch both texts live, check every excerpt word for word, every URL and the rights records
python3 scripts/build_plan.py                # scripts/build_plan.py -> plans/essays.json
python3 tests/test_plan.py                   # plan checks (each excerpt inside its named essay, rotation, fields, no em dashes)
python3 scripts/check_links.py --raw         # after the repo is pushed: the raw plan equals the local file
```

## License
Plan content: CC0 1.0. Code: MIT. See LICENSE.

Questions or ideas? Contact Omega Games at john@playomega.games.
