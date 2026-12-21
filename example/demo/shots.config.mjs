const page = (side) => new URL(`./${side}.html`, import.meta.url).href;

export default {
  urls: { main: page("main"), branch: page("branch") },
  shots: [
    {
      name: "1-button",
      open: ({ page, url }) => page.goto(url),
      marks: {
        main: ["#pick"],
        branch: [
          { sel: "#pick", note: "ก่อน: ปุ่มชื่อ เลือกจากคลัง หลัง: เปลี่ยนชื่อเป็น เบิกอะไหล่" },
          { sel: "#note", note: "ก่อน: ไม่มี หลัง: เพิ่มข้อความบอกว่าเลือกได้เฉพาะอะไหล่ที่มีของในคลัง" },
        ],
      },
    },
    {
      name: "5-flow",
      open: ({ page, url }) => page.goto(url),
      steps: [
        { name: "เปิดหน้า", run: () => {}, marks: { main: ["#pick"], branch: ["#pick", "#note"] } },
        { name: "กดปุ่ม", run: ({ page }) => page.click("#pick"), marks: { main: ["#done"], branch: ["#note", "#done"] } },
      ],
      crop: [80, 130, 1360, 460],
    },
    { name: "4-auto", open: ({ page, url }) => page.goto(url), marks: "auto" },
    {
      name: "3-api",
      title: "GET /api/vehicles/12",
      json: ({ side }) =>
        side === "main"
          ? { id: 12, plate: "กข 1234", status: "repair", mileageKm: 120500 }
          : { id: 12, plate: "กข 1234", status: "done", doneAt: "2026-12-20", mileageKm: 120500, engineHours: 3400 },
    },
    { name: "2-new-screen", sides: ["branch"], open: ({ page, url }) => page.goto(url), crop: [80, 130, 1360, 460], mark: false },
  ],
};
