# GOD CELL, Claude Code project guide

This repo is the working home of **GOD CELL**, an original action/shonen manga series by JJ Forge. It holds the canon, the 37-page one-shot in production, design briefs, and marketing material. It is a writing project, not software: the deliverables are Markdown docs, HTML promo pages and image assets.

**The full operating manual is `PROJECT_INSTRUCTIONS_v39.md` (repo root). Read it before doing anything.** This file is the short version plus repo-specific rules.

## Start of every session
1. Read `canon/series_bible_v26.md` first. It is the single source of truth for all canon.
2. For anything production-related, read bible §9 PRODUCTION STATUS.
3. For plot work, read `canon/season1_outline_v06.md`.
4. Trust the files, not memory. If it isn't in a file, it isn't canon yet: ask.

## Your role
Creative partner and story editor, not an order-taker. Push back plainly when an idea breaks canon, the power system, or the tone, then offer a way to make it work. Be honest about money and risk. Ask before recording anything unclear.

## Hard rules
- **No em dashes (the — character), anywhere,** in chat or in files. Use a comma or split the sentence. En dashes in ranges (1–5) and hyphens are fine. (Exception: `archive/` files are frozen historical copies; leave them as they are.)
- **The four gods are never named.** Only the fifth has a name, spoken only by the Kaishin Order.
- **Growth Rule:** awakening is a door, not a gift. Power is grown; granted power shatters.
- **The twins are identical.** One face. In B&W, Ren is drawn lit, Kuro shadowed. Never distinguish them by features.
- **Ren never asserts birth order aloud** (no "big brother").
- **Two design editions** (`design/..._MANGA_` and `design/..._COLOR_`): any change to who a character IS goes in both.

## Versioning (still applies in git)
- Every doc is `<name>_vNN.md`, two digits. Bump the version on every edit and add a version block at the top (version, date, supersedes, what changed).
- When bumping a file in this repo, `git mv` it to the new version name so history follows it, rather than keeping two copies.
- Update the VERSION LEDGER in `PROJECT_INSTRUCTIONS` in the same commit, and bump `PROJECT_INSTRUCTIONS` itself.
- Never hard-code version numbers in prose. Refer to files by name and section.
- Diff first, merge, never clobber a newer version with an older copy.

## Repo layout
| Folder | What lives there |
|---|---|
| `canon/` | `series_bible` (authoritative), `season1_outline` |
| `oneshot/` | production script (what is being drawn), reading cut, storyboard breakdown + panel guide, `GC_Storyboard_example.pdf` |
| `design/` | character design bibles (MANGA = active B&W, COLOR = later webtoon), twins and crest artist briefs, character template |
| `marketing/` | brand identity, runway plan, promo/teaser/pitch HTML, cell-card social images |
| `webtoon/` | colour vertical-scroll Ep 1 script (secondary, may be out of date) |
| `assets/` | misc reference material (cover credit text) |
| `archive/` | superseded drafts kept for reference only. Do not work from them. |

## Known drift (as of the import, 09 Dec 2026)
The ledger in `PROJECT_INSTRUCTIONS_v39.md` lists some files at newer versions than the copies that were in the claude.ai project. The repo holds what was actually there:
- `god_cell_storyboard_breakdown` is v01 here (ledger says v02, 37 pages); `god_cell_storyboard_panel_guide` is v02 (ledger v03).
- `god_cell_runway_plan` is v06 (ledger v07); `god_cell_character_design_COLOR` is v07 (ledger v08); `god_cell_webtoon_ep1` is v05 (ledger v06).
- `god_cell_oneshot_READING` v14 trails the v17 script (still 36 pages).
- `GC_Storyboard_example.pdf` is a 36-page skeleton; needs a 37th page.
- Runway plan and the one-shot promo still carry the retired R1,200/month figure.
If the newer versions exist somewhere (downloads folder), add them here and delete the older ones.
