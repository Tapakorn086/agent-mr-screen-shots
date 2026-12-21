# MRS-01: ภาพ before/after ของ API หรือข้อมูล DB สำหรับ MR ฝั่ง BE

> Source of Truth ของงาน `MRS-01` ใน repo mr-screenshots (ยังไม่มีบน FLO) อ่านทั้งไฟล์ก่อนเริ่มงาน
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
- [ ] **Branch:** `feat/MRS-01-api-shot`
- [ ] **ห้าม commit หรือ push** จนกว่าคนจะอนุมัติแผน commit
- [ ] **เตรียมสภาพแวดล้อม:** `make setup && make test` ก่อนแก้ เพื่อรู้ baseline
- [ ] **ข้อมูลทดสอบ:** ใช้ `example/demo` เท่านั้น ไม่ใช้ข้อมูลจริงของ PEA

**Decision owner:** เจ้าของ repo
**Test personas / roles:** ไม่มี

## 1. Goal
MR ฝั่ง BE ต้องมีภาพ API/DB คู่กับหน้าจอ (ตามกฎ MR before/after) แต่ตอนนี้ถ่ายได้แค่หน้าเว็บ ให้ shot ใส่ `json()` ที่คืนข้อมูล (response ของ API หรือแถวจาก DB) ของแต่ละฝั่ง แล้วได้ภาพ JSON ซ้าย main ขวา branch ที่ระบายสีบรรทัดที่ลบ/เพิ่ม และมีกรอบมีเลขต่อกลุ่มบรรทัดที่เปลี่ยน

## 2. Acceptance Criteria
- **AC-01** shot ที่มี `json({ request, url, side })` ได้ภาพ `out/<name>.png` ที่แสดง JSON ของทั้งสองฝั่งเรียงซ้ายขวาเหมือนภาพหน้าจอ
- **AC-02** บรรทัดที่หายไปฝั่ง main ระบายแดง บรรทัดที่เพิ่มฝั่ง branch ระบายเขียว และแต่ละกลุ่มที่เปลี่ยนได้กรอบมีเลข เลขเดียวกันทั้งสองฝั่ง
- **AC-03** `make test` ทำภาพตัวอย่าง `3-api` จาก `example/demo` ได้โดยไม่ต้องเปิด server
- **EC-01** (edge case) ข้อมูลสองฝั่งเหมือนกัน: ยังได้ภาพ ไม่มีกรอบ และพิมพ์คำเตือนว่าไม่มีจุดต่าง
- **EC-02** (edge case) `json()` โยน error: หยุดก่อนต่อภาพ เหมือน shot หน้าเว็บที่พัง และบอกชื่อ shot กับฝั่ง

### AC ที่ถอดออก
| ID | เหตุผล | สถานะ |
|---|---|---|
| - | - | - |

## 3. Out of Scope
- ดึงข้อมูลจาก DB ให้เอง (ผู้ใช้เขียนใน `json()` เอง เช่นเรียก psql หรือ fetch) · ต่อภาพ API ใต้ภาพหน้าจอในไฟล์เดียว (ใช้เลขกรอบให้ตรงกันแทน)

## 4. Files to Change
| Path | Action | หมายเหตุ |
|---|---|---|
| `jsondiff.mjs` | new | แปลง JSON เป็นบรรทัด หา diff แบบ LCS แบ่งกลุ่ม และสร้าง HTML |
| `jsondiff.test.mjs` | new | node --test |
| `capture.mjs` | modify | รองรับ shot ที่มี `json` |
| `example/demo/shots.config.mjs` | modify | เพิ่ม `3-api` |
| `Makefile` | modify | รัน node --test ใน `make test` |
| `README.md` | modify | อธิบายช่อง `json` |

**Schema / Migration:** ไม่มี

## 5. Reuse
- `takeShot`, `boxOf` ใน capture.mjs และ compose.py ทั้งหมด (ภาพ JSON เป็นแค่หน้าเว็บอีกหน้า)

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
| AC-01 | unit / demo | shot ที่มี `json({ request, url, side })` ได้ภาพ `out/<name>… | `make test` |
| AC-02 | unit / demo | บรรทัดที่หายไปฝั่ง main ระบายแดง บรรทัดที่เพิ่มฝั่ง branch ร… | `make test` |
| AC-03 | unit / demo | `make test` ทำภาพตัวอย่าง `3-api` จาก `example/demo` ได้โดยไ… | `make test` |
### 9.1 Test Data
- `example/demo`
### 9.2 Risk Spots
- ความสูงของภาพ: JSON ยาวต้องขยายจอตามเนื้อหา
- ลำดับ key ต่างกันแต่ค่าเท่ากันจะขึ้นเป็นจุดต่าง (ตั้งใจ: ไม่เรียง key ให้)
### 9.3 Edge Cases (EC) & Error Handling
- **EC-01** → TC-MRS-01-E1: ข้อมูลสองฝั่งเหมือนกัน: ยังได้ภาพ ไม่มีกรอบ และพิมพ์คำเตือนว่าไม่มีจุดต่าง
- **EC-02** → TC-MRS-01-E2: `json()` โยน error: หยุดก่อนต่อภาพ เหมือน shot หน้าเว็บที่พัง และบอกชื่อ shot กับฝั่ง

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
- **อ้างอิง:** branch `feat/MRS-01-api-shot`
- **ขั้นทดสอบแต่ละ AC:** `make test` แล้วเปิดภาพใน `example/demo/out`
- **Known issues:**
- **อยู่นอก scope ไม่ต้องทดสอบ:** ดู section 3
- **หลักฐานที่แนบ:** ภาพใน `example/demo/out`

## Open Questions
- ไม่มี
