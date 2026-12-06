// Fails when public/admin/config.yml and the Zod schemas in src/content.config.ts disagree,
// or when facts.json has a key the editing panel cannot reach.   node scripts/check-cms-config.mjs
import { readFileSync } from 'node:fs';
import { parse } from 'yaml';

const cfg = parse(readFileSync('public/admin/config.yml', 'utf8'));
const src = readFileSync('src/content.config.ts', 'utf8');
const problems = [];

// 1. every schema key is a CMS field, and every CMS field is a schema key
const schemas = {};
for (const m of src.matchAll(/const (\w+) = defineCollection\(\{([\s\S]*?)\n\}\);/g)) {
  const folder = m[2].match(/base: '\.\/src\/content\/([\w-]+)'/)?.[1];
  const block = m[2].slice(m[2].indexOf('z.object({') + 10);
  const keys = [...block.matchAll(/^ {4}(\w+):/gm)].map((k) => k[1]);
  if (folder) schemas[folder] = keys;
}
const extraOk = { events: ['body'], pages: ['body'], newsletters: [] };
for (const col of cfg.collections.filter((c) => c.folder)) {
  const folder = col.folder.split('/').pop();
  const schema = schemas[folder];
  if (!schema) { problems.push(`no Zod schema found for CMS collection "${col.name}" (${col.folder})`); continue; }
  const fields = col.fields.map((f) => f.name);
  for (const k of schema) if (!fields.includes(k)) problems.push(`${folder}: schema key "${k}" is missing from config.yml`);
  for (const k of fields) if (!schema.includes(k) && !(extraOk[folder] ?? []).includes(k)) problems.push(`${folder}: config.yml field "${k}" is not in the schema`);
}
for (const folder of Object.keys(schemas)) {
  if (!cfg.collections.some((c) => c.folder?.endsWith('/' + folder))) problems.push(`schema collection "${folder}" has no CMS collection`);
}

// 2. facts.json keys, recursively
const facts = JSON.parse(readFileSync('src/data/facts.json', 'utf8'));
const fileFields = cfg.collections.find((c) => c.name === 'facts')?.files?.[0]?.fields ?? [];
function walk(obj, fields, path) {
  for (const [k, v] of Object.entries(obj)) {
    const f = fields.find((x) => x.name === k);
    if (!f) { problems.push(`facts.json: "${[...path, k].join('.')}" is missing from config.yml`); continue; }
    if (Array.isArray(v) && v[0] && typeof v[0] === 'object') walk(v[0], f.fields ?? [], [...path, k + '[]']);
    else if (v && typeof v === 'object' && !Array.isArray(v)) walk(v, f.fields ?? [], [...path, k]);
  }
}
walk(facts, fileFields, []);

if (problems.length) { console.error(problems.join('\n')); process.exit(1); }
console.log(`CMS config matches the schemas (${Object.keys(schemas).length} collections plus facts).`);
