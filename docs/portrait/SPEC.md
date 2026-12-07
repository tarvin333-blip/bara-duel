# Portrait mode: design spec (APPROVED 2026-12-07, ready for Sonnet)

Mockups: `docs/portrait/mock.html` (`?v=H` home, `?v=I` home strip cut-in, `?v=A` pixel cards, `?v=B` painted cards, `?v=C&t=0..2` target spin, `?v=R` result).
Sheets: `docs/portrait/layout_AB.jpg`, `docs/portrait/target_spin.jpg`.
Reference: user's screenshots of another game, used for **arrangement only**. Keep our look: black, bone `#ece6d6`, blood `#9b1111/#d42a2a`, fade purple `#8a7fb8`, Chonburi titles, Trirong body text, angled corners (`clip-path` cut corner), thin `--line2` borders. No bright flat green/teal panels and no copied icons.

User's choices (2026-12-07):
- [x] Card art: **A** pixel sprite cards with the over-frame pop-out. (Variant B text below is kept only for reference; do not build it.)
- [x] Desktop/tablet: pillarbox, blurred background at the sides. No landscape layout.
- [x] Camp = home screen like reference 1, plus the tap-strip toy in section 2A.

Old wording of the choices:
- Card art: **A** pixel battle sprite in the card (real over-frame pop-out now; jiggle, hit regions and sprite swaps by cloth keep working) or **B** painted bust (prettier; over-frame needs background-removed paintings, 6 heroes x cloth stages).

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

### 1.2 Enemy depth stack (REPLACES the turntable, user decision 2026-12-07: rotation clashed with the row system)
Enemies stand stacked by REAL rank: rank 1 front (scale 1, lower-left of centre), rank 2 behind (up 34 px, right, scale .8, dimmer), rank 3 further (up 66 px, left, scale .66). Tap any enemy to target it (one tap commits when a skill is selected; otherwise it only selects it for the top banner). Unreachable enemies for the chosen skill are dark and grey (`.nr`), reachable ones get the red floor ring (`.tg`). Swapping rows animates the slot change. No swipe, arrows or rotation. Sections below that mention rotation are obsolete.

### 1.2-old Enemy turntable (obsolete)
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


## 2A. Home screen (`#town` rebuilt) — mock `?v=H`, cut-in `?v=I`, sheet `docs/portrait/home.jpg`
Layout (390x844):
- Full-screen painting of the **home hero** (`cover`, per-image `posY`, default `50% 0` so the head is never cut). Dark gradient top 16% and bottom 30%, soft vignette.
- Top bar: `สัปดาห์ N` chip, gold chip, spacer, settings `⚙` (= old `bMenu`: สุสาน · เต็มจอ · ลบเซฟ · วิธีเล่น).
- Below it, left: hero chip (pixel face 38 px, name, hearts, `แตะเพื่อเปลี่ยนคน ⇄`). Tap opens a bottom sheet with every recruited core hero (portrait, name, hearts; resting heroes allowed). Choice saved in `S.homeHero` (default: the hero with most hearts).
- Right column (58x58 cut-corner icon tiles, red dot when something is new): เควส, ร้าน (`bShop`), ประตู (`bGate`), ห้องภาพ (`bGallery`), ออนเซ็น (`bOnsen`). Locked buildings show the lock + their `hint` on tap, as now.
- Bottom menu (230 px): two rows of angled bars, left/right: ทีม (roster screen, 2-column cards) · ความสัมพันธ์ (`bBonds`), ยิม (`bGym`) · ช่างตัดเสื้อ (`bTailor`). Centre: big blood hexagon `⚔ ลงหอ / เลือก 3 คน` (`bEmbark`) with a slow glow pulse.
- Keep every existing button id and handler; only the markup/CSS changes.

