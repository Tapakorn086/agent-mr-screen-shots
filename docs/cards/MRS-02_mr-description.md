# MRS-02: เติม Before/after ใน mr-template.md ให้จากภาพที่อัปโหลด

> Source of Truth ของงาน `MRS-02` ใน repo mr-screenshots (ยังไม่มีบน FLO) อ่านทั้งไฟล์ก่อนเริ่มงาน
> Scope: mr-screenshots · Skills: ไม่มี · depends_on: ไม่มี

## Sources
| ที่มา | ค่า |
|---|---|
| Figma section | ไม่มี |
| Notion row | ไม่มี |
| FLO | ไม่มี |
| Refinement | คุยกับผู้ใช้ 2026-12-21 (รายการข้อเสนอ 9 ข้อ) |
| E2E flow | ไม่มี (เครื่องมือ ทดสอบด้วย `make test`) |

## Design
ไม่มี (ภาพจำลองอยู่ในบทสนทนาเมื่อ 2026-12-21)

## 0. Agent Preflight
- [ ] **Spec ครบ:** Open Questions ว่าง
- [ ] **อ่านกติกาของ repo:** `README.md`
- [ ] **Branch:** `feat/MRS-02-mr-description`
- [ ] **ห้าม commit หรือ push** จนกว่าคนจะอนุมัติแผน commit
- [ ] **เตรียมสภาพแวดล้อม:** `make setup && make test` ก่อนแก้ เพื่อรู้ baseline
- [ ] **ข้อมูลทดสอบ:** ใช้ `example/demo` เท่านั้น ไม่ใช้ข้อมูลจริงของ PEA

**Decision owner:** เจ้าของ repo
**Test personas / roles:** ไม่มี

## 1. Goal
หลังอัปโหลด Agent ต้องประกอบ markdown เองทุกครั้ง ให้ `upload.py` เขียนไฟล์ `<โฟลเดอร์>/mr.md` จาก `mr-template.md` ที่ส่วน Before/after มีหัวข้อและลิงก์ภาพครบทุก shot พร้อมช่องคำอธิบายตามเลขกรอบ

## 2. Acceptance Criteria
- **AC-01** `upload.py --md <โฟลเดอร์>` เขียน `mr.md` ที่มีหัวข้อ `### N. <ชื่อ shot>` และลิงก์ภาพที่อัปแล้วครบทุกภาพ
- **AC-02** ใต้ภาพมีบรรทัด `N. ก่อน: ... หลัง: ...` เท่าจำนวนกรอบใน boxes.json (หรือข้อความจาก `note` เมื่อมีการ์ด MRS-08)
- **EC-01** (edge case) อัปโหลดภาพใดภาพหนึ่งไม่ผ่าน: ไม่เขียน mr.md และบอกภาพที่พัง

### AC ที่ถอดออก
| ID | เหตุผล | สถานะ |
|---|---|---|
| - | - | - |

## 3. Out of Scope
- สร้าง MR บน GitLab ให้ (ยังให้คนกดเอง) · เติมส่วนอื่นของ template

## 4. Files to Change
| Path | Action | หมายเหตุ |
|---|---|---|
| `upload.py` | modify | ตัวเลือก `--md` |
| `test_upload.py` | new | ทดสอบการประกอบ markdown โดยไม่เรียก glab |
| `README.md` | modify |  |

**Schema / Migration:** ไม่มี

## 5. Reuse
- ผลลัพธ์ markdown ที่ `glab` คืนอยู่แล้วใน upload.py

## 6. Impact Analysis
- **โมดูล / หน้าจอที่ใช้ของที่แก้**: `make shots` ของทุกโฟลเดอร์ MR
- **ตารางฐานข้อมูลที่กระทบ**: ไม่มี
- **Test เดิมที่อาจพัง**: `test_compose.py`, demo ใน `make test`
- **บทบาทผู้ใช้ที่เห็นการเปลี่ยนแปลง**: คนและ Agent ที่ทำภาพประกอบ MR

## 7. Guardrails
- Dual measurement: ไม่มี
- Security / Audit: ห้ามใส่ token หรือข้อมูลจริงในตัวอย่างและในภาพ
- External gateway: ไม่มี (GitLab ผ่าน `glab` เท่านั้น)
- Thai localization: ข้อความในภาพต้องแสดงภาษาไทยได้
- config เดิมของผู้ใช้ต้องใช้ได้ต่อโดยไม่แก้

## 8. Contracts
### 8.1 API
ไม่มี (สัญญาคือช่องใน `shots.config.mjs` ตาม README)
### 8.2 Data / DB
ไม่มี
### 8.3 UI Contract (data-testid)
ไม่มี

## 9. Test Scenarios
### 9.0 E2E Test Cases
ไม่มี E2E: เป็นเครื่องมือ command line ตรวจด้วย unit test และ demo ใน `make test`
### 9.0.1 Unit / Backend tests
| AC/EC | ระดับ | พฤติกรรมที่ test | ไฟล์ test |
|---|---|---|---|
| AC-01 | unit / demo | `upload.py --md <โฟลเดอร์>` เขียน `mr.md` ที่มีหัวข้อ `### N… | `make test` |
| AC-02 | unit / demo | ใต้ภาพมีบรรทัด `N. ก่อน: ... หลัง: ...` เท่าจำนวนกรอบใน boxe… | `make test` |
### 9.1 Test Data
- `example/demo`
### 9.2 Risk Spots
- template เปลี่ยนหัวข้อ Before/after แล้วหาตำแหน่งไม่เจอ
### 9.3 Edge Cases (EC) & Error Handling
- **EC-01** → TC-MRS-02-E1: อัปโหลดภาพใดภาพหนึ่งไม่ผ่าน: ไม่เขียน mr.md และบอกภาพที่พัง

## 10. Definition of Done
- [ ] AC/EC ทุกข้อมี test หรือภาพ demo เป็นหลักฐาน
- [ ] `make test` ผ่าน
- [ ] README อัปเดต
- [ ] รายงานผลกลับตาม section 11

## 11. Report Back
- **ไฟล์ที่แก้จริง:**
- **ผลทดสอบ:**
- **สถานะ AC:**
- **ความเสี่ยงที่เหลือ / สิ่งที่ตรวจไม่ได้:**
- **คำถามสำหรับ Decision owner:**

### 11.1 ส่วนสำหรับ Tester (Handoff)
- **อ้างอิง:** branch `feat/MRS-02-mr-description`
- **ขั้นทดสอบแต่ละ AC:** `make test` แล้วเปิดภาพใน `example/demo/out`
- **Known issues:**
- **อยู่นอก scope ไม่ต้องทดสอบ:** ดู section 3
- **หลักฐานที่แนบ:** ภาพใน `example/demo/out`

## Open Questions
- ไม่มี
