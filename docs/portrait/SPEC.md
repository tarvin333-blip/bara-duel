# Portrait mode: design spec (DRAFT, waiting for the user's choices)

Mockups: `docs/portrait/mock.html` (`?v=A` pixel cards, `?v=B` painted cards, `?v=C&t=0..2` target spin, `?v=R` result).
Sheets: `docs/portrait/layout_AB.jpg`, `docs/portrait/target_spin.jpg`.
Reference: user's screenshots of another game, used for **arrangement only**. Keep our look: black, bone `#ece6d6`, blood `#9b1111/#d42a2a`, fade purple `#8a7fb8`, Chonburi titles, Trirong body text, angled corners (`clip-path` cut corner), thin `--line2` borders. No bright flat green/teal panels and no copied icons.

Open choices (fill in when the user answers):
- [ ] Card art: **A** pixel battle sprite in the card (real over-frame pop-out now; jiggle, hit regions and sprite swaps by cloth keep working) or **B** painted bust (prettier; over-frame needs background-removed paintings, 6 heroes x cloth stages).
- [ ] Desktop/tablet: pillarbox the portrait app (recommended) or keep a separate landscape layout.
- [ ] Camp screen as a "home" screen (big painting of a hero + menu buttons around it) like reference 1.

## 0. Principles
- One layout only: portrait. `#app` is `width = min(innerWidth, 480)`, `height = innerHeight` (cap 1000), centered; on wide screens the sides show a blurred, darkened copy of the current background (`#pillar`). Remove the rotate-90 hack and the landscape lock in `fit()`/`goFull()`; lock `portrait` instead.
- Logical design size 390x844. Use CSS vars computed in `fit()`: `--W` (app width), `--H`, `--cardW = (W-24)/3`, `--enW = min(W*.56, H*.27)`.
- Touch targets at least 44 px. Everything the thumb needs (skills, cards, confirm) sits in the bottom 45%.
- Keep game logic untouched. This is DOM/CSS + input + animation work. Every `B.units` rule, rank, skill `use/tgt` stays.

## 1. Battle screen (`#battle`)
Top to bottom (px at 390x844):

| zone | y | content |
|---|---|---|
| top bar | 12-48 | chip `รอบ N · ภัย ★★★`, light chip (candle + bar), spacer, square buttons: Auto (`A`, blood when on), Speed (`»` 1x/2x), Menu (`☰` = log drawer + item + flee + settings) |
| turn order | 56-88 | existing `#bOrder` strip, current unit larger with bone border, enemy frames blood border |
| target banner | 98-165 | front enemy: rank tag, name (Chonburi 15), `hp/max`, red HP bar with yellow trail, cloth pips, status tags. Cut-corner box, blood border |
| enemy turntable | 170-500 | see 1.2 |
| skill row | 516-580 | 4 skill tiles + `⋯` tile (สลับแถว / ผ่าน / ของ / หนี) |
| skill info | 584-600 | one line: name · ใช้จากแถว · ตีแถว · ดาเมจ · ฉีกผ้า%. Idle text: `เลือกท่า แล้วแตะเป้า` |
| hero cards | 616-830 | 3 cards, see 1.1 |

`#hPanel` and the always-on log are removed from view: info lives on the cards; the log opens from `☰` as a bottom drawer (last 30 lines). Long-press (450 ms) on any card or enemy opens the existing unit info (`onUnitTap` text) in a modal.

### 1.1 Hero cards (`#hSide` becomes `.cards`)
- Order left to right = rank 3, 2, 1 (same reading as the landscape game: rank 1 nearest the enemy side on the right). Rank number tag top-left (bone on black), role top-right.
- Card: `flex:1`, height 196, cut bottom-right corner 12 px, border `--line2`, background `#0c0b0a`.
- Bottom info block (z above the art): name (Chonburi 14) + `Lv`, green HP bar 10 px with number, fade bar 4 px, cloth pips + `หลง N`. Status icons in a column on the right edge (reuse `I()` icons, 16 px boxes).
- **Variant A (pixel):** the card IS the hero `.u` element. Its sprite (`spriteHTML`) is scaled to `background-size:210%`-equivalent (sprite width = 2.1 x card width) and positioned so the head sits about 12 px from the card top. Overflow clipped by the frame.
- **Active hero (over-frame):** card height 214 and `translateY(-6px)`, bone border + outer blood glow, red tag `ตาของเขา` on the top edge. The sprite layer is no longer clipped at the top: `clip-path: inset(-46px -30px 1px -30px)` with a fade mask at the bottom, so his head and shoulders break out over the frame (mock `?v=A`). Transition 300 ms. Info block stays on top of the sprite.
- When he attacks: the sprite lunges up out of the card (`translateY(-40px) scale(1.08)`, 160 ms out, 220 ms back), then the hit plays on the front enemy.
- When he is hit: card shake (6 px, 3 cycles, 240 ms), red flash on the frame, floater number above the card. Hero anchors (`anchorOf`) must be clamped to the card rect so floaters/blood never land under the info block or off-card.
- Targetable ally (heal, guard, สลับแถว): green border glow (`tga`). Tap the card to commit.
- Death door (`dd`): grayscale .8, skull icon. Corpse/fallen: card dims to 35%, frame cracks (CSS diagonal line).
- Swap rows: the two cards slide past each other (FLIP animation, 280 ms).
- **Variant B (painted):** same card, art = painted bust per cloth stage, `background-size:cover; background-position:50% 18%`. Active card rises 10 px and grows to 232 px but does not break the frame until cutouts exist. Jiggle on hero cards is lost in B.

