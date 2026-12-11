# การ์ดภาพวาดของ เจ / เฮียหมิง / ยามสิงห์: prompt ส่ง ChatGPT (แยกรายตัว)

กติกา:
- ทุกคนหันหน้าตรงกล้อง อาวุธพุ่งเข้าหากล้อง (แบบเบน ไทเกอร์ เดฟ)
- สไตล์ต้องเข้ากับการ์ดเบนและไทเกอร์: ภาพที่ 1 ของทุกคนคือ https://tarvin333-blip.github.io/bara-duel/docs/portrait/style_ref.jpg (เบน+ไทเกอร์คู่กัน ใช้สองหน้าเพื่อไม่ให้ ChatGPT ลอกหน้าใดหน้าหนึ่ง)
- ภาพที่ 2 คือภาพเดิมของฮีโร่คนนั้น ใช้เป็นตัวอย่างหน้าและชุด
- ไฟล์ที่ ChatGPT ให้มาเป็น PNG พื้นโปร่งใสอยู่แล้ว (ที่เห็นเป็นขาวคือหน้าจอแชตโชว์) ดาวน์โหลดเป็นไฟล์แล้วส่งมาได้เลย
- 1 แชตต่อ 1 คน: A -> A1 -> B (ขั้นโป๊ C ผมวาดเอง)

## เจ (นักธนู)

**ขั้น A** แนบ 2 ภาพ: ภาพที่ 1 style_ref, ภาพที่ 2 https://tarvin333-blip.github.io/bara-duel/web/art/paint/jay_a1.webp
```
Image 1 shows two OTHER characters: copy ONLY their drawing style (clean anime cel-shaded bara
card art: crisp dark outlines, smooth soft-gradient shading, clean saturated colours, smooth skin
with no grainy texture, no speckles, no painterly noise, bright even lighting). Do NOT copy their
faces, hair, bodies or clothes.
Image 2 shows WHO he is: keep his exact face, short dark brown messy hair, full short beard, tanned
skin, body hair and outfit.

Jay, a 35-year-old ranger archer, lean-muscular athletic bara build (broad shoulders, defined chest,
slim waist, strong thighs, not a bodybuilder). Outfit: sleeveless moss-green hooded tunic with a
ragged hem, brown leather belt, a leather strap across the chest to a quiver of white-feathered
arrows on his back, leather bracers, brown leather knee boots with folded cuffs.
Pose: AIMING AT THE VIEWER. He holds a short recurve bow upright in front of him at full draw and
aims straight at the camera: the arrow points directly at the viewer (strongly foreshortened, the
arrowhead closest to us), his left fist on the bow grip in front of his chest, his right hand pulls
the string back to his right cheek, his face clearly visible beside the arrow, one eye narrowed in
focus. The bow is short (tip to tip about the length from his head to his belt) and slightly tilted,
both tips inside the canvas. Legs apart in a firm stance.
Canvas: 1024x1536 portrait PNG with a transparent background. The figure fills about 85% of the
height, centred. No floor, no ground shadow, no glow, no scenery, no text. The whole figure AND the
whole weapon must be inside the canvas with empty margin on every side (at least 5%): zoom out if
needed, never crop anything. Head not too small, legs not oversized, feet fully visible.
He FACES THE CAMERA (body square to the viewer, at most very slightly turned), eyes on the viewer.
```

