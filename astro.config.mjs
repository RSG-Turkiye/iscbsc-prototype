import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';

// Absolute URLs (RSS, calendar feeds) need a site address. Set SITE_URL when deploying.
export default defineConfig({
  site: process.env.SITE_URL ?? 'http://localhost:4400',
  output: 'static',
  // Astro 7 defaults to 'jsx', which drops whitespace between elements on
  // separate lines. The sister site keeps the Astro 5 behaviour; so do we.
  compressHTML: true,
  vite: { plugins: [tailwindcss()] },
});
