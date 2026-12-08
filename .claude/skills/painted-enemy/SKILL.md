---
name: painted-enemy
description: Turn the user's ChatGPT images of an enemy (briefs base, dressed, torn, almost bare) into painted card stages with a code-drawn bare stage C and mosaic. Use when the user sends a new enemy stage image, asks for a bare/censored stage, or asks for ChatGPT prompts for a new enemy.
---
# Painted enemy stages (Bara Depths)

## Workflow
1. The user pastes our English prompts into ChatGPT and sends images back one stage at a time. Attach `web/art/ecard/wchub_A.webp` as the style reference. Prompt examples: `docs/portrait/prompts_wsumo.md`.
2. Rules for every prompt: standing **facing the viewer straight on**, same wide stance, "keep everything else the same", small black briefs on the base (with a clear bulge). ChatGPT refuses nude or suggestive edits, so those are made in code.
3. Save each image as `art/src/<id>/<name>.webp` (`base_briefs`, `dressed`, `torn1`, `torn2`, extra stages like `torn2_hold`). Real transparent PNGs keep their own alpha; white-background images are cut out.
4. Add or edit the enemy in `CFG` of `tools/enemy_stages.py`: `T` (align transforms; usually `{}` for same-pose edits), `stages` (A, A1, A2, ..., C), `ref` (skin-match stage), `nomatch` (('C',)), `fit` (for images with another framing), `bare` (`box` = area where the briefs are painted out, `dim` darkens the painted crotch, `organ`), `W` 560.
5. Run `python3 tools/enemy_stages.py <id>`; outputs `web/art/ecard/<id>_<stage>.webp`.
6. Build a sheet (stages side by side on dark grey) in `docs/portrait/`, look at it and a zoom of the crotch, fix, then log in CLAUDE.md, commit and push.

## Bare stage C and mosaic (user's rules)
- Mosaic only, no SECRET bar. Organ drawn by `paint_censor.organ_mosaic`: hanging, thick and big for a bara man, cells coarse (about 3.5% of picture width = 36 px on 1024), head a little redder (`htint`), colours from his own skin.
- `hair_up=(rx, ry, oy)` adds a dark pubic block above the root that is mosaicked too: it hides where the briefs were painted out and covers the case where ChatGPT drew no hair.
- No stray straps left; skin around the mosaic stays sharp; check that no pale arc of the old briefs shows.

## Check list
- Stages align (feet, chains, face), same size.
- Cut-out edges clean on a dark background.
- Reply in Thai, give model tip (Opus for judging anatomy and beauty, Sonnet for running the tool), and the launcher link.
