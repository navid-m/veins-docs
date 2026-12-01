// @ts-check

const config = {
  title: "veins",
  tagline: "A fast, self-contained version control system",
  favicon: "img/veins.png",

  url: "https://veins.pages.dev",
  baseUrl: "/",
  trailingSlash: false,

  onBrokenLinks: "throw",

  markdown: {
    hooks: {
      onBrokenMarkdownLinks: "warn",
    },
  },

  i18n: {
    defaultLocale: "en",
    locales: ["en"],
  },

  presets: [
    [
      "classic",
      {
        docs: {
          routeBasePath: "/",
          sidebarPath: require.resolve("./sidebars.js"),
          breadcrumbs: true,
          showLastUpdateTime: false,
        },
        blog: false,
        theme: {
          customCss: require.resolve("./src/css/custom.css"),
        },
      },
    ],
  ],

  plugins: [
    [
      require.resolve("@easyops-cn/docusaurus-search-local"),
      {
        hashed: true,
        language: ["en"],
        docsRouteBasePath: "/",
        indexBlog: false,
        highlightSearchTermsOnTargetPage: true,
        explicitSearchResultPath: true,
      },
    ],
  ],

  themeConfig: {
    image: "img/veins.png",
    colorMode: {
      defaultMode: "light",
      respectPrefersColorScheme: true,
      disableSwitch: false,
    },
    navbar: {
      title: "veins",
      logo: {
        alt: "veins",
        src: "img/veins.png",
        width: 36,
        height: 36,
      },
      items: [
        {
          type: "docSidebar",
          sidebarId: "docs",
          position: "left",
          label: "Documentation",
        },
        {
          href: "https://veinsforge.top/navid/veins",
          label: "Source",
          position: "right",
        },
      ],
    },
    footer: {
      style: "light",
      links: [
        {
          title: "Documentation",
          items: [
            { label: "Start here", to: "/" },
            { label: "Command reference", to: "/commands" },
            { label: "Configuration", to: "/configuration" },
          ],
        },
        {
          title: "Project",
          items: [
            { label: "Source", href: "https://veinsforge.top/navid/veins" },
            { label: "Website", href: "https://veins.pages.dev" },
          ],
        },
      ],
      copyright: `(C) Navid M. - GPL-3.0-only`,
    },
  },
};

module.exports = config;
