import { getCollection } from 'astro:content';
import { getPodcast, episodeTitle } from './data';

export interface NewsItem {
  title: string;
  kind: 'Newsletter' | 'Symposium' | 'Podcast';
  date: string | null; // YYYY-MM-DD or YYYY-MM; null = no reliable date
  href: string;
  summary: string | null;
}

/** One feed from newsletters, symposia with a stated date, and podcast episodes (which have no reliable date). */
export async function getNews() {
  const items: NewsItem[] = [];
  for (const n of await getCollection('newsletters')) {
    items.push({ title: n.data.title, kind: 'Newsletter', date: n.data.month, href: '/newsletter/', summary: null });
  }
  for (const e of await getCollection('events')) {
    if (e.data.date) {
      items.push({ title: `${e.data.title}${e.data.edition ? `, ${e.data.edition} edition` : ''}`, kind: 'Symposium', date: e.data.date, href: `/events/${e.id}/`, summary: e.data.place });
    }
  }
  const dated = items.sort((a, b) => b.date!.localeCompare(a.date!));
  const undated: NewsItem[] = (await getPodcast()).map((p) => ({
    title: episodeTitle(p), kind: 'Podcast' as const, date: null, href: '/podcast/', summary: null,
  }));
  return { dated, undated };
}

export function newsDate(d: string): string {
  const [y, m, day] = d.split('-').map(Number);
  return new Date(Date.UTC(y, m - 1, day ?? 15)).toLocaleDateString('en-GB', { ...(day ? { day: 'numeric' } : {}), month: 'long', year: 'numeric', timeZone: 'UTC' });
}