### Tap-strip toy (cosmetic only)
- **Never touches game state**: it does not change `h.cloth`, fade, bonds or anything saved. Leaving the screen (or 25 s without a tap) resets him to stage 0 with a fade (no line). A hint line under the hero says `แตะตัวเขาเพื่อเติมเกจ · ไม่มีผลกับชุดในดันเจี้ยน` the first 3 visits only.
- **Physics**: reuse `softBody` through `softPaint` on the home painting element (amp .085, same as the rip cut-in). Each tap on the painting = `soft.tap(x, y)` + pink ring at the finger (`.tapfx`, 70 px, fades 400 ms).
- **Cloth gauge** (left edge, vertical tube 16x300, ticks at 25/50/75%, label `เกจเสื้อ`, stage counter `n/N` under it):
  - each tap +7%; holding the finger down (or rubbing) +2% per 80 ms of movement;
  - decays 3% per second after 1.2 s without a tap;
  - fill colour pink → blood; it pulses when above 75%.
- **At 100%**:
  1. `sfx('tear')`, screen dims (`#000a`).
  2. The **strip cut-in** plays: a skewed band (-8deg, full width, 300 px high) showing the NEXT image zoomed 150% on the chest/belly (`camPath` drift 900 ms), big `เสื้อหลุด!` in Chonburi with blood shadow, steam puffs.
  3. Then the band closes, the painting cross-fades (250 ms) to the next ladder image, the gauge resets to 0, and the stage line (below) shows in a bubble for 2.5 s.
- **Bond gate**: stages available = `min(N, 2 + (h.show || 0))` (the camp-night show counter, so bonding unlocks more). At the last unlocked stage the gauge stops at 90% and the bubble says `ยังไม่สนิทพอ... ไปนั่งข้างกองไฟกับเขาก่อนสิ` (once per visit).
- **Top stage**: the gauge becomes a heart meter. Filling it plays a pink-vignette heartbeat (2 beats), the final line, a burst of steam, then he stays at the top stage until reset.
- **Random spice**: every 9-14 taps a bark bubble (from `HOME_T[id].tap`). 1 in 4 stage changes uses a second, faster cut-in (vertical slash band) instead of the skewed band, so it does not get stale.
- Bubble position: next to the head, never covering the face (per image `bub:[x%,y%]`; default `[38%,24%]`).
- Images with bare crotch already carry mosaic + SECRET; do not show any un-censored file.

### Ladders `HOME[id]` (file, posY). Use these files in this order:
| hero | stages |
|---|---|
| ben | `ben_s1`, `ben_s3`, `ben_s4`, `ben_s5`, `ben_s6`, `ben_s7` (posY 0) |
| tiger | `tiger_g1`, `tiger_g2`, `tiger_g3`, `tiger_g4` (white backgrounds: put them on the dark camp bg and add an inner shadow; flag for new dark-bg art later) |
| jay | `jay_a1`, `jay_a3`, `jay_b4`, `jay_a5`, `jay_a7` |
| dave | `dave_s1`, `dave_s2`, `dave_s3`, `dave_s4`, `dave_s5`, `dave_s6` |
| ming | `ming_2`, `ming_3`, `ming_5`, `ming_6`, `ming_8` (ming_8 is wide: posX 35%) |
| singh | `singh_3`, `singh_4`, `singh_5`, `singh_6`, `singh_7` |

