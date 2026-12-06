# Bara Depths: notes for Claude

The user is a 39-year-old gay architect who writes in Thai. Reply in Thai. Claude works as artist, writer and game developer and checks beauty and composition before showing anything.

## Censoring painted art (mosaic + SECRET bar)
- Censoring is part of the appeal: it makes a scene feel hotter, so it is used on purpose.
- The source paintings (generated elsewhere) have no genitals. The censor patch suggests there is something there.
- Draw the mosaic as a **shaft shape** in skin tone or dark, **with pubic hair around it**, at the crotch. It must read as a real organ hidden by the mosaic, not a smooth blank.
- Always add the **"SECRET" bar** over or next to the mosaic. Mosaic and bar always go together.
- Use it on any image where the crotch is bare. Images still covered by briefs, loincloth, jeans or a towel do not need it.
- Tool: `art/cards/mosaic.py` (stepped-ellipse grid mosaic). Censored examples: `web/art/paint/ben_s6-8`, `tiger_s8`, `ming_7`, `ming_8`.

## Standing rules
- **Model tips (save the user's quota):** at each step tell the user which model fits. Opus = new systems, balance design, story/scenes, judging beauty/proportions/anatomy, hard bugs. Sonnet = coding an approved spec, running sims/Playwright, screenshots, number tweaks, commit and notes. Say when it is safe to switch to Sonnet and when to come back to Opus (the user switches with `/model`; Claude cannot).
- All access is allowed; no need to ask for permission to read or run things.
- PixelLab (`art/pl.py`, `env PIXELLAB_KEY=proxy-injected`): be frugal, show the plan and get approval before generating, one stage at a time, and check proportions and anatomy before showing.
- Daily automated updates may generate PixelLab sprites or effect sprites only (max 30 gens/day), saved as proposals in `art/proposals/<date>/` and sent to the user; nothing goes into the game until the user approves.
- Do not use other artists' art or copy other games' assets. Reference images are for proportion and size only.
- Do not delete old art without asking.
- Commit and push to the session branch. Do not open PRs unless asked. Leave no untracked files (a stop hook checks).

## Game scope
- Six playable heroes only: ben, tiger, jay, dave, ming, singh (`CORE` in `web/depths/index.html`). Other characters are shelved in `S.bench`, not deleted.
- A fallen hero rests one expedition instead of dying.
- The gate (ประตูมิติ) is an artifact gacha using the 16 Loy Krathong relics (`web/art/arts/`).
- Quests (ปุ่ม "เควส"): a tutorial chain, plus private scenes for each hero at Lv4 and Lv8 (`HMS`).

## Ideas waiting (agreed in chat, not built yet)
- **Bond system rework**: DONE in part (see Daily log 2026-12-06): the 15 pair perks (`DUO` in `web/depths/index.html`) replace the flat +5%. Still waiting: skill branches per hero with free respec at camp, and a unique party role per hero (roles drafted: ben = front-line stun/bleed, tiger = crit/burst, dave = spray + mark, jay = ranged/dodge, ming = support/forget-heal/weaken, singh = tank/torch control). Draft the branches and show the user before coding.
- **Lovecraftian cosmic horror** (user likes it; answers still pending on: tone = sexy-fun with horror cutting in vs. dark throughout; a new "dread/หวาดผวา" meter vs. text and visuals only; whether Vael (วาเอล) is the villain or a victim). Ideas: deeper floors that do not match the map, unreadable carvings, sounds from below; Vael's relics from many eras are being pulled up by something under the tower and the gate is a crack; low light reveals things (shadows in rooms just passed, heroes staring at what the player cannot see); dread lowered at camp and by bonded pairs; forbidden artifacts with strong power that cost dread; faceless or too-large enemies. Ask the user the three questions before building the mechanic.
- **Chibi map sprites**: the user likes the cute big-head style (proportion reference only, never copy). PixelLab test `art/chars/benmini2_0.png` (48x64, no style image) worked well; code-drawn `ben_mini` was too plain. Next: Ben walk (4 directions) / attack / hurt frames, then the other five, then a map-walking mode. Pending answers: chibi only on the map or also in battle.
- **Other open offers**: delete the 14 old unused knife-era Tiger images (ask first); restore Dave's chest harness on his last battle stage; regenerate Tiger A (feet touch the canvas bottom) and Singh A1/B (head touches the top); artifact balance tuning.

## Daily log
- **2026-12-06**: Bond rework step 1. Added `DUO` table (15 pairs, perks by ♥ level, live only while the two stand adjacent) plus helpers `duoV/duoTeam/duoEach/duoPop`; hooks in damage, crit, acc, dodge, stun, mark, guard, heal, combo, fade and battle end. Old flat +5%/♥ removed; "แค้นแทน" kept. Hero sheet, camp bond list and the relationships screen show each pair's name and effect. Test: `node tools/duo_test.js 12` (all 15 pairs × 3 levels resolve, 12 auto battles, 0 page errors). Screenshots: `docs/duo_sheet.png`, `docs/duo_bonds.png`. Next: skill branches + free respec, per-hero roles (show draft first).