### เจ ขั้น A ฉบับสำเร็จรูป (Gemini, ก๊อปทีเดียว)
แนบ 2 ภาพ: 1) docs/portrait/style_ref.jpg 2) web/art/paint/jay_a1.webp
```
Image 1 shows two OTHER characters: copy ONLY their drawing style. Do NOT copy their faces, hair,
bodies or clothes. Image 2 shows WHO he is: copy his face, hair, beard and outfit.

Draw ONE new full-body character card illustration of Jay:
- Who: a 35-year-old ranger archer, big muscular bara man: broad shoulders, a thick wide hairy
  chest, big arms, solid waist, strong thighs. His upper body is as massive as image 1's men.
- Face: his own face from image 2: short dark brown messy hair, full short dark beard, thick
  eyebrows, tanned skin, a focused fierce look.
- Outfit: sleeveless moss-green hooded tunic with a deep V-neck showing his hairy chest, a ragged
  hem at mid-thigh, worn-cloth texture and stitching; brown leather belt; leather strap across the
  chest to a quiver of white-feathered arrows on his back; leather bracers on both forearms; bare
  thighs; brown leather knee boots with folded cuffs and buckles.
- View: FRONT VIEW. His chest, belly and face face the camera, we see his front, NOT his back.
- Pose: drawing a short recurve bow at full draw toward the left foreground: left arm extended
  forward-left holding the bow, right hand pulling the string back to his right cheek, the arrow
  angled forward and slightly toward us. Correct archery anatomy, five fingers on each hand.
  Legs apart in a firm stance, both boots on the same ground line.
- Style (from image 1): clean anime cel-shaded bara card art, thick crisp dark outlines, smooth
  soft-gradient shading with strong contrast, rich saturated colours, smooth skin with no grainy
  texture and no speckles, bright even lighting.
- Canvas: 1024x1536 portrait PNG, transparent background. The figure fills about 85% of the
  height, centred, with empty margin on every side. The whole body, the WHOLE bow and the arrow
  are inside the canvas, nothing cropped. No floor, no shadow, no scenery, no text.
```

**ขั้น A1** แนบภาพ A
```
Edit the attached image. Keep everything else exactly the same (face, body, pose, weapon, skin,
drawing style, canvas size, transparent background). Only change the clothing: the green tunic is slashed and torn open, ripped off one shoulder and hanging in shreds so
his chest and belly show, the hood torn, the hem shredded shorter. Chest strap, quiver, bracers and
boots stay. A few light scratches on the skin.
```
**ขั้น B** แนบภาพ A1
```
Edit the attached image. Keep everything else exactly the same (face, body, pose, weapon, skin,
drawing style, canvas size, transparent background). Only change the clothing: the tunic is gone; he wears only a small moss-green loincloth on a thin leather belt, plus
the quiver strap, bracers and boots. Natural body hair stays.
```

---

## เฮียหมิง (นักพนัน ปาไพ่) สไตล์ใหม่แบบเจ (Gemini, 2026-12-09)

ใช้ Gemini แชตเดียวต่อเนื่องทุกขั้น ทุกขั้นที่เป็น "Edit" ต้องแนบภาพของขั้นก่อนหน้าเสมอ (ภาพที่ดาวน์โหลดมา) ดาวน์โหลดเป็น PNG ส่งมาทุกขั้น

**ขั้น A (ก๊อปทีเดียว)** แนบ 2 ภาพ:
1) https://tarvin333-blip.github.io/bara-duel/docs/portrait/style_ref_jay.webp (เจ: เอาแค่สไตล์)
2) https://tarvin333-blip.github.io/bara-duel/web/art/paint/ming_1.webp (หมิง: เอาหน้า ผม หนวด ชุด)
```
Image 1 shows a DIFFERENT man (Jay): copy ONLY his drawing style and his chunky bara body
proportions. Do NOT copy his face, hair, beard, bow or clothes.
Image 2 shows WHO this is (Ming): copy his face, slicked-back black hair, thick black moustache,
gold chain and outfit.

Draw ONE new full-body character card illustration of Ming:
- Who: a 45-year-old suave gambler, big chunky muscular bara man with the same build as image 1:
  very broad shoulders, thick hairy chest, big round arms, a solid thick waist with a little belly,
  thick strong thighs, a big head with a friendly rounded face shape like image 1.
- Face: his own face from image 2, drawn in image 1's style: slicked-back black hair with a few
  loose strands, thick black moustache, light stubble, thick eyebrows, a confident sly smirk with
  one eyebrow raised, eyes looking at the camera.
- Outfit: red silk dress shirt with rolled-up sleeves, unbuttoned to mid-chest showing chest hair,
  thin gold chain, black belt with a gold buckle, black slacks, black polished shoes.
- View: FRONT VIEW. His chest, belly and face are square to the camera; we see his front.
- Pose: a playful card-trick throw. His right arm is stretched forward toward the camera with the
  hand open, and three playing cards fly out of it toward the camera, spinning, foreshortened,
  edged with a faint gold shine. His left hand holds a fanned spread of cards beside his chest.
  Legs apart in a relaxed confident stance, both shoes on the same ground line.
  Correct hands, five fingers each.
- Style (from image 1): clean anime cel-shaded bara card art, thick crisp dark outlines, smooth
  cel shading, rich saturated colours, smooth skin with no grainy texture, bright even lighting.
- Canvas: 3:4 portrait PNG, transparent background. The figure fills about 90% of the height,
  centred, with empty margin on every side. The whole body, both hands and all the cards are
  inside the canvas, nothing cropped. No floor, no shadow, no scenery, no text, no glow behind him.
```

