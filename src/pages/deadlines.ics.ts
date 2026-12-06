import type { APIRoute } from 'astro';
import { getDeadlines } from '../lib/deadlines';

const esc = (s: string) => s.replace(/\\/g, '\\\\').replace(/;/g, '\;').replace(/,/g, '\\,');
const compact = (d: string) => d.replace(/-/g, '');
const next = (d: string) => { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() + 1); return x.toISOString().slice(0, 10); };

export const GET: APIRoute = async ({ site }) => {
  const { upcoming, past } = await getDeadlines();
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
  const origin = site?.origin ?? '';
  const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//ISCB Student Council//Deadlines//EN', 'X-WR-CALNAME:ISCB Student Council deadlines'];
  for (const i of [...upcoming, ...past]) {
    lines.push('BEGIN:VEVENT', `UID:deadline-${i.id}@iscbsc.org`, `DTSTAMP:${stamp}`, `DTSTART;VALUE=DATE:${compact(i.date!)}`, `DTEND;VALUE=DATE:${compact(next(i.date!))}`, `SUMMARY:${esc(i.title)}`);
    if (origin && i.href.startsWith('/')) lines.push(`URL:${origin}${i.href}`);
    lines.push('END:VEVENT');
  }
  lines.push('END:VCALENDAR');
  return new Response(lines.join('\r\n') + '\r\n', { headers: { 'Content-Type': 'text/calendar; charset=utf-8' } });
};
