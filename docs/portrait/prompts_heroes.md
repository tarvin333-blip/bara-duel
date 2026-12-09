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
