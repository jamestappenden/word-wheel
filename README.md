# Word Wheel

A swipe-to-spell crossword game for phones, made for Mum and the family.

Play it at **https://jamestappenden.github.io/word-wheel/**

## How to play

Drag a finger across the letters in the wheel to spell a word, then lift your finger. Words that fit the crossword fill in the grid. Fill every word to finish the level.

- Words that aren't in the grid still count as **bonus words**. Every 3 bonus words earns a hint.
- A **hint** 💡 reveals one letter in the grid. Everyone starts with 2.
- **Shuffle** 🔀 mixes up the wheel to help you see new words.
- The ☰ menu turns sound on or off, restarts a level or jumps to any level.

## Features

- 630 levels that get harder slowly: 5 letters for levels 1–60, 6 letters for 61–230 and 7 letters from 231
- Progress saves on each phone
- Works offline and installs to the home screen like an app

## Install on a phone

1. Open the link above in Chrome (Android) or Safari (iPhone).
2. Android: tap the ⋮ menu, then **Add to Home screen** or **Install app**. iPhone: tap Share, then **Add to Home Screen**.

## How it's built

Plain HTML, CSS and JavaScript with no frameworks. All the levels are inside `index.html`, so the game works offline.

| Path | What it is |
| --- | --- |
| `index.html`, `sw.js`, `manifest.webmanifest`, `icon-*.png` | The live site, built from `src/`. Don't edit these by hand. |
| `src/template.html` | The game's page, styles and script |
| `src/levels.json` | All the levels: wheel letters, crossword layout and accepted bonus words |
| `src/make_levels.py` | Makes `levels.json` from word lists |
| `src/build.py` | Builds the site files and holds the version number |

### Making a change

```sh
pip install -r requirements.txt
# to change the levels: edit and run python3 src/make_levels.py
# to change the game: edit src/template.html
# bump VERSION in src/build.py
python3 src/build.py
```

Then add an entry to [CHANGELOG.md](CHANGELOG.md), commit, tag the release (for example `git tag v1.0.1`) and push with tags. GitHub Pages updates within a few minutes.

### Word lists

Levels are built from the [english-words](https://pypi.org/project/english-words/) lists (web2 and GCIDE), ranked with [wordfreq](https://github.com/rspeer/wordfreq). Crossword words are common everyday words, with names, abbreviations and offensive words removed. Australian spellings are preferred.

## Credits

- Word lists from [english-words](https://pypi.org/project/english-words/) and word frequencies from [wordfreq](https://github.com/rspeer/wordfreq)