**ขั้น A1 (ขาด)** แนบภาพ A
```
Edit the attached image. Keep everything else exactly the same (face, body, pose, hands, cards,
skin, drawing style, canvas size, transparent background). Only change the clothing: the red shirt
is torn wide open and ripped off one shoulder, one sleeve gone, hanging in shreds so his hairy
chest and belly show; the slacks are slashed open at one thigh. Gold chain, belt and shoes stay.
A few light scratches on the skin.
```

**ขั้น A2 (เกือบหมด)** แนบภาพ A1
```
Edit the attached image. Keep everything else exactly the same (face, body, pose, hands, cards,
skin, drawing style, canvas size, transparent background). Only change the clothing: the shirt is
gone except one torn red sleeve scrap on his arm; the slacks are torn into ragged shorts hanging low
on his hips from the belt, showing the waistband of red silk briefs. Gold chain and shoes stay.
```

**ขั้น B (ชุดชั้นใน)** แนบภาพ A2
```
Edit the attached image. Keep everything else exactly the same (face, body, pose, hands, cards,
skin, drawing style, canvas size, transparent background). Only change the clothing: the slacks,
belt and shirt scraps are all gone; he wears only plain tight red silk briefs with a snug pouch,
the gold chain, black socks and black shoes. Natural body hair stays. No scraps of cloth anywhere.
```

**ขั้น C (เปลือย)** แบบเดียวกับเจ: คุณทำภาพเปลือยที่หว่างขาไม่มีอวัยวะจากขั้น B แล้วแปะอวัยวะจากคลัง (`art/src/organs/hang_front.png`) ปรับสีเอง ส่งมาให้ผมจัดตำแหน่งและทำโมเสค

ข้อควรระวัง: ทุกขั้นต้องได้ผืนผ้าขนาดเดิมกับขั้น A (ถ้า Gemini เปลี่ยนขนาด บอกผม ผมจัดให้ตรงได้) และไพ่ทั้งสามใบต้องอยู่ในภาพครบ

---

## ยามสิงห์ (สิงโตยาม: กระบอง + ไฟฉาย)

**ขั้น A** แนบ 2 ภาพ: ภาพที่ 1 style_ref, ภาพที่ 2 https://tarvin333-blip.github.io/bara-duel/web/art/paint/singh_1.webp
```
Image 1 shows two OTHER characters: copy ONLY their drawing style (clean anime cel-shaded bara
card art: crisp dark outlines, smooth soft-gradient shading, clean saturated colours, smooth skin
with no grainy texture, no speckles, no painterly noise, bright even lighting). Do NOT copy their
faces, hair, bodies or clothes.
Image 2 shows WHO he is: an anthro LION man. Keep his lion head, golden fur, dark brown mane in a
ponytail, beard-like mane, tail, uniform and heavy build.

Singh, a big middle-aged lion night guard, heavy bara build with a round belly and thick arms,
stern but kind. Outfit: navy guard cap with a gold badge, navy short-sleeve uniform shirt with a
gold badge, grey tank top under it, black duty belt with pouches, navy cargo trousers, black combat
boots, black wristbands. Lion tail out the back.
Pose: CHARGING THE VIEWER. His right hand raises a black baton above his shoulder ready to swing
(the whole baton inside the canvas), his left hand thrusts a flashlight straight at the camera,
its beam a short cone that fades out well before the edge. A low growl showing his fangs.
Canvas: 1024x1536 portrait PNG with a transparent background. The figure fills about 85% of the
height, centred. No floor, no ground shadow, no glow, no scenery, no text. The whole figure AND the
whole weapon must be inside the canvas with empty margin on every side (at least 5%): zoom out if
needed, never crop anything. Head not too small, legs not oversized, feet fully visible.
He FACES THE CAMERA (body square to the viewer, at most very slightly turned), eyes on the viewer.
```
**ขั้น A1** แนบภาพ A
```
Edit the attached image. Keep everything else exactly the same (face, body, pose, weapon, skin,
drawing style, canvas size, transparent background). Only change the clothing: the uniform shirt is ripped open with buttons gone and one sleeve torn; the grey tank top is
torn and pushed up over his belly, showing his furry chest and belly; trousers torn at one knee.
Cap, belt and boots stay.
```
**ขั้น B** แนบภาพ A1
```
Edit the attached image. Keep everything else exactly the same (face, body, pose, weapon, skin,
drawing style, canvas size, transparent background). Only change the clothing: shirt, tank top, belt and trousers are gone; he wears only small tight camouflage-pattern
briefs (snug, slight bulge), the cap, wristbands and boots.
```

