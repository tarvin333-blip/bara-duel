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
- Commit and push to the session branch. Do not open PRs unless asked. Leave no untracked files (a stop hook checks).

## Game scope
- Six playable heroes only: ben, tiger, jay, dave, ming, singh (`CORE` in `web/depths/index.html`). Other characters are shelved in `S.bench`, not deleted.
- A fallen hero rests one expedition instead of dying.
- The gate (ประตูมิติ) is an artifact gacha using the 16 Loy Krathong relics (`web/art/arts/`).
- Quests (ปุ่ม "เควส"): a tutorial chain, plus private scenes for each hero at Lv4 and Lv8 (`HMS`).

## Ideas waiting (agreed in chat, not built yet)
- **Bond system rework**: pair perks DONE (see Daily log 2026-12-06). Roles + skill paths + Lv8 APPROVED 2026-12-06, spec below, ready for Sonnet to code.
- **Lovecraftian cosmic horror** (user likes it; answers still pending on: tone = sexy-fun with horror cutting in vs. dark throughout; a new "dread/หวาดผวา" meter vs. text and visuals only; whether Vael (วาเอล) is the villain or a victim). Ideas: deeper floors that do not match the map, unreadable carvings, sounds from below; Vael's relics from many eras are being pulled up by something under the tower and the gate is a crack; low light reveals things (shadows in rooms just passed, heroes staring at what the player cannot see); dread lowered at camp and by bonded pairs; forbidden artifacts with strong power that cost dread; faceless or too-large enemies. Ask the user the three questions before building the mechanic.
- **Chibi map sprites**: the user likes the cute big-head style (proportion reference only, never copy). PixelLab test `art/chars/benmini2_0.png` (48x64, no style image) worked well; code-drawn `ben_mini` was too plain. Next: Ben walk (4 directions) / attack / hurt frames, then the other five, then a map-walking mode. Pending answers: chibi only on the map or also in battle.
- **Other open offers**: delete the 14 old unused knife-era Tiger images (ask first); restore Dave's chest harness on his last battle stage; regenerate Tiger A (feet touch the canvas bottom) and Singh A1/B (head touches the top); artifact balance tuning.

## Approved spec, not coded yet: Lv8, roles, skill paths
**Level cap 8** (Lv8 private scenes in `HERO_MS` were unreachable: max was Lv4).
- `XP_LV = [0, 4, 10, 18, 30, 42, 56, 72, 90]` (~7 XP per run; Lv8 ≈ 13 runs per hero).
- Stat growth in `hStats`: use effective level `ev = lvl <= 4 ? lvl : 4 + (lvl - 4) / 2` in place of `h.lvl` (round down where a whole number is needed), so Lv5-8 grow at half rate and stay sane against the Lv4 casino. Enemies do not scale with hero level.
- `norm()`: recompute `h.lvl = Math.min(XP_LV.length - 1, lvOf(h.xp))` so old saves capped at Lv4 catch up. Gym tiers `SKU_LV = [1, 3]` stay.
- Level-up scene and hero sheet should say when a path tier unlocks.

**Role passive** (always on from Lv0; shown on the hero sheet):
| hero | role | effect |
|---|---|---|
| ben | แนวหน้า | in rank 1: prot +10%; bleed he applies does +1 per tick |
| tiger | หมัดปิดเกม | crit damage ×1.75 instead of ×1.5 |
| dave | ปืนกวาด | his aoe skills +15% damage |
| jay | ระยะไกล | in rank 3: damage +15%, dodge +10 |
| ming | คนดูแลใจ | end of each round: the ally with the most fade gets fade −3 |
| singh | ยามถือไฟ | light drains 25% slower while he is in the party; ally he guards gets prot +10% |

**Skill paths**: two per hero, pick one at Lv3, tiers unlock at Lv3 / Lv5 / Lv8. Free respec: at camp (no camp points) and in town from the hero sheet. Separate layer from the gym tiers. Store as `h.path = 'a' | 'b'`.
| hero | path A (tiers Lv3 / Lv5 / Lv8) | path B (tiers Lv3 / Lv5 / Lv8) |
|---|---|---|
| ben | คนตัดไม้: bleed +1 turn / ผ่าฟืน +20% vs bleeding / จามผ่าแนว hits all enemies | พ่อผู้ปกป้อง: ปกป้อง no cooldown / while guarding, hit back 50% / กอดรัด gives himself prot +20% for 2 rounds |
| tiger | นักชก: crit +8% / after a crit next attack +20% / sure crit vs stunned | มวยข้างถนน: ฉีกเสื้อ stun 25% / +20% vs fully bared enemies / เบ่งกล้าม gives team dmg +10% |
| dave | มือปืนกวาดล้าง: ยิงกราด cd −1 / ยิงกราด marks 30% / ยิงกราด dmg .4 → .55 | ป๋าใจดี: ปลอบใจ heal +3 / ปลอบใจ gives dmg +15% 2 rounds / เล็งจุดตาย also weak 10% |
| jay | นักแม่นธนู: acc +10 in rank 3 / crit +10% vs marked / ฝนลูกศร hits all ranks + bleed | เงาบนคาน: มุดหลบ no cooldown / after a dodge, next attack sure crit / แทงลูกศรสวน tears clothes + bleed lasts longer |
| ming | เจ้ามือ: หมดหน้าตัก acc +10 / หมดหน้าตัก hit: gold +5 and no self fade / ไพ่บิน hits 2 | คนเฝ้าบ่อ: ไอน้ำร้อน heal +3 / ไอน้ำร้อน can target whole team at half power, cd 2 / โกงไพ่ weak +10% and +1 turn |
| singh | กำแพงเหล็ก: prot +10% / ปกป้อง no cooldown / while guarding, attacker stunned 30% | ไฟฉายเฝ้ายาม: ไฟฉาย mark +1 turn and stun +15% / each battle starts with light +10 / ไฟฉาย hits all enemies, cd 2 |
Test with `tools/duo_test.js` style Playwright checks, screenshot the hero sheet and the path picker in landscape (900x420), then log it.

## Daily log
- **2026-12-06**: Bond rework step 1. Added `DUO` table (15 pairs, perks by ♥ level, live only while the two stand adjacent) plus helpers `duoV/duoTeam/duoEach/duoPop`; hooks in damage, crit, acc, dodge, stun, mark, guard, heal, combo, fade and battle end. Old flat +5%/♥ removed; "แค้นแทน" kept. Hero sheet, camp bond list and the relationships screen show each pair's name and effect. Test: `node tools/duo_test.js 12` (all 15 pairs × 3 levels resolve, 12 auto battles, 0 page errors). Screenshots: `docs/duo_sheet.png`, `docs/duo_bonds.png`. Next: skill branches + free respec, per-hero roles (show draft first).
