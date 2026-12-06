import type { APIRoute } from 'astro';
import { getCalendar } from '../lib/calendar';

const esc = (s: string) => s.replace(/\\/g, '\\\\').replace(/;/g, '\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
const fold = (line: string) => line.length <= 73 ? line : line.match(/.{1,73}/g)!.join('\r\n ');
const compact = (d: string) => d.replace(/-/g, '');
const nextDay = (d: string) => { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() + 1); return x.toISOString().slice(0, 10); };

export const GET: APIRoute = async ({ site }) => {
  const { items } = await getCalendar();
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+/, '');
  const origin = site?.origin ?? '';
  const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//ISCB Student Council//Shared calendar//EN', 'CALSCALE:GREGORIAN', 'X-WR-CALNAME:ISCB Student Council'];
  for (const i of items.filter((x) => x.precision === 'day')) { // month-only dates have no day to put in a calendar
    lines.push('BEGIN:VEVENT', `UID:${i.id}@iscbsc.org`, `DTSTAMP:${stamp}`,
      `DTSTART;VALUE=DATE:${compact(i.start)}`, `DTEND;VALUE=DATE:${compact(nextDay(i.end))}`,
      `SUMMARY:${esc(i.title)}`);
    if (i.place) lines.push(`LOCATION:${esc(i.place)}`);
    lines.push(`DESCRIPTION:${esc(`${i.kind}: ${i.group}${i.description ? '. ' + i.description : ''}`)}`);
    if (i.external || origin) lines.push(`URL:${i.external ? i.href : origin + i.href}`);
    lines.push('END:VEVENT');
  }
  lines.push('END:VCALENDAR');
  return new Response(lines.map(fold).join('\r\n') + '\r\n', { headers: { 'Content-Type': 'text/calendar; charset=utf-8' } });
};
