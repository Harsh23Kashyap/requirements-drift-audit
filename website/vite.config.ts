import { defineConfig, type Plugin } from "vite";

// SITE_BASE is the path the host serves the site under; Codex sets it at deploy time.
// SITE_URL is the public address (ending in /); when set, the share image becomes absolute and the canonical link is written.
const siteUrl = process.env.SITE_URL;

function publicAddress(): Plugin {
  return {
    name: "public-address",
    transformIndexHtml(html) {
      if (!siteUrl) return html;
      return html
        .replace('content="share.png"', `content="${siteUrl}share.png"`)
        .replace("<!-- canonical link waits for the published address -->", `<link rel="canonical" href="${siteUrl}">`);
    },
  };
}

export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [publicAddress()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