### Lines `HOME_T[id]` (`st[i]` plays on reaching stage i, i = 1..; `top` at the heart meter; `tap` random)
- **ben**: st: `เฮ้ๆ มือไวนะเรา`, `เสื้อตัวในด้วยเหรอ... ก็ได้`, `กดแรงแบบนี้ เดี๋ยวกระดุมเม็ดสุดท้ายก็ขาดหรอก`, `...พอใจรึยัง? ยังจะกดอีกเหรอ`, `ถ้าลุงต้นเดินมาเห็น ผมไม่ช่วยนะ`; top: `มานั่งตรงนี้สิ... ผมไม่กัดหรอก ถ้าไม่ขอ`; tap: `จั๊กจี้นะ`, `ตรงนั้นมันเนื้อล้วนๆ กดไปก็ไม่ยุบหรอก`, `ชอบกล้ามท้องเหรอ? ดูไปเถอะ ฟรี`
- **tiger**: st: `อยากเห็นของจริงก็บอกตรงๆ`, `เดี๋ยวๆ ผ้าพันมือยังไม่ได้แกะเลย`, `แพ้แล้วต้องยอมนี่ใช่ไหม... งั้นคราวนี้ผมยอม`; top: `ต่อยกับผมสักยกไหม... บนเตียงก็ได้`; tap: `หมัดผมหนักกว่านี้อีกนะ`, `เฮ้ย! อย่าจิ้มพุงสิ`, `ฮ่า แรงแค่นี้เองเหรอ`
- **jay**: st: `อ... อย่าแอบมองข้างหลังสิ`, `ผมแค่... ร้อนเฉยๆ`, `ไม่ต้องหันไปไหนก็ได้... ผมไม่ว่า`, `แค่คุณคนเดียวนะ ที่ได้เห็นแบบนี้`; top: `ยิงโดนแล้วล่ะ... ตรงนี้`; tap: `...`, `มือคุณอุ่นดี`, `อย่าจ้องนานสิ ผมเล็งไม่ถูก`
- **dave**: st: `ใจเย็นๆ หนุ่มน้อย`, `ร้อนจริงคืนนี้ ขอปลดกระดุมหน่อยแล้วกัน`, `เข็มขัดนี่ใส่มาสามสิบปี ไม่เคยมีใครแกะได้`, `อายุขนาดนี้ยังมีคนอยากดูอีกเหรอ`, `เอาล่ะ... นายอยากเห็นนายอำเภอแบบไหนอีก`; top: `คืนนี้ไม่ต้องเฝ้ายาม มากอดตาแก่คนนี้แทน`; tap: `ฮึ่ม`, `มือหนักดีนี่`, `อย่าดึงหนวดลุง`
- **ming**: st: `ลงเดิมพันเท่าไหร่ ถึงกล้ามาแตะผม`, `ไพ่ใบนี้... คุณชนะ`, `เดิมพันสูงขึ้นแล้วนะ`, `ทุ่มหมดหน้าตักแล้ว ไม่มีอะไรเหลือให้ซ่อนแล้ว`; top: `เจ้ามือแพ้ราบคาบ... มาเก็บรางวัลสิ`; tap: `อย่าแตะหนวด`, `มือเบาเหมือนนักต้มตุ๋นเลยนะ`, `ฮึ ใจร้อนจริง`
- **singh**: st: `เจ้าหน้าที่กำลังปฏิบัติหน้าที่นะ`, `ก็ได้ ตรวจค้นร่างกายกันหน่อย`, `เสื้อชุดนี้มันคับไปจริงๆ`, `อย่าบอกใครในค่ายนะ ว่าลุงยอม`; top: `เข้ามาในอ้อมแขนลุง... ปลอดภัยที่สุดแล้ว`; tap: `ฮ่าๆ ท้องลุงนุ่มใช่ไหม`, `ระวังหาง`, `เด็กดื้อ`
(Lines are trimmed to the ladder length: a hero with N stages uses st[1..N-1].)

## 2. Other screens (after battle is approved)
- **Explore (`#explore`)**: stage on top 55% (background, party walking in the centre, `#map` as a small overlay top-right that expands on tap), bottom 45% = light bar + supplies row, event text box, action buttons in a 2-column grid.
- **Camp (`#town`)**: see 2A.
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
7. Home screen + tap-strip toy (2A), then explore, modals, scenes and title.
8. Tests: update `tools/*_test.js` viewports to 390x844, keep `AUTO`/`SPEED` hooks; `node tools/duo_test.js 12`, `node tools/path_test.js 40`, `node tools/diff_test.js 20` must pass with 0 page errors. Also a Playwright check that every hero card and enemy stays inside the viewport at 360x740, 390x844 and 430x932.

Come back to Opus after steps 2, 4 and 7 for a beauty review.
