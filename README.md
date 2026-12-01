# Veins documentation

The documentation is a Docusaurus site written in Markdown. Pages live in `docs/`, the sidebar is defined in `sidebars.js`, and the theme overrides are in `src/css/custom.css`.

```sh
npm install
npm run start
npm run build
```

`npm run start` runs a local development server with hot reload. `npm run build` writes the static site to `build/`, and `npm run serve` previews the production build. The site uses the IBM Plex Sans and IBM Plex Mono fonts stored under `static/fonts`, the veins icon under `static/img`, and Docusaurus local search.

Adding a page means creating a Markdown file under `docs/` and adding its document ID to `sidebars.js`. No generator script or Git checkout is required.
