# ภาพ before/after สำหรับ MR

ถ่ายหน้าจอของ `main` กับ branch วาดกรอบมีเลข แล้วต่อเป็นภาพ before/after ภาพเดียว

ใช้ได้บน macOS เท่านั้น ต้องมี Node 20 ขึ้นไป, pnpm, `swiftc` (Xcode Command Line Tools) และ Python ที่มี Pillow

## เริ่มใช้

```bash
make setup
make test
```

`make test` ทำภาพตัวอย่างจาก `example/demo` ให้ตั้งแต่ต้นจนจบ โดยไม่ต้องเปิดระบบ

## ทำภาพของ MR

1. สร้างโฟลเดอร์ของ MR แล้วใส่ `shots.config.mjs` (เริ่มจาก `example/demo/shots.config.mjs`)
2. เปิดระบบทั้งสองฝั่งในเครื่อง ให้ตรงกับ `urls`
3. รัน `make shots DIR=<โฟลเดอร์>` ภาพที่ได้อยู่ใน `<โฟลเดอร์>/out`

ทำใหม่เฉพาะบางภาพ: `make shots DIR=<โฟลเดอร์> ONLY=1-button,2-new-screen`

## shots.config.mjs

| ช่อง | ความหมาย |
| --- | --- |
| `urls` | ที่อยู่ของแต่ละฝั่ง ใช้ชื่อ `main` และ `branch` |
| `setup({ context, side, url })` | ทำครั้งเดียวต่อฝั่งก่อนถ่าย เช่น เข้าสู่ระบบ (ไม่ใส่ก็ได้) |
| `viewport` | ขนาดจอ ค่าตั้งต้น 1440×1000 |
| `shots[].name` | ชื่อไฟล์ภาพ |
| `shots[].open({ page, url, side })` | ขั้นตอนของ Playwright จนถึงหน้าจอที่จะถ่าย |
| `shots[].marks` | selector ของจุดที่จะวาดกรอบ แยกตามฝั่ง เลขเรียงตามลำดับ |
| `shots[].sides` | `["branch"]` ถ้าเป็นหน้าจอใหม่ ค่าตั้งต้นคือทุกฝั่ง |
| `shots[].height` | ความสูงจอของภาพนี้ ใช้เมื่อเนื้อหายาวกว่าจอ |
| `shots[].crop` | `[ซ้าย, บน, ขวา, ล่าง]` หน่วย CSS px ถ้าไม่ใส่ จะตัดเมนูข้างกับแถบบนออก และตัดล่างใต้กรอบสุดท้าย |
| `shots[].mark` | `false` ถ้าไม่ต้องวาดกรอบ (ต้องใส่ `crop`) |

ถ้าหา selector ไม่เจอหรือเปิดหน้าไม่ได้ คำสั่งจะหยุดก่อนต่อภาพ และเก็บหน้าจอตอนนั้นไว้ที่ `error-<ชื่อ>-<ฝั่ง>.png`

## อัปโหลดขึ้น GitLab

ล็อกอินครั้งแรกด้วย `glab auth login --hostname <โฮสต์ GitLab>` (token สิทธิ์ `api` วางใน Terminal เท่านั้น) แล้วรัน

```bash
GITLAB_HOST=<โฮสต์ GitLab> python3 upload.py <group/project> <โฟลเดอร์>/out/*.png
```

`GITLAB_HOST` คือโฮสต์ของ GitLab ที่ติดตั้งเอง เช่น `gitlab.example.com` ถ้าไม่ตั้ง จะใช้โฮสต์ตั้งต้นของ `glab`

คำสั่งจะพิมพ์ Markdown ของแต่ละรูปให้นำไปใส่ใน MR ไฟล์จะขึ้นไปอยู่บน GitLab ทันที แต่ข้อความใน MR ยังไม่เปลี่ยน

## ใช้เฉพาะส่วนวาด

ถ้ามี screenshot 2x อยู่แล้ว ใส่ `<ชื่อ>-main.png`, `<ชื่อ>-branch.png`, `boxes.json` และ `shots.json` แล้วรัน `make compose DIR=<โฟลเดอร์>` ดูรูปแบบ JSON จากไฟล์ที่ `make test` สร้างใน `example/demo`

## ไฟล์

- `capture.mjs` ถ่ายหน้าจอและจดตำแหน่งกรอบ
- `compose.py` วาดกรอบ ตัด และต่อภาพ
- `upload.py` อัปโหลดภาพขึ้น GitLab ผ่าน `glab`
- `marker/` โปรแกรมวาดกรอบ: `Ink.swift` คัดลอกจาก `git@github.com:thitinan147/screen-draw.git` commit `9091bc7` (MIT ดู `marker/LICENSE-screen-draw`)