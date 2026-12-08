# ผู้คุมซูโม่ (บอสด่าน 1): prompt ส่ง ChatGPT

วิธีใช้: แชตใหม่ แนบภาพอ้างอิงสไตล์ 1 ภาพ (`web/art/ecard/wchub_A.webp` หรือ `wchain_A.webp` ตัวไหนก็ได้ เอาไว้ให้สไตล์ตรงกัน)
แล้วพิมพ์ข้อความด้านล่าง เริ่มจากภาพฐาน (ขั้น B) ก่อน พอได้ภาพที่ชอบค่อยขอขั้นถัดไปทีละภาพ โดยแนบภาพก่อนหน้า

## 1) ภาพฐาน: กกน ดำเล็ก (ขั้น B)

```
Use the attached image only as a STYLE reference (painterly dark-fantasy bara illustration, same
rendering, same skin and fur treatment, same black outline weight). Do not copy its character.

Draw a NEW character, full body head to toe, standing, on a plain pure white background,
1024x1536 portrait, no text, no frame, no shadow on the ground.

Character: a gigantic sumo prison warden, 45 years old, bara bear build: an enormous round belly
carried on thick powerful legs, wide heavy chest and shoulders, thick forearms. Skin warm tan,
natural chest, belly and leg hair. Trimmed black beard.
Head: a black iron half-mask covering the eyes and nose (like a plague-doctor / kabuki prison mask),
two thin slits that glow faint green; beard and a confident, calm smile showing below it.
Black hair tied in a sumo topknot (chonmage) above the mask.
Wearing ONLY: small tight black briefs (low, snug, slight bulge), two thick gold arm bands on the
upper arms, black leather ankle straps, and rusty iron manacles on both wrists with a short length
of chain hanging from each (the chains drop toward the floor). Bare feet.
Pose: a wide sumo stance, knees bent, both big hands open and held forward at chest height as if
about to grab an opponent, head slightly lowered. Camera at eye level, figure turned slightly to the
right.
Keep the whole figure inside the frame with a little white margin on every side.
```

## 2) ขั้นถัดไป (ส่งทีละภาพ แนบภาพฐานที่อนุมัติแล้ว)

พิมพ์: "Edit the attached image. Keep everything else exactly the same (face, mask, body, pose,
skin tone, style, canvas size, white background). Only change the clothing as follows:"

**A (ชุดเต็ม):**
```
He now wears a heavy ceremonial sumo apron-kimono (kesho-mawashi style): a black front apron that
hangs to the knees, embroidered with a large gold chrysanthemum / sun medallion and a gold border,
tied with a thick black belt-sash at the waist, and gold-trimmed black shoulder pauldron-cloaks open
at the front so the belly and chest are still visible. The small black briefs are hidden under
the apron. Keep the arm bands, ankle straps, manacles and chains.
```

**A1 (ขาด):**
```
The ceremonial apron and shoulder cloaks are now badly torn: the front apron is shredded into
long ragged strips with the gold embroidery broken, one shoulder cloak almost gone, burn marks and
a few scratch marks on the belly. The black belt-sash is still in place and the small black
briefs are visible through the gaps. Keep everything else the same.
```

**A2 (เกือบหมด):**
```
Almost nothing left of the ceremony outfit: only the black belt-sash with a few torn strips of
the apron hanging from it on the left side, and a torn scrap on one shoulder. The small black
briefs are fully visible. Keep everything else the same.
```

ขั้นเปลือย (C) ผมทำในโค้ดเอง ไม่ต้องเจน ถ้าอยากได้ขั้นที่เขาใช้มือบังเอง (เหมือนผู้คุมอ้วนถือกระบอง)
ให้ขอเพิ่ม: "he stands holding the front of the black sash/cloth with both hands in front of his hips,
a shy smile" แล้วส่งภาพมาให้ผมตรวจก่อน
