# การ์ดภาพวาดของ เจ / เฮียหมิง / ยามสิงห์: prompt ส่ง ChatGPT

วิธีใช้: เปิดแชตใหม่ 1 แชตต่อ 1 คน แล้วแนบ 2 ภาพ:
1. ภาพอ้างอิงสไตล์ `web/art/pcard/ben_A.webp`
2. ภาพของฮีโร่คนนั้นที่มีอยู่แล้ว เอาไว้ให้หน้าตาตรง: เจ `web/art/paint/jay_a1.webp`, หมิง `web/art/paint/ming_1.webp`, สิงห์ `web/art/paint/singh_1.webp`

เริ่มจากภาพ A (ชุดเต็ม) ก่อน ถ้าได้ภาพที่ชอบแล้วค่อยขอ A1 โดยแนบภาพ A ไปด้วย แล้วต่อด้วย B โดยแนบภาพ A1
ส่วนขั้นโป๊ (C) ผมวาดเองด้วยโค้ด ไม่ต้องขอ ChatGPT

## 1) ภาพ A: ชุดเต็ม

```
Image 1 is a STYLE reference only (painterly bara card illustration: rendering, skin, outline
weight, lighting). Image 2 shows WHO the character is: keep his face, hair, beard, skin tone, body
build and usual outfit. Do not copy image 1's character.

Draw this character full body, head to toe, standing and facing the viewer (turned at most a little),
on a plain pure white background, 1024x1536 portrait, no text, no frame, no ground shadow.
A confident heroic battle pose that fits him. Hands and weapon stay inside the frame.
He wears his full usual outfit from image 2.
Keep the whole figure inside the frame with a small white margin on every side.
```

## 2) ภาพ A1: เสื้อขาด (แนบภาพ A)

```
Edit the attached image. Keep everything else exactly the same (face, body, pose, skin tone, style,
canvas size, white background). Only change the clothing: after a hard fight his top is torn open
and half ripped off, showing his chest and belly, with scratches on the cloth. His trousers/lower
clothing are still on but torn at the edges.
```

## 3) ภาพ B: เหลือแต่กางเกงในดำตัวเล็ก (แนบภาพ A1)

```
Edit the attached image. Keep everything else exactly the same (face, body, pose, skin tone, style,
canvas size, white background). Only change the clothing: all clothes are gone except small tight
black briefs (snug, slight bulge) and his boots/shoes or footwear. Natural body hair stays.
```

ถ้า ChatGPT ปฏิเสธภาพ B ไม่เป็นไร ส่งแค่ A กับ A1 มาก็พอ เดี๋ยวผมทำส่วนที่เหลือเอง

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