---

## 4) พื้นหลังการ์ดตามท่า + ชั้นเอฟเฟกต์ทะลุกรอบ (5 ท่า x 2 ภาพ)

ทำท่าละ 2 ภาพ ไม่ต้องแนบภาพอะไรไป
- ภาพ BG อยู่ในกรอบการ์ด
- ภาพ FX เป็นเอฟเฟกต์บนพื้นดำล้วน ผมจะซ้อนด้วยโหมด screen (สีดำจะหายไป เหลือแค่ส่วนที่เรืองแสง) แล้วให้ล้นออกนอกกรอบการ์ด
- ทะลุกรอบตามความหายาก: N ไม่ล้น, R ล้นนิดเดียว, SR ล้นพอเห็น, UR ล้นเต็มที่และขยับได้

ใส่คำของแต่ละท่าแทน [STANCE]:
- พลัง: `amber and orange, flying hot sparks and embers, cracked glowing ground energy`
- ไฟ: `deep crimson and red, roaring flames and fire swirls`
- เหงื่อ: `teal and aqua, steam clouds and flying water droplets, splashes`
- เสน่ห์: `pink and violet, swirling perfume smoke, rose petals and small hearts of light`
- ดาว: `gold and white, stars, sparkles and light rays, a starry nebula`

**BG:**
```
An abstract painted background for a fantasy trading card, 1024x1536 portrait, no characters, no
text, no frame, no border. Theme: [STANCE]. Darker and calmer in the centre (a character will stand
there), richer and brighter toward the edges and corners. Painterly dark-fantasy style, rich lighting.
```

**FX:**
```
Glowing visual effects only, on a PURE BLACK background, 1024x1536 portrait, no characters, no text,
no frame. Theme: [STANCE]. The effects burst outward from the centre toward all four edges and
corners, leaving the centre mostly empty and black. Only bright, glowing elements (nothing dark or
grey), so it can be layered with a screen blend. Painterly fantasy style.
```

---

## บิ๊กเบน (คนตัดฟืน ขวาน) สไตล์ใหม่แบบเจ/หมิง (Gemini, 2026-12-09)

แชตเดียวต่อเนื่องทุกขั้น ขั้น Edit แนบภาพขั้นก่อนหน้าเสมอ แผน: A ชุดเต็ม -> A1 ขาด -> A2 เกือบหมด -> B กางเกงว่ายน้ำ -> C ผู้ใช้ทำเอง

**ขั้น A** แนบ 2 ภาพ: 1) docs/portrait/style_ref_jay.webp 2) web/art/pcard/ben_A.webp
```
This is my own original cartoon character for my game, not a real person.
Image 1 shows a DIFFERENT man: copy ONLY his drawing style and his chunky bara body
proportions. Do NOT copy his face, hair, bow or clothes.
Image 2 shows WHO this is (Ben): copy his face, short messy dark hair, full dark beard and outfit.

Draw ONE new full-body character card illustration of Ben:
- Who: a 40-year-old lumberjack, the biggest man of the team: huge chunky muscular bara build,
  very broad shoulders, a thick wide hairy chest, big round arms, a solid thick belly,
  thick strong thighs, a big head with a friendly rounded face shape like image 1.
- Face: his own face from image 2, drawn in image 1's style: short messy dark brown hair,
  full thick dark beard, thick heavy eyebrows drawn low, a stern serious face: mouth closed in a
  firm straight line, no smile, a calm intense stare straight at the camera, quiet and stoic like
  a man of few words.
- Outfit: red-and-black plaid flannel shirt worn open with rolled-up sleeves, a tight olive-green
  tank top under it stretched over his chest and belly, chest hair showing at the neckline,
  brown leather belt with a steel buckle, faded blue jeans worn a little tight on the thighs,
  brown leather work boots.
- View: FRONT VIEW, chest, belly and face square to the camera.
- Pose: ready to chop, steady and grim, no flourish. He holds a big wood-cutting axe with both hands, lifted high over his
  right shoulder about to swing down toward the camera, the steel axe head shining. Legs wide
  apart in a strong stance, both boots on the same ground line. Correct hands, five fingers each.
- Style (from image 1): clean anime cel-shaded bara card art, thick crisp dark outlines, smooth
  cel shading, rich saturated colours, smooth skin with no grainy texture, bright even lighting.
- Canvas: 3:4 portrait PNG, transparent background. The figure fills about 90% of the height,
  centred, with empty margin on every side. The whole body and the WHOLE axe are inside the
  canvas, nothing cropped. No floor, no shadow, no scenery, no text, no glow behind him.
```

