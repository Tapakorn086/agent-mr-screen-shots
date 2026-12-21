# 📸 MR Screenshots

<div align="center">

<img src="icon.png" alt="MR Screenshots Icon" width="120" height="120" style="border-radius: 24px;" />

### ถ่ายหน้าจอของ `main` กับ branch วาดกรอบมีเลข แล้วต่อเป็นภาพ before/after ภาพเดียว

[![macOS and Linux](https://img.shields.io/badge/macOS%20%7C%20Linux-000000?style=for-the-badge&logo=linux&logoColor=white)](#สิ่งที่ต้องมี)
[![Playwright](https://img.shields.io/badge/Playwright-Automated-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](#เริ่มใช้)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)

<br/>

<img src="cover.png" alt="MR Screenshots Cover" width="100%" />

</div>

---

## ตัวอย่างผลลัพธ์

![ภาพตัวอย่าง: ซ้ายคือ main ขวาคือ branch มีกรอบแดงพร้อมเลขที่จุดที่เปลี่ยน](docs/example.png)

ภาพนี้ได้จาก `make test` ซึ่งทำภาพของ API (`3-api`) ให้ดูด้วย

## สิ่งที่ต้องมี

ใช้ได้บน macOS และ Linux (รวมถึงใน GitLab CI ดู `.gitlab-ci.example.yml` ใน image ของ Playwright ต้องติดตั้ง `make` และ `python3-pil` เพิ่ม)

- Node 20 ขึ้นไป และ pnpm
- Python 3 ที่มี Pillow (`pip install pillow`)
- `glab` เฉพาะเมื่อจะอัปโหลดภาพขึ้น GitLab

## เริ่มใช้

```bash
git clone https://github.com/Tapakorn086/agent-mr-screen-shots.git
cd agent-mr-screen-shots
make setup
make test
```

`make setup` ติดตั้ง Playwright กับ Chromium ส่วน `make test` ทำภาพตัวอย่างจาก `example/demo` ให้ตั้งแต่ต้นจนจบ โดยไม่ต้องเปิดระบบ ภาพอยู่ใน `example/demo/out`

## ทำภาพของ MR

1. สร้างโฟลเดอร์ของ MR แล้วใส่ `shots.config.mjs` (เริ่มจาก `example/demo/shots.config.mjs`)
2. เปิดระบบทั้งสองฝั่งในเครื่อง ให้ตรงกับ `urls`
3. รัน `make shots DIR=<โฟลเดอร์>` ภาพที่ได้อยู่ใน `<โฟลเดอร์>/out`

ไม่อยากเขียน config เองตั้งแต่ต้น: `make draft DIR=<โฟลเดอร์> REPO=<repo ของ FE>` อ่าน `git diff main...HEAD` ของ repo นั้น หาไฟล์ `app/**/page.*` ของ Next.js ที่เปลี่ยน แล้วเขียน `shots.config.mjs` ร่างให้ หน้าใหม่ได้ `sides: ["branch"]` และใช้ `data-testid` ที่เพิ่มใน diff เป็น marks (ไม่มีก็ใช้ `"auto"`) ส่วนที่ต้องเช็กเองมี `TODO` กำกับ เช่น id ใน route ถ้ามี config อยู่แล้วจะเขียนเป็น `shots.draft.mjs` แทน

ทำใหม่เฉพาะบางภาพ: `make shots DIR=<โฟลเดอร์> ONLY=1-button,2-new-screen`

## shots.config.mjs

| ช่อง | ความหมาย |
| --- | --- |
| `urls` | ที่อยู่ของแต่ละฝั่ง ใช้ชื่อ `main` และ `branch` |
| `setup({ context, side, url })` | ทำครั้งเดียวต่อฝั่งก่อนถ่าย เช่น เข้าสู่ระบบ (ไม่ใส่ก็ได้) |
| `viewport` | ขนาดจอ ค่าตั้งต้น 1440×1000 ใส่เป็น array เช่น `[{ name: "desktop", width: 1440, height: 1000 }, { name: "mobile", width: 390, height: 844 }]` เพื่อถ่ายทุกขนาดในการรันครั้งเดียว ได้ภาพ `<ชื่อ>-<ขนาด>.png` และ `ONLY=` ใช้ได้ทั้ง `1-button` (ทุกขนาด) และ `1-button-mobile` จอที่กว้างไม่ถึง 1280 จะไม่ตัดเมนูข้างและแถบบนออก |
| `freeze` | ค่าตั้งต้นตรึงนาฬิกาไว้ที่ 2026-01-01 09:00 (เวลาไทย) ปิด animation, transition และ caret และทำให้ `Math.random` ได้ค่าชุดเดิมทุกครั้ง ทั้งสองฝั่งจะต่างกันแค่ตรงที่งานเปลี่ยน เปลี่ยนเวลาด้วย `{ time: "2026-06-01T10:00:00+07:00" }` หรือปิดด้วย `false` (เช่น เมื่อ token หมดอายุเพราะเวลาย้อนไปในอดีต) |
| `shots[].name` | ชื่อไฟล์ภาพ |
| `shots[].open({ page, url, side })` | ขั้นตอนของ Playwright จนถึงหน้าจอที่จะถ่าย |
| `shots[].marks` | selector ของจุดที่จะวาดกรอบ แยกตามฝั่ง เลขเรียงตามลำดับ หรือ `"auto"` ให้วาดกรอบรอบจุดที่ภาพสองฝั่งต่างกัน (กรอบครอบเฉพาะ pixel ที่เปลี่ยน ไม่ใช่ทั้ง element) ถ้าใส่ selector ไว้แล้วแต่ยังมีจุดที่ต่างที่ไม่แตะกรอบใด จะได้กรอบเส้นประเลข `?` ฝั่ง branch และคำเตือนตอนรัน ถ้าต่างกันเกินครึ่งหน้า (เช่น เนื้อหาเลื่อนทั้งหน้า) จะเตือนอย่างเดียว |
| `shots[].marks` แบบมีคำอธิบาย | ใส่ mark เป็น `{ sel: "#save", note: "ก่อน: ... หลัง: ..." }` แทน selector เดิมได้ ข้อความจะเขียนเป็น `N. <note>` ใต้ภาพ (ตัดบรรทัดให้เองเมื่อยาว) และ `upload.py --md` ใช้ข้อความเดียวกันใน mr.md |
| `shots[].steps` | สำหรับงานที่ต้องกดหลายขั้น: `[{ name, run({ page, url, side }), marks, crop }]` เปิดหน้าด้วย `open` ครั้งเดียว แล้วทำทีละขั้นบนหน้าเดิม ได้ภาพ before/after ต่อขั้น (`<ชื่อ>-1.png`, `<ชื่อ>-2.png` ...) ชื่อขั้นอยู่บนแถบหัวภาพ และได้ `<ชื่อ>.gif` ที่เล่นทีละขั้น ถ้าขั้นใดล้ม จะไม่ทำ GIF |
| `shots[].sides` | `["branch"]` ถ้าเป็นหน้าจอใหม่ ค่าตั้งต้นคือทุกฝั่ง |
| `shots[].height` | ความสูงจอของภาพนี้ ใช้เมื่อเนื้อหายาวกว่าจอ |
| `shots[].crop` | `[ซ้าย, บน, ขวา, ล่าง]` หน่วย CSS px ถ้าไม่ใส่ จะตัดเมนูข้างกับแถบบนออก และตัดล่างใต้กรอบสุดท้าย |
| `shots[].mark` | `false` ถ้าไม่ต้องวาดกรอบ (ต้องใส่ `crop`) |
| `shots[].json({ request, url, side })` | ใช้แทน `open` สำหรับ MR ฝั่ง BE: คืนข้อมูลของฝั่งนั้น (response ของ API หรือแถวจาก DB) ได้ภาพ JSON ที่ระบายสีบรรทัดที่ลบ/เพิ่ม และมีกรอบมีเลขต่อกลุ่มที่เปลี่ยน เลขเดียวกันทั้งสองฝั่ง `request` คือ `context.request` ของ Playwright ที่ผ่าน `setup` แล้ว |
| `shots[].title` | หัวข้อบนภาพ JSON เช่น `GET /api/vehicles/12` |

ถ้าหา selector ไม่เจอหรือเปิดหน้าไม่ได้ คำสั่งจะหยุดก่อนต่อภาพ และเก็บหน้าจอตอนนั้นไว้ที่ `error-<ชื่อ>-<ฝั่ง>.png`

## อัปโหลดขึ้น GitLab

ล็อกอินครั้งแรกด้วย `glab auth login --hostname <โฮสต์ GitLab>` (token สิทธิ์ `api` วางใน Terminal เท่านั้น) แล้วรัน

```bash
GITLAB_HOST=<โฮสต์ GitLab> python3 upload.py <group/project> <โฟลเดอร์>/out/*.png
```

`GITLAB_HOST` คือโฮสต์ของ GitLab ที่ติดตั้งเอง เช่น `gitlab.example.com` ถ้าไม่ตั้ง จะใช้โฮสต์ตั้งต้นของ `glab`

คำสั่งจะพิมพ์ Markdown ของแต่ละรูปให้นำไปใส่ใน MR ไฟล์จะขึ้นไปอยู่บน GitLab ทันที แต่ข้อความใน MR ยังไม่เปลี่ยน

## แม่แบบคำอธิบาย MR

`mr-template.md` คือแม่แบบคำอธิบาย MR ทั้งใบ หัวข้อเป็นภาษาอังกฤษ เนื้อหาเป็นภาษาไทย คัดลอกไปใช้ทั้งไฟล์ หรือใส่ไว้ที่ `.gitlab/merge_request_templates/Default.md` ของ repo เพื่อให้ GitLab เติมให้ตอนเปิด MR

ภาพจากเครื่องมือนี้อยู่ในหัวข้อ `## Before / after` ใต้รูปให้เขียนทุกจุดที่มีเลข เพื่อให้อ่านเข้าใจได้โดยไม่ต้องดูรูป เช่น

```markdown
### 1. หน้าจัดการอะไหล่

![1-button](/uploads/<รหัส>/1-button.png)

1. ก่อน: ปุ่มชื่อ "เลือกจากคลัง" หลัง: ปุ่มชื่อ "เบิกอะไหล่"
2. ก่อน: ไม่มี หลัง: มีข้อความ "เลือกได้เฉพาะอะไหล่ที่มีของ" ใต้ปุ่ม
```

### เขียนคำอธิบาย MR ให้เลย

```bash
GITLAB_HOST=<โฮสต์ GitLab> python3 upload.py --md <group/project> <โฟลเดอร์>
```

คำสั่งนี้อัปโหลดภาพทุกภาพใน `<โฟลเดอร์>/out` แล้วเขียนไฟล์ `<โฟลเดอร์>/mr.md` จาก `mr-template.md` โดยส่วน Before / after จะมีหัวข้อและภาพครบทุก shot และมีบรรทัด `N. ก่อน: ... หลัง: ...` ครบทุกเลขกรอบ ถ้า mark มี `note` จะใช้ข้อความนั้นแทน ถ้าอัปโหลดภาพไหนไม่ผ่าน จะไม่เขียนไฟล์

## ใช้เฉพาะส่วนวาด

ถ้ามี screenshot 2x อยู่แล้ว ใส่ `<ชื่อ>-main.png`, `<ชื่อ>-branch.png`, `boxes.json` และ `shots.json` แล้วรัน `make compose DIR=<โฟลเดอร์>` ดูรูปแบบ JSON จากไฟล์ที่ `make test` สร้างใน `example/demo`

## ไฟล์

- `capture.mjs` ถ่ายหน้าจอและจดตำแหน่งกรอบ
- `compose.py` วาดกรอบ ตัด และต่อภาพ
- `upload.py` อัปโหลดภาพขึ้น GitLab ผ่าน `glab`
- `example/demo` ตัวอย่างที่ `make test` ใช้
- `mr-template.md` แม่แบบคำอธิบาย MR

## ที่มา

แนวคิดวาดกรอบมีเลขลงบนภาพหน้าจอมาจาก [screen-draw](https://github.com/thitinan147/screen-draw) ของ thitinan147 รุ่นแรกของเครื่องมือนี้ใช้ส่วนวาด `Ink.swift` ของ screen-draw (commit `9091bc7`, MIT) ตอนนี้วาดด้วย Pillow ใน `compose.py` ตามแบบเดิม แล้วเพิ่มการถ่ายหน้าจอสองฝั่งด้วย Playwright การต่อภาพ before/after และการอัปโหลดขึ้น GitLab

## สัญญาอนุญาต

MIT ดูไฟล์ `LICENSE`
