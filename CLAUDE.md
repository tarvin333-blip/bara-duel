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
- **Model tips (save the user's quota):** at each step tell the user which model fits. Opus = new systems, balance design, story/scenes, judging beauty/proportions/anatomy, hard bugs. Sonnet = coding an approved spec, running sims/Playwright, screenshots, number tweaks, commit and notes. Say when it is safe to switch to Sonnet and when to come back to Opus, giving the exact command (`/model claude-sonnet-5-5` or `/model claude-opus-5-5`; Claude cannot switch). When asking the user several questions, end the message with which model to answer on. Before a hand-off to Sonnet, write the approved spec into this file so Sonnet can code from it.
- All access is allowed; no need to ask for permission to read or run things.
- PixelLab (`art/pl.py`, `env PIXELLAB_KEY=proxy-injected`): be frugal, show the plan and get approval before generating, one stage at a time, and check proportions and anatomy before showing.
- Daily automated updates may generate PixelLab sprites or effect sprites only (max 30 gens/day), saved as proposals in `art/proposals/<date>/` and sent to the user; nothing goes into the game until the user approves.
- Do not use other artists' art or copy other games' assets. Reference images are for proportion and size only.
- Do not delete old art without asking.
- **Artifact link**: the launcher artifact "Bara Depths" (slug `48fd1aa7-f3e5-461e-adba-147f566e138b`, https://claude.ai/artifact/A1kaYy81sNgkUJDVphmviE) links to the game on GitHub Pages. After pushing game changes, add them to its "ล่าสุดในเกม" list (edit_version) and always give the user the artifact link in the reply.
- Commit and push to the session branch. Do not open PRs unless asked. Leave no untracked files (a stop hook checks).

## Game scope
- Six playable heroes only: ben, tiger, jay, dave, ming, singh (`CORE` in `web/depths/index.html`). Other characters are shelved in `S.bench`, not deleted.
- A fallen hero rests one expedition instead of dying.
- The gate (ประตูมิติ) is an artifact gacha using the 16 Loy Krathong relics (`web/art/arts/`).
- Quests (ปุ่ม "เควส"): a tutorial chain, plus private scenes for each hero at Lv4 and Lv8 (`HMS`).

## Ideas waiting (agreed in chat, not built yet)
- **Bond system rework**: pair perks DONE (see Daily log 2026-12-06). Lv8 cap, hero roles and skill paths DONE (Daily log 2026-12-06 part 2).
- **Lovecraftian cosmic horror** (user likes it; answers still pending on: tone = sexy-fun with horror cutting in vs. dark throughout; a new "dread/หวาดผวา" meter vs. text and visuals only; whether Vael (วาเอล) is the villain or a victim). Ideas: deeper floors that do not match the map, unreadable carvings, sounds from below; Vael's relics from many eras are being pulled up by something under the tower and the gate is a crack; low light reveals things (shadows in rooms just passed, heroes staring at what the player cannot see); dread lowered at camp and by bonded pairs; forbidden artifacts with strong power that cost dread; faceless or too-large enemies. Ask the user the three questions before building the mechanic.
- **Chibi map sprites**: the user likes the cute big-head style (proportion reference only, never copy). PixelLab test `art/chars/benmini2_0.png` (48x64, no style image) worked well; code-drawn `ben_mini` was too plain. Next: Ben walk (4 directions) / attack / hurt frames, then the other five, then a map-walking mode. Pending answers: chibi only on the map or also in battle.
- **Other open offers**: delete the 14 old unused knife-era Tiger images (ask first); restore Dave's chest harness on his last battle stage; regenerate Tiger A (feet touch the canvas bottom) and Singh A1/B (head touches the top); artifact balance tuning.

## Daily log
- **2026-12-06**: Bond rework step 1. Added `DUO` table (15 pairs, perks by ♥ level, live only while the two stand adjacent) plus helpers `duoV/duoTeam/duoEach/duoPop`; hooks in damage, crit, acc, dodge, stun, mark, guard, heal, combo, fade and battle end. Old flat +5%/♥ removed; "แค้นแทน" kept. Hero sheet, camp bond list and the relationships screen show each pair's name and effect. Test: `node tools/duo_test.js 12` (all 15 pairs × 3 levels resolve, 12 auto battles, 0 page errors). Screenshots: `docs/duo_sheet.png`, `docs/duo_bonds.png`. Next: skill branches + free respec, per-hero roles (show draft first).
- **2026-12-06 (part 2)**: Lv8 cap, roles, skill paths. `XP_LV` now 9 entries (Lv8 = 90 XP); `hStats` uses effective level (Lv5-8 count half); `norm()` recomputes old saves' level. `ROLE` (6 passives) and `PATHS` (2 paths per hero, tiers at Lv3/5/8, `pathFlag`/`pf` for battle flags, `kit()` applies path patches after gym tiers). Free respec: hero sheet button (`pathPick`) and a new camp action \"ปรับสายพัฒนา\" (costs 0). Light drain 25% slower with Singh (`lightK`), light shown rounded. Deviation from spec: Jay has no bleed skill in his kit (his ฝนลูกศร replaces แทงลูกศรสวน), so Jay path B tier 3 became \"ยิงธนูฉีกเสื้อและเลือดออก 3 รอบ\". Ming path B tier 2 turns ไอน้ำร้อน into a team heal (single target is lost). Tests: `node tools/path_test.js 40` and `node tools/duo_test.js 12` (0 problems, 0 page errors, 40/40 auto wins at Lv8 in the forge: Lv8 party may be too strong for areas 1-3, check balance with the user). Screenshots: `docs/path_sheet.png`, `docs/path_pick.png`.
- **2026-12-06 (part 3)**: Enemies scale with party level (approved). `areaExp(a)=(lv-1)*2+1`, `areaSp = max(0, (avg party lvl - expected)/2)`, `threatOf` (1-5 stars), `runSp()` cached in `RUN.sp` (0 for spar). `mkEnemy`/`mkThrall` use `area.lv + sp` (spd/crit/dodge/acc rounded). At sp>=2 the first non-thrall enemy of each fight is a captain (หัวหน้า, HP x1.3). Deviation: the extra cloth layer is only given when clothMax is 1; otherwise +5% prot (sprites for 3 layers may not exist). Gold and XP x(1+.15*sp). Stars + info line on the area picker (area buttons now stack name over stars) and in the battle HUD ("รอบ N · ภัย ★★★"). Test: `node tools/diff_test.js 20` (about 6 min; 16 cells, unit checks pass, 0 page errors). Result: every cell won 100% with random AI from full HP in a single fight (areas 1-4, expected level and Lv8), so the 85% / 70-80% targets cannot be measured with one fight; difficulty must be judged over a whole run. No constants tuned yet. Screenshots: `docs/threat_picker.png`, `docs/threat_battle.png`. Next (Opus): decide balance from full-run sims or play feel.