**เบน ขั้น A (ใช้จริง, 2026-12-10)**: `art/src/ben/A3_orig.webp` (1500x2000, ขวานพาดบ่า หุ่นหนาแบบหมิง) -> `A3.png`

**เบน ขั้น A1 (ขาด)** แนบภาพ A3_orig
```
Edit the attached image. Keep everything else exactly the same (face, stern expression, hair,
beard, body, pose, axe, skin, drawing style, canvas size, white background). Only change the
clothing: the plaid flannel shirt is torn, both sleeves ripped off at the shoulder seams with
ragged edges, the front shredded and hanging open; the ribbed tank top is ripped down the middle
from the neckline to the belly, showing his hairy chest and the top of his round belly; the jeans
are torn open at one knee and one thigh. Belt and boots stay. A few light scratches on the skin.
```

### Ben A1 (done 2026-12-10)
`art/src/ben/A1_orig.png` (1752x2336, resized to 1500x2000 = A3's canvas, lines up within 1 px). Cut: `A1.png`. Sheet `docs/portrait/ben_A_A1.jpg`.

### Ben A2 prompt (attach A1_orig.png)
```
This is my own original cartoon character for my game, not a real person.
Edit the attached image. Keep everything else exactly the same (face, stern expression, hair,
beard, body, pose, axe, skin, drawing style, canvas size, background). Only change the clothing:
the plaid shirt and the tank top are gone completely, only a few ragged red plaid scraps hang
from his wrist and his belt. He is shirtless, showing his broad hairy chest and round hairy belly.
The jeans are badly shredded: big rips on both thighs and knees, the belt is unbuckled and hanging
loose, the top button is open and the zip is half down, showing the waistband of dark brown swim
briefs underneath. Boots stay. A few light scratches on the skin, a light sheen of sweat.
```

### Ben A2 (done 2026-12-10)
`art/src/ben/A2_orig.png` (1752x2336 -> 1500x2000, lines up). User chose WHITE swim briefs. Sheet `docs/portrait/ben_stages.jpg`.

### Ben B prompt (attach A2_orig.png)
```
This is my own original cartoon character for my game, not a real person.
Edit the attached image. Keep everything else exactly the same (face, stern expression, hair,
beard, body, pose, axe, skin, sweat, red plaid scrap tied on his wrist, drawing style, canvas
size, background). Only change the clothing: the jeans and the belt are gone completely. He now
wears only tight white swim briefs and his brown work boots. Show his thick hairy thighs and
knees. Keep the red plaid scrap on his wrist.
```

### Ben B (done 2026-12-10)
`art/src/ben/B_orig.png` (white swim briefs, lines up). Sheet `docs/portrait/ben_stages.jpg` (A / A1 / A2 / B). Next: C = user's own nude + pasted organ (attach B_orig.png).

### Ben C prompt (attach B_orig.png) — user pastes + mosaics the organ himself afterwards
```
This is my own original cartoon character for my game, not a real person. Adult man.
Edit the attached image. Keep everything else exactly the same (face, stern expression, hair,
beard, body, pose, axe, skin, sweat, red plaid scrap on his wrist, brown work boots, drawing
style, canvas size, background). Only change: the white swim briefs are gone, he stands
completely bare except for his boots and the wrist scrap. Show natural dark pubic hair under
his round hairy belly, thick hairy thighs, same lighting and cel shading as the rest of him.
```
Fallback if refused: "...the white swim briefs are gone; he covers his groin with one hand..." (no mosaic needed then, like Dave's hat).
