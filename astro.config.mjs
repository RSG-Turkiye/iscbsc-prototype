import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig({
  output: 'static',
  // Astro 7 defaults to 'jsx', which drops whitespace between elements on
  // separate lines. The sister site keeps the Astro 5 behaviour; so do we.
  compressHTML: true,
  vite: { plugins: [tailwindcss()] },
});
