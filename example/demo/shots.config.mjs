const page = (side) => new URL(`./${side}.html`, import.meta.url).href;

export default {
  urls: { main: page("main"), branch: page("branch") },
  shots: [
    {
      name: "1-button",
      open: ({ page, url }) => page.goto(url),
      marks: { main: ["#pick"], branch: ["#pick", "#note"] },
    },
    { name: "2-new-screen", sides: ["branch"], open: ({ page, url }) => page.goto(url), crop: [80, 130, 1360, 460], mark: false },
  ],
};
