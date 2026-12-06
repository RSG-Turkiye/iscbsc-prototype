#!/usr/bin/env node
// Recheck every RSG website listed in src/content/rsgs/*.json.
//
//   node tools/check-rsg-sites.mjs              check all sites
//   node tools/check-rsg-sites.mjs --only=iran,belgium
//
// For each site: HTTP status, the final URL after following redirects, whether
// the redirect leaves the original registrable domain, and whether the page
// title or body mentions common spam words. Writes tools/reports/rsg-site-check-<date>.json
// and prints a table. Node 22+ (global fetch), no dependencies. Be polite: one
// request at a time, a short pause between sites, and run it rarely.

import { readdir, readFile, writeFile, mkdir } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const only = (process.argv.find((a) => a.startsWith('--only=')) ?? '').slice(7).split(',').filter(Boolean);
const SPAM = /\b(casino|betting|slot gacor|gambling|poker|bet365|viagra|escort|porn)\b/gi;
const TWO_PART = new Set(['co.uk', 'org.uk', 'ac.uk', 'com.au', 'org.au', 'co.jp', 'ac.jp', 'co.za', 'org.za', 'com.br', 'com.ar']);

// Naive registrable domain: last two labels, or last three for a few known two-part suffixes.
function registrable(host) {
  const parts = host.replace(/^www\./, '').split('.');
  const tail2 = parts.slice(-2).join('.');
  return TWO_PART.has(tail2) ? parts.slice(-3).join('.') : tail2;
}

async function fetchFollow(url, hops = 6) {
  const trail = [];
  let current = url;
  for (let i = 0; i <= hops; i++) {
    const res = await fetch(current, { redirect: 'manual', signal: AbortSignal.timeout(20000), headers: { 'user-agent': 'Mozilla/5.0 (RSG site checker)', accept: 'text/html,*/*' } });
    trail.push({ url: current, status: res.status });
    const loc = res.headers.get('location');
    if (res.status >= 300 && res.status < 400 && loc) { current = new URL(loc, current).href; continue; }
    return { res, finalUrl: current, trail };
  }
  throw new Error('too many redirects');
}

const dir = path.join(root, 'src/content/rsgs');
const rsgs = [];
for (const f of (await readdir(dir)).filter((f) => f.endsWith('.json')).sort()) {
  const d = JSON.parse(await readFile(path.join(dir, f), 'utf8'));
  const slug = f.replace('.json', '');
  if (only.length && !only.includes(slug)) continue;
  rsgs.push({ slug, name: d.name, website: d.website, websiteLink: d.websiteLink ?? null });
}

const report = [];
for (const r of rsgs) {
  const row = { slug: r.slug, name: r.name, listed: r.website, checkedAt: new Date().toISOString() };
  if (!r.website) { report.push({ ...row, result: 'no-website' }); continue; }
  try {
    const { res, finalUrl, trail } = await fetchFollow(r.website);
    const body = (await res.text()).slice(0, 200_000);
    const title = (body.match(/<title[^>]*>([^<]*)/i)?.[1] ?? '').trim().slice(0, 120);
    const spamHits = [...new Set((title + ' ' + body).match(SPAM)?.map((s) => s.toLowerCase()) ?? [])];
    const crossDomain = registrable(new URL(r.website).hostname) !== registrable(new URL(finalUrl).hostname);
    const flags = [];
    if (res.status >= 400) flags.push(`http-${res.status}`);
    if (crossDomain) flags.push('redirects-to-other-domain');
    // A redirect to the address we already link (the "final" address in the data) is expected.
    const expectedFinal = r.websiteLink && registrable(new URL(r.websiteLink).hostname) === registrable(new URL(finalUrl).hostname);
    if (spamHits.length) flags.push('spam-words');
    report.push({ ...row, status: res.status, finalUrl, hops: trail.length - 1, title, crossDomain, spamHits, flags, expectedFinal: !!expectedFinal, result: flags.length ? 'review' : 'ok' });
  } catch (e) {
    report.push({ ...row, error: String(e.cause?.code ?? e.message), flags: ['unreachable'], result: 'review' });
  }
  await new Promise((ok) => setTimeout(ok, 700));
}

const outDir = path.join(root, 'tools/reports');
await mkdir(outDir, { recursive: true });
const out = path.join(outDir, `rsg-site-check-${new Date().toISOString().slice(0, 10)}.json`);
await writeFile(out, JSON.stringify(report, null, 2) + '\n');
console.table(report.map((r) => ({ rsg: r.name, status: r.status ?? r.error ?? '-', final: (r.finalUrl ?? '').slice(0, 42), flags: (r.flags ?? []).join(',') , result: r.result })));
// What needs a human: a group we link that now misbehaves, or a group we do NOT link that looks healthy again.
const rsgByslug = Object.fromEntries(rsgs.map((r) => [r.slug, r]));
const problems = [];
const recovered = [];
for (const r of report) {
  const linked = !!rsgByslug[r.slug].websiteLink;
  const bad = (r.flags ?? []).filter((f) => f === 'unreachable' || f === 'spam-words' || f.startsWith('http-') || (f === 'redirects-to-other-domain' && !r.expectedFinal));
  if (linked && bad.length) problems.push(`- **${r.name}**: ${bad.join(', ')}${r.finalUrl ? ` (now at ${r.finalUrl})` : ''}`);
  if (!linked && r.listed && r.status === 200 && !(r.flags ?? []).length) recovered.push(`- **${r.name}** answers normally again (${r.listed}). Check it by hand before linking it.`);
}
await writeFile(path.join(outDir, 'problems.md'), problems.length || recovered.length
  ? `${problems.length ? `### Linked sites that need attention\n\n${problems.join('\n')}\n\n` : ''}${recovered.length ? `### Unlinked sites that look healthy again\n\n${recovered.join('\n')}\n\n` : ''}Report generated ${new Date().toISOString().slice(0, 10)} by tools/check-rsg-sites.mjs.\n`
  : '');
console.log(`${problems.length} linked site(s) need attention, ${recovered.length} unlinked site(s) look healthy again.`);
console.log(`${report.filter((r) => r.result === 'review').length} of ${report.length} need review. Report: ${path.relative(root, out)}`);