### 1.2 Enemy turntable (`#eSide` becomes `.ring`)
- Enemies stand on an invisible turntable seen from the front. Slots: `p0` front centre (scale 1, full light, z 3), `p1` back-left and `p2` back-right (scale .6, `translateY(-50px)`, brightness .42, blur .6 px, z 1). Rank number badge shows on back slots. Sprite width `--enW` (about 220 at 390 wide), pixelated, mirrored to face down-screen, soft floor shadow.
- With 2 enemies use `p0` and `p1`; with 1 only `p0`. A 2-rank enemy (`sizeOf>1`) counts as one slot but is drawn at scale 1.15 in front.
- Default front = the lowest living rank (rank 1).
- Mini HP bars (4 px) under the two back enemies; the big banner shows the front one.
- **Rotation:** changing the front enemy rotates the ring: each enemy moves to its next slot along an arc (front -> back-right -> back-left -> front for a swipe left; the reverse for a swipe right). 450 ms `cubic-bezier(.3,.8,.3,1)`; swap z-index at 50% so nobody pops through. The banner cross-fades to the new front enemy.
- Inputs that rotate: swipe left/right anywhere on the stage (threshold 40 px), tap a back enemy, the `‹ ›` arrows at the stage edges.
- Attack confirm: tap the front enemy (or its red floor ring). One tap = commit.
- With a damaging skill selected: the ring auto-rotates to the first **valid** target. The front enemy gets a red floor ellipse + glow. If the user rotates to an enemy the skill cannot reach, the ring turns grey and a `ตีไม่ถึง` tag shows; tapping does nothing (`sfx('miss')` soft click). (mock `?v=C&t=2`).
- AOE skill: all valid enemies glow, no rotation needed; tap any enemy or the skill again.
- Self/team skill: second tap on the skill confirms (current behaviour).
- **Enemy turn:** the ring rotates the acting enemy to the front (300 ms), he lunges down toward the target card (`translateY(40px) scale(1.06)`), the card takes the hit. Then the ring returns to the player's chosen front at the next hero turn.
- Thrall (purple mask) and captain (`หัวหน้า`) markers sit next to the banner name.
- Stripped/defeated enemies: the corpse stays in its slot dimmed; when all are dead the ring fades.

### 1.3 Effects, cut-ins, tap zoom
- Effects keep using `vp(u)`/`anchorOf(u)`; they already read DOM rects, so most will follow the new positions. Check in screenshots: slash/burst sprites (`sfxSprite`), blood, steam, floaters, `lunge`, camera focus (`#bStage.focus` transform must be re-tuned for the vertical stage: zoom on the front enemy only).
- Cut-ins (`cutIn`, `tearRip`): the horizontal band becomes a tall diagonal panel, 92% width x 46% height, centered vertically, skewed -8deg, painting fills it via the same `camPath` (recompute sizes from the new box). Label in Chonburi at the bottom-left of the panel.
- Tap zoom (`ateZoom`): panel 86% width x 52% height, centered; `softZoom` works unchanged on the new size.
- Boss intro, banner (`#banner`), narration (`#narr`): center in portrait, max-width 90%.

### 1.4 Result
- After a win (mock `?v=R`): MVP hero painting (`ARTS[id].camp`) fills the top 60% with a bottom fade, speech bubble at the top (short line from `bark`), big `ชนะ!` in Chonburi with blood glow, bottom panel: area · room · threat stars, XP bars per hero (gold), loot tiles (gold, candles, thread, artifacts), buttons `กลับค่าย` / `ห้องถัดไป ›` (blood). Loss/flee use the same panel without the painting.

## 2. Other screens (after battle is approved)
- **Explore (`#explore`)**: stage on top 55% (background, party walking in the centre, `#map` as a small overlay top-right that expands on tap), bottom 45% = light bar + supplies row, event text box, action buttons in a 2-column grid.
- **Camp (`#town`)**: home-screen style. Big painting of a chosen hero (rotates daily or the one with the highest bond) fills the screen; top: week chip + gold + quest button; right column of icon buttons (เควส, ร้าน, ประตูมิติ, ตั้งค่า); bottom: two rows of large angled buttons (ออกสำรวจ big centre button, ทีม, ห้องพัก/สัมพันธ์, ยิม, ช่างตัดเสื้อ). Roster becomes its own screen (2-column card grid).
- **Modals/sheets**: full-width bottom sheets (max height 85%, scroll inside), close with a drag handle or `✕`.
- **Scenes (`#cgv`, `#vn`)**: painting full screen (`cover`, focus point per image when given), text box at the bottom 28% with name tag, `แตะเพื่อไปต่อ`. Skip button top-right.
- **Title**: painting full screen, logo upper third, buttons stacked at the bottom.

## 3. Build order for Sonnet (one commit per step, screenshots at 390x844 into `docs/portrait/`)
1. Shell: `fit()` portrait, pillarbox, `--W/--H/--cardW/--enW`, remove landscape lock. Old screens may look broken; battle comes next.
2. Battle layout (CSS + markup): cards, ring (static slots), top bar, banner, skill row, info line, log drawer.
3. Targeting: ring rotation, swipe/tap/arrows, auto-rotate to valid target, `ตีไม่ถึง`, confirm by tapping the front enemy, ally card targeting.
4. Animation: over-frame active card, hero lunge out of the card, card hit shake, enemy turn rotate + lunge, swap rows FLIP.
5. Cut-ins, tap zoom, banners in portrait.
6. Result screen.
7. Explore, then camp, then modals, then scenes and title.
8. Tests: update `tools/*_test.js` viewports to 390x844, keep `AUTO`/`SPEED` hooks; `node tools/duo_test.js 12`, `node tools/path_test.js 40`, `node tools/diff_test.js 20` must pass with 0 page errors. Also a Playwright check that every hero card and enemy stays inside the viewport at 360x740, 390x844 and 430x932.

Come back to Opus after steps 2, 4 and 7 for a beauty review.
