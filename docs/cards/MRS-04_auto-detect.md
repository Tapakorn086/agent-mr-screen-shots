# MRS-04: หาจุดที่ต่างกันของภาพสองฝั่งและเตือนจุดที่ไม่มีกรอบ

> Source of Truth ของงาน `MRS-04` ใน repo mr-screenshots (ยังไม่มีบน FLO) อ่านทั้งไฟล์ก่อนเริ่มงาน
> Scope: mr-screenshots · Skills: ไม่มี · depends_on: MRS-05, MRS-09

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
- [ ] **Branch:** `feat/MRS-04-auto-detect`
- [ ] **ห้าม commit หรือ push** จนกว่าคนจะอนุมัติแผน commit
- [ ] **เตรียมสภาพแวดล้อม:** `make setup && make test` ก่อนแก้ เพื่อรู้ baseline
- [ ] **ข้อมูลทดสอบ:** ใช้ `example/demo` เท่านั้น ไม่ใช้ข้อมูลจริงของ PEA

**Decision owner:** เจ้าของ repo
**Test personas / roles:** ไม่มี

## 1. Goal
กันลืมวาดกรอบ: เทียบภาพ main กับ branch ทีละ pixel หากลุ่มที่ต่างกัน ถ้า shot ไม่มี marks ใช้กลุ่มเหล่านั้นเป็นกรอบ ถ้ามี marks แล้วให้วาดกรอบเส้นประรอบจุดต่างที่ไม่อยู่ในกรอบใด และพิมพ์คำเตือน

## 2. Acceptance Criteria
- **AC-01** shot ที่ใส่ `marks: "auto"` ได้กรอบจากจุดต่างของภาพโดยอัตโนมัติ
- **AC-02** จุดต่างนอกกรอบที่กำหนด ได้กรอบเส้นประและคำเตือนใน output
- **EC-01** (edge case) ภาพสองฝั่งขนาดไม่เท่ากัน: เทียบเฉพาะส่วนที่ทับกันและเตือน
- **EC-02** (edge case) จุดต่างเล็กกว่า 4 px (anti-alias): ไม่นับ

### AC ที่ถอดออก
| ID | เหตุผล | สถานะ |
|---|---|---|
| - | - | - |

## 3. Out of Scope
- เทียบตามโครง DOM

## 4. Files to Change
| Path | Action | หมายเหตุ |
|---|---|---|
| `compose.py` | modify | ฟังก์ชัน `diff_regions` |
| `test_compose.py` | modify |  |
| `capture.mjs` | modify | ส่ง `auto` และ `data` ใน shots.json |

**Schema / Migration:** ไม่มี

## 5. Reuse
- Pillow `ImageChops.difference`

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
| AC-01 | unit / demo | shot ที่ใส่ `marks: "auto"` ได้กรอบจากจุดต่างของภาพโดยอัตโนม… | `make test` |
| AC-02 | unit / demo | จุดต่างนอกกรอบที่กำหนด ได้กรอบเส้นประและคำเตือนใน output… | `make test` |
### 9.1 Test Data
- `example/demo`
### 9.2 Risk Spots
- เนื้อหาเลื่อนลงทั้งหน้าทำให้ทั้งหน้าต่าง (ต้องเตือนแทนวาดกรอบใหญ่)
### 9.3 Edge Cases (EC) & Error Handling
- **EC-01** → TC-MRS-04-E1: ภาพสองฝั่งขนาดไม่เท่ากัน: เทียบเฉพาะส่วนที่ทับกันและเตือน
- **EC-02** → TC-MRS-04-E2: จุดต่างเล็กกว่า 4 px (anti-alias): ไม่นับ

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
- **อ้างอิง:** branch `feat/MRS-04-auto-detect`
- **ขั้นทดสอบแต่ละ AC:** `make test` แล้วเปิดภาพใน `example/demo/out`
- **Known issues:**
- **อยู่นอก scope ไม่ต้องทดสอบ:** ดู section 3
- **หลักฐานที่แนบ:** ภาพใน `example/demo/out`

## Open Questions
- ไม่มี
