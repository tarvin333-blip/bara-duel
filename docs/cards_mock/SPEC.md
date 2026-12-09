# Card battle: build spec (Opus, 2026-12-08)

Sonnet builds this in `web/depths/index.html`, one commit per step (section 6). The playable mock is `docs/cards_mock/index.html`; the old card game **Bara Duel** (`web/index.html`, `docs/GAME_DESIGN.md`, `docs/ROADMAP.md`) is where the lessons below come from.

## 0. Lessons from Bara Duel (keep these)
1. **Few cards, many combos.** Combos came from linking icons (Pose Chain), not from card count. Bring the chain back (section 3).
2. **Cloth is a double-edged sword.** A layer absorbs a hit; a bare man hits harder. Depths already does this with `cloth`/`tear`; keep it and make the card drops come from it.
3. **Hit-stop + bounce on every hit** made it feel good (80 ms jolt). Depths already has shake/flash; keep it for card hits.
4. **AI artifacts fooled the balance sims.** Cards with manual choices (Dan's "ถอด!") looked weak only because the AI never used them. The auto-player must know every card tag.
5. **Small sims only when numbers change** (`sim.js 50` style). Smoke tests every step.
6. **One clear thing to do in the first 5 minutes.** The first fight must teach: roll, play one card, end turn.

## 1. What stays the same
- Ranks 1-3 on both sides, `use`/`tgt` reach, `validTargets`, `useSkill(u, sk, t)` as the effect resolver (damage, crit, acc, dodge, tear, stun, bleed, mark, guard, heal, fade, move, buffs, DUO hooks, paths, gym tiers).
- Cloth layers, strip cut-ins, `tearCloth`, the reveal, lethal strip, fade (ความหลงลืม), corpses, flee, threat scaling, loot.
- Portrait layout: enemies on top, hero cards at the bottom. The skill row becomes the hand.

## 2. Round structure (replaces `battleLoop`'s speed order for our side)
Flag `S.cards` (default on for new saves, toggle in settings, old loop kept as fallback until step 8 passes).

1. **Roll.** The 3D die (`warmDice`, already loaded) rolls 1d6. Team SP += die + 2, cap 10, unspent SP carries over.
2. **Draw** 3 (first round: hand of 5). Hand max 7 (extra draws are burnt with a small flame). Empty draw pile: shuffle the discard back in.
3. **Enemy intents shown.** Each living enemy picks its skill and target now (same AI as `enemyTurn`, just earlier) and shows an icon over his head: ⚔ number, 🌀 stun, 🩸 bleed, 💜 fade, 🛡 ally buff. Intent makes counters a decision, not a guess.
4. **Our phase.** Play any number of cards while SP lasts. A card needs its hero alive, not stunned, standing in a rank in the card's `use`. Tap card -> valid targets glow (existing targeting) -> tap target -> `useSkill`. Free actions: สลับแถว (1 SP, swap a hero with his neighbour), จบเทิร์น.
5. **Enemy phase.** Enemies act in speed order (`spd` + R(0,3)), each doing his shown intent (re-target only if the target died or moved out of reach). Before each hit lands, if the hand holds a **counter** card the team can afford, the game pauses: "ใช้การ์ดสวน?" with the affordable counters; no timer (the mock's 6 s timer felt stressful; drop it).
6. **End of round.** Bleed ticks, status timers (`tickFx`), cooldowns, Ming's fade relief, DUO end hooks. Discard nothing: cards stay in hand (hand max 7 is the brake).

Stunned hero: his cards cannot be played this round (greyed with 🌀). Fallen hero: his cards are removed from the hand and the draw pile until the run ends (rest rule unchanged).

## 3. Pose Chain (from Bara Duel, simplified)
Every card has one **stance** icon: 💪 พลัง (hits), 🔥 ร้อน (tear/bleed), 💦 อึด (guard/heal/move), ❤️ เสน่ห์ (stun/mark/fade/buffs), ⭐ (any, rare).
- Playing a card whose stance differs from the previous card's this round, *by a different hero*, raises **Chain** by 1 (same hero or same stance resets to 1). Bara Duel used in/out icons; one icon + "different hero" is easier to read on a phone and pushes the team to act together.
- Chain 2: the card costs 1 SP less (min 0). Chain 3: **PUMP!** small cut-in, the whole team +20% damage for the rest of the round. Chain 4+: **BURST!** full cut-in of the hero who played it, his card also tears all layers of its target.
- The chain counter and the next stance that would extend it are shown above the hand.
- DUO pairs: if the two heroes of a DUO pair play back to back (adjacent, as now), the second card gets the pair's perk at double value and a pair cut-in (portrait, both faces). This replaces "DUO only while adjacent" as the combo bonus; the passive adjacent perk stays.

## 4. Cards
### 4.1 Hero cards (few per hero, user: "only a few")
- Each hero brings his 4 kit skills (`kit(h)`, so gym tiers and paths apply) as cards: the two attack skills x2 copies, the other two x1 = **6 cards per hero, 18 for a team of 3**.
- Cost: `cost(sk)` = 1 for basic hits (dmg ≤ 1, no rider), 2 for hits with a strong rider (stun ≥ .4, tear 1, aoe, bleed) or buffs/heals, 3 for team buffs and cd ≥ 3 skills. `cd` is dropped (cost replaces it). Write the table in code, not a formula only, so it can be tuned per skill.
- Stance from tags: dmg -> 💪, tear/bleed -> 🔥, guard/heal/move/dodge -> 💦, stun/mark/weak/fade/buff -> ❤️ (first match in the order 🔥, ❤️, 💦, 💪).
- **Counter** tag: guard skills (ปกป้อง), dodge skills (มุดหลบ), and new class counters: bear "รับแทน" (guard on the attacked ally), jock "สวนหมัด" (hit the attacker for .6), daddy "ดึงตัว" (swap the target with himself), otter "หลบฉาก" (+40 dodge vs this hit). One counter per class, added to its kit as a 5th card (x1).

### 4.2 Enemy cards (drops)
- Every painted enemy stage is a card: A (N), A1 (R), A2/extra (SR), C bare (UR). Drop when that stage is destroyed: N 35%, R 25%, SR 15%, UR 10% (on the lethal strip only). Bosses: double rates.
- A dropped card is a **support card**: any hero can play it (no rank rule), it uses the enemy's own move at a rarity scale (N .7, R .85, SR 1.0, UR 1.2 of the warden's skill), plus a rarity rider: SR +1 SP back, UR full-art cut-in and "ทั้งทีม" version of the effect.
- Example set (wchain): A "ฟาดโซ่" 1 SP 💪; A1 "ล่ามโซ่" stun .45, 2 SP ❤️; A2 "โซ่รัดแน่น" stun + tear, 2 SP 🔥; C (UR) "ผู้คุมยอมแพ้" stun all enemies .5 and SP +2, 3 SP ⭐.
- Enemies without painted stages yet drop nothing (their pixel sprites stay in battle). Painted battle sprites for enemies are a later step, not part of this spec.

### 4.3 Event cards
Love-night and service scenes give one UR event card per hero at ♥♥♥ (later; not in the first build).

## 5. Deck building (home)
- New tile **เด็ค** on the home screen. Deck = the 3 party heroes' cards (auto, 18-21) + up to **6 support cards** the player picks from the collection. Changing the party rebuilds the hero part.
- Collection screen: all cards owned, rarity frames from the mock (N iron, R silver foil, SR gold holo with floating art, UR prism over-frame + tilt). Duplicates merge into a count; 3 copies of one card -> it upgrades (+1 rarity tier effect) later, not in the first build.
- The gate (ประตูมิติ) can pull support cards later (keep the relic gacha as is for now).

## 6. Build order (Sonnet, one commit each; Opus review after 3 and 6)
1. **Data**: `CARD` builders (`heroCards(h)`, `cost`, `stance`, counter skills in `SK`), `S.deck`, `S.coll`, save migration. Node unit test `tools/card_test.js --unit` (every hero builds 6-7 cards, every card resolves `validTargets` in a test battle).
2. **Round loop** behind `S.cards`: roll -> SP -> draw -> intents -> our phase -> enemy phase -> end. `window.AUTO` becomes `AUTO_CARDS(state)` that picks the cheapest playable damage card on the lowest-HP reachable enemy, plays counters when a hit ≥ 30% HP comes, ends turn when nothing is playable. Smoke: 10 auto battles, 0 page errors.
3. **Hand UI** (portrait): fan of up to 7 cards over the hero card row, SP gems + die result at the left, chain meter, จบเทิร์น button; card art = hero's painted card (`pcSrc`) or pixel sprite; stance icon, cost, short text. Intent icons over enemies. Opus beauty review.
4. **Counter window** (pause, list of affordable counters, skip).
5. **Chain + PUMP/BURST + DUO pair combo** cut-ins (reuse the crit cut-in band).
6. **Drops + collection + deck builder** (home tile, bottom sheet UI). Painted enemy cards from `web/art/ecard/`. Opus beauty review.
7. **Rarity effects**: foil/holo shaders in CSS, UR tilt (pointer + `deviceorientation`), drop reveal (mock overlay).
8. **Balance**: `node tools/card_test.js 40` per area at expected level: target win 85% in area 1, 70-80% in areas 2-4 over a full run (single fights win too easily, see 2026-12-06 part 3). Tune SP (die + 2), costs and enemy HP. Then remove the old loop flag if the user is happy.

## 7. PixelLab (effects only, frugal; plan shown to the user before any generation)
Proposed batch, about 12 gens: SP gem (1), die faces are already 3D (0), stance icons 4 (💪🔥💦❤️) + ⭐ (5), PUMP and BURST burst sprites (2), card-burn flame strip (1), rarity sparkle strip for SR/UR (2), intent icons are text emoji (0). Everything else is CSS. Generate only after the user approves the list; proposals go to `art/proposals/<date>/` first.

## 8. Open questions for the user (defaults used until answered)
1. SP per round: die + 2 (approved) can give 8 SP on a 6. Default: keep it, cap 10.
2. Counter window without a timer (default) or keep the mock's 6 s timer?
3. Support cards per deck: 6 (default) or more?

## Feedback batch 1 (user played it, 2026-12-09, Opus) — build order for Sonnet
Done by Opus already: parry ring off in card mode (`!B.cardMode`), tap-the-body zooms off (`window.TAPZ` brings them back), tear shards in three sizes (`tearCloth`: big = enemy type's first full strip this run -> `reveal`; mid = first tear of the fight, camera holds 1.2 s; small = flash + 3 shards; `RUN.bareSeen`, `B.tore1`, CSS `.shard.sh2`, `.u.tflash`).

F1. **Hand like Marvel Snap.** Cards ~2x bigger (about 96x144 on 390 px wide), overlapping (negative margin so 7 cards fit, slight fan rotation -6..6 deg and arc optional), the bar sits at the bottom edge and may run off-screen a little. Tap = card rises, scales to 1.9x over the hand centre with full text (cost, stance, damage, cloth damage, effect, why unplayable), others dim; tap again on it = play (needs target as now), tap elsewhere = put back. `#cInfo` strip can go once the zoom shows the text.
F2. **Drag to play.** Pointer down on a card + move > 10 px = drag: the card follows the finger (scale .8, tilts with velocity), valid targets glow, the target under the finger gets a ring; drop on a valid enemy/ally = `playCard(c, t)`; self/aoe/team cards: drop anywhere above the hand. Drop on nothing = card springs back. Keep tap-tap play. Counter window cards are tap only.
F3. **Painted enemies in battle.** `ECARD = { wchain:['A','A1','A2','C'], wneedle:['A','A1','A2','C'], wchub:['A','A1','A2','A3','A4','C'], wsumo:['A','A1','C'] }` (files `../art/ecard/<id>_<st>.webp`, 560 px wide, figure bottom-aligned). Map by how much cloth is left: stage index = round((1 - cloth/clothMax) * (n-1)), bare = last. `setSprite` / `renderUnits` show an <img> (smooth, not pixelated) in place of the pixel sprite for these ids; keep the pixel sprite for everyone else. Size them like the pixel enemies (height of the enemy slot; front enemy biggest). Shards for painted enemies: cut 4 random polygons out of the previous stage image (clip-path) and fly them. `reveal` gets the painted stage (no `px`). Preload all stages of the enemies in the area in `preloadRun`. Card art for support cards already points at these files.
F4/F5. **Stance (element) you can see.** Card background per stance: power = deep red/orange, fire = crimson-ember, sweat = teal-blue water, charm = pink-violet, ⭐ = gold (CSS gradient + soft pattern now, `--stbg` var so the user's painted BG can drop in later as `web/art/cardbg/<stance>.webp`). The stance icon gets bigger (top-left badge). In battle: when a card is played, a coloured burst of its stance at the target; the chain bar shows the last 4 stance icons as coloured pips; the hint names the stances that would extend the chain and those cards in the hand get a small glowing "+" corner (and their cost gem green when the discount applies). PUMP/BURST banners in the stance colours.
F6-F8. **SP roll with the real 3D dice, every round.** Build `rollD6_3d(n)` from the d20 code (`diceRD`, `FTEX`/`faceTex0`, `warmDice` — a BoxGeometry with 6 face textures, same lights/shadow floor, same tumble), result shown big: "🎲 4 + 2 = +6 SP" flying into the SP gem, which pulses and counts up. Banner "รอบ N" before the roll so the player sees each round starts with a roll. 2D overlay only as fallback (no WebGL). Warm the d6 in `warmDice`.
Tests after each: `node tools/card_test.js --unit`, `--sim 10`, `node tools/duo_test.js 2`, a Playwright human flow + screenshot at 390x844 and 360x640. Opus review after F1-F3.

## Step 7 notes (Opus, after the step 6 review 2026-12-09)
- Rarity look on every `cardFace` (hand, preview `#cZoom`, deck sheet, drop pop, flyCard): N plain iron frame; R silver foil = a moving diagonal sheen over the frame and name bar (`::after` linear-gradient, background-position animated by the tilt or slowly); SR gold holo = rainbow-tinted sheen over the art window + the figure floats 3 px up/down; UR prism = conic-gradient frame that shifts hue, the figure breaks out above the frame top (head over the cost/name row, like the mock's UR: `docs/cards_mock/index.html`), sparkle dots.
- Tilt: only on big cards (preview `#cZoom`, deck preview `.dkpc`, drop pop `.dropfx`, the played card). Pointer position over the card -> rotateX/rotateY up to 14 deg + sheen angle; on phones `deviceorientation` (ask permission on iOS on the first tap of the deck sheet). Hand cards stay flat (performance, overlap).
- Drop reveal for SR/UR: the card spins in face-down (card back in the stance colour), flips, light burst in the rarity colour; N/R keep the current quick pop.
- Keep it CSS + transforms (compositor only), no per-frame canvas; check 60 fps with 7 cards in hand at 4x CPU throttle.
