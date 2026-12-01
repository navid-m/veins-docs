/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  docs: [
    {
      type: "category",
      label: "Start",
      collapsed: false,
      items: ["index", "install", "quickstart"],
    },
    {
      type: "category",
      label: "Fundamentals",
      collapsed: false,
      items: ["concepts", "changes", "history", "bookmarks"],
    },
    {
      type: "category",
      label: "Common Functionality",
      collapsed: false,
      items: ["files", "conflicts", "remotes", "git"],
    },
    {
      type: "category",
      label: "Reference",
      collapsed: false,
      items: [
        "commands",
        "configuration",
        "internals",
        "performance",
        "recovery",
      ],
    },
  ],
};

module.exports = sidebars;
