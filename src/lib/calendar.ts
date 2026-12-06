import { getCollection } from 'astro:content';
import { TODAY } from './data';

export interface CalItem {
  id: string;
  title: string;
  start: string; // YYYY-MM-DD
  end: string; // YYYY-MM-DD, inclusive
  kind: 'Symposium' | 'RSG event' | 'Conference';
  group: string; // series (SCS, ESCS...) or RSG name
  rsgId: string | null;
  region: string;
  place: string | null;
  description: string | null;
  precision: 'day' | 'month';
  image: { src: string; alt: string; width: number; height: number } | null;
  href: string;
  external: boolean;
}

const SERIES_REGION: Record<string, string> = {
  SCS: 'International', ESCS: 'Europe', ASCS: 'Asia-Pacific', AfSCS: 'Africa', 'LA-SCS': 'Latin America',
};

export const todayIso = TODAY.toISOString().slice(0, 10);

export async function getCalendar() {
  const events = await getCollection('events');
  const rsgEvents = await getCollection('rsg-events');
  const rsgs = new Map((await getCollection('rsgs')).map((r) => [r.id, r]));
  const items: CalItem[] = [];
  let undated = 0;
  for (const e of events) {
    const cd = e.data.conferenceDates;
    if (!e.data.date && !cd) { undated++; continue; }
    items.push({
      id: `sc-${e.id}`, title: cd && !e.data.date ? `${e.data.title} (alongside ${cd.name})` : e.data.title, start: (e.data.date ?? cd!.start), end: (e.data.date ?? cd!.end), kind: 'Symposium', group: e.data.series,
      rsgId: null, region: SERIES_REGION[e.data.series], place: e.data.place, description: null, precision: 'day', image: null, href: `/events/${e.id}/`, external: false,
    });
  }
  for (const c of await getCollection('conferences')) {
    items.push({
      id: `conf-${c.id}`, title: c.data.name, start: c.data.start, end: c.data.end, kind: 'Conference', group: 'ISCB conferences', rsgId: null, region: 'International',
      place: c.data.place, description: c.data.student, precision: 'day', image: null, href: c.data.url, external: true,
    });
  }
  for (const e of rsgEvents) {
    const r = rsgs.get(e.data.rsg);
    const month = e.data.precision === 'month';
    const start = month ? `${e.data.start}-01` : e.data.start;
    const end = month ? new Date(Date.UTC(+e.data.start.slice(0, 4), +e.data.start.slice(5, 7), 0)).toISOString().slice(0, 10) : (e.data.end ?? e.data.start);
    items.push({
      id: `rsg-${e.id}`, title: e.data.title, start, end, kind: 'RSG event',
      group: r?.data.name ?? e.data.rsg, rsgId: e.data.rsg, region: r?.data.region ?? 'International', place: e.data.location,
      description: e.data.description, precision: e.data.precision,
      image: e.data.image && e.data.imageWidth && e.data.imageHeight ? { src: e.data.image, alt: e.data.imageAlt ?? e.data.title, width: e.data.imageWidth, height: e.data.imageHeight } : null, href: e.data.links[0]?.url ?? `/rsgs/${e.data.rsg}/`, external: !!e.data.links[0],
    });
  }
  items.sort((a, b) => a.start.localeCompare(b.start));
  return {
    items,
    undated,
    upcoming: items.filter((i) => i.end >= todayIso),
    past: items.filter((i) => i.end < todayIso).reverse(),
  };
}

export function fmtRange(i: { start: string; end: string; precision?: 'day' | 'month' }): string {
  if (i.precision === 'month') return new Date(i.start + 'T12:00:00Z').toLocaleDateString('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' });
  const f = (s: string, o: Intl.DateTimeFormatOptions) => new Date(s + 'T12:00:00Z').toLocaleDateString('en-GB', { ...o, timeZone: 'UTC' });
  if (i.start === i.end) return f(i.start, { day: 'numeric', month: 'long', year: 'numeric' });
  const a = new Date(i.start + 'T12:00:00Z'), b = new Date(i.end + 'T12:00:00Z');
  if (a.getUTCMonth() === b.getUTCMonth() && a.getUTCFullYear() === b.getUTCFullYear())
    return `${a.getUTCDate()} to ${f(i.end, { day: 'numeric', month: 'long', year: 'numeric' })}`;
  return `${f(i.start, { day: 'numeric', month: 'long' })} to ${f(i.end, { day: 'numeric', month: 'long', year: 'numeric' })}`;
}

export function monthKey(s: string): string {
  return new Date(s + 'T12:00:00Z').toLocaleDateString('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' });
}
