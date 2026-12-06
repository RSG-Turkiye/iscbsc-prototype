import type { APIRoute } from 'astro';
import { getNews } from '../lib/news';

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

export const GET: APIRoute = async ({ site }) => {
  const origin = (site ?? new URL('http://localhost:4400')).origin;
  const { dated, undated } = await getNews();
  const item = (i: (typeof dated)[number]) => {
    const pub = i.date ? new Date(i.date.length === 7 ? i.date + '-15T12:00:00Z' : i.date + 'T12:00:00Z').toUTCString() : null;
    return `    <item>\n      <title>${esc(i.title)}</title>\n      <link>${origin}${i.href}</link>\n      <guid isPermaLink="false">${esc(i.kind + ':' + i.title)}</guid>\n${pub ? `      <pubDate>${pub}</pubDate>\n` : ''}${i.summary ? `      <description>${esc(i.summary)}</description>\n` : ''}    </item>`;
  };
  const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0">\n  <channel>\n    <title>ISCB Student Council</title>\n    <link>${origin}/news/</link>\n    <description>Newsletters, symposia and podcast episodes from the ISCB Student Council.</description>\n${[...dated, ...undated].map(item).join('\n')}\n  </channel>\n</rss>\n`;
  return new Response(xml, { headers: { 'Content-Type': 'application/rss+xml; charset=utf-8' } });
};
