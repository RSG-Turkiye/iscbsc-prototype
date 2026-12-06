import { getCollection, type CollectionEntry } from 'astro:content';

export type Event = CollectionEntry<'events'>;

export const SERIES: Record<string, { name: string; short: string; blurb: string }> = {
  SCS: { name: 'Student Council Symposium', short: 'SCS', blurb: 'An annual symposium organised by the ISCB Student Council, held alongside major conferences such as ISMB and ISMB/ECCB.' },
  ESCS: { name: 'European Student Council Symposium', short: 'ESCS', blurb: 'A regional symposium for students and early-career researchers in Europe. It precedes ECCB.' },
  ASCS: { name: 'Asian Student Council Symposium', short: 'ASCS', blurb: 'A regional event for the Asian computational biology community.' },
  AfSCS: { name: 'African Student Council Symposium', short: 'AfSCS', blurb: 'A symposium dedicated to students and researchers in Africa.' },
  'LA-SCS': { name: 'Latin American Student Council Symposium', short: 'LA-SCS', blurb: 'A regional event for the Latin American computational biology community.' },
};

/** Build date. Upcoming/past is derived from it; nothing is hand-labelled. */
export const TODAY = new Date();

export function isPast(e: Event): boolean {
  const d = e.data;
  if (d.date) return new Date(d.date + 'T23:59:59Z') < TODAY;
  if (d.conferenceDates) return new Date(d.conferenceDates.end + 'T23:59:59Z') < TODAY;
  return d.year < TODAY.getUTCFullYear();
}

export function dateLabel(e: Event, upcomingFallback = 'Date to be announced'): string {
  const d = e.data;
  if (d.date) {
    return new Date(d.date + 'T12:00:00Z').toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  }
  if (d.dateNote) return d.dateNote;
  if (d.conferenceDates) {
    const f = (x: string, o: Intl.DateTimeFormatOptions) => new Date(x + 'T12:00:00Z').toLocaleDateString('en-GB', { ...o, timeZone: 'UTC' });
    const a = d.conferenceDates;
    return `Alongside ${a.name}, ${new Date(a.start + 'T12:00:00Z').getUTCDate()} to ${f(a.end, { day: 'numeric', month: 'long', year: 'numeric' })}`;
  }
  return isPast(e) ? String(d.year) : upcomingFallback;
}

function sortKey(e: Event): string {
  return e.data.date ?? e.data.conferenceDates?.start ?? `${e.data.year}-00-00`;
}

export async function getEvents() {
  const all = await getCollection('events');
  const sorted = all.sort((a, b) => sortKey(b).localeCompare(sortKey(a)));
  return {
    all: sorted,
    upcoming: sorted.filter((e) => !isPast(e)).reverse(),
    past: sorted.filter(isPast),
  };
}

export async function getRsgs() {
  const all = (await getCollection('rsgs')).sort((a, b) => a.data.name.localeCompare(b.data.name));
  const years = all.map((r) => r.data.latestRecognised).filter((y): y is number => y !== null);
  const currentYear = Math.max(...years);
  return {
    all,
    currentYear,
    current: all.filter((r) => r.data.latestRecognised === currentYear),
    earlier: all.filter((r) => r.data.latestRecognised !== currentYear),
  };
}

export async function getPeople() {
  const people = await getCollection('people');
  return new Map(people.map((p) => [p.id, p]));
}

export async function getPodcast() {
  return (await getCollection('podcast')).sort((a, b) => b.data.episode - a.data.episode);
}

export function episodeTitle(p: CollectionEntry<'podcast'>): string {
  return p.data.title ? `Episode ${p.data.episode}: ${p.data.title}` : `Episode ${p.data.episode}`;
}

export const SOCIAL = [
  { name: 'Facebook', href: 'https://www.facebook.com/iscbsc' },
  { name: 'X (Twitter)', href: 'https://twitter.com/iscbsc' },
  { name: 'LinkedIn', href: 'https://www.linkedin.com/company/iscb-student-council/' },
  { name: 'Instagram', href: 'https://www.instagram.com/iscb_sc/' },
  { name: 'YouTube (webinars)', href: 'https://www.youtube.com/@ISCBSCWebinars' },
];

export const FORMS = {
  join: 'https://docs.google.com/forms/d/11ex6lbKoGYXEJUmKQa6W8uY5-0eeL5XpQEHgEnOWSH8/viewform',
  volunteer: 'https://docs.google.com/forms/d/e/1FAIpQLSeOEOkzoFGuPCp21WFa9s1Jyf1N0L42iUUxFr4nT9K4GKFcJg/viewform',
  symposiaVolunteers: 'https://docs.google.com/forms/d/e/1FAIpQLSdy9uu57GKGPiaWzEZpnb7gjDqFlVBd7lEuYR8K_Llx99YJmQ/viewform',
  startRsg: 'https://docs.google.com/forms/d/e/1FAIpQLSf_JHv7cVUVfxUfJGtMVQ_R6GYSf0BBXPU_57Qu3nGLoFLAUQ/viewform?usp=dialog',
  internshipInterest: 'https://forms.gle/Rp1je2wXWv4JH86e6',
};

export interface NavItem { label: string; href: string; children?: { label: string; href: string }[] }
export const NAV: NavItem[] = [
  { label: 'About', href: '/about/', children: [
    { label: 'About the Student Council', href: '/about/' },
    { label: 'History and impact', href: '/about/history/' },
    { label: 'FAQ', href: '/faq/' },
  ] },
  { label: 'Organisation', href: '/organisation/' },
  { label: 'RSGs', href: '/rsgs/', children: [
    { label: 'Directory and map', href: '/rsgs/' },
    { label: 'Start an RSG', href: '/rsgs/start/' },
    { label: 'Renewal', href: '/rsgs/renewal/' },
    { label: 'Mentoring', href: '/rsgs/mentoring/' },
    { label: 'Resources', href: '/rsgs/resources/' },
    { label: 'Website status', href: '/rsgs/status/' },
  ] },
  { label: 'Events', href: '/events/', children: [
    { label: 'Symposia', href: '/events/' },
    { label: 'Shared calendar', href: '/calendar/' },
    { label: 'Organise a symposium', href: '/events/organise/' },
  ] },
  { label: 'Funding', href: '/funding/', children: [
    { label: 'Funding programmes', href: '/funding/' },
    { label: 'Opportunities', href: '/opportunities/' },
  ] },
  { label: 'Internships', href: '/internships/' },
  { label: 'News', href: '/newsletter/', children: [
    { label: 'Latest news', href: '/news/' },
    { label: 'Newsletter and digest', href: '/newsletter/' },
    { label: 'Podcast', href: '/podcast/' },
    { label: 'Talks archive', href: '/talks/' },
  ] },
];
export const GET_INVOLVED = [
  { label: 'Join the Student Council', href: '/get-involved/' },
  { label: 'Volunteer board', href: '/volunteer/' },
  { label: 'Support us', href: '/support/' },
];
export const RSG_SECTION = [
  { label: 'Directory and map', href: '/rsgs/' },
  { label: 'Start an RSG', href: '/rsgs/start/' },
  { label: 'Renewal', href: '/rsgs/renewal/' },
  { label: 'Mentoring', href: '/rsgs/mentoring/' },
  { label: 'Resources', href: '/rsgs/resources/' },
  { label: 'Website status', href: '/rsgs/status/' },
];
export const INVOLVED_SECTION = GET_INVOLVED;


const esc = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
function inline(t: string): string {
  return esc(t)
    .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)/g, '<a href="$2" rel="noopener">$1</a>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/&lt;(https?:\/\/[^&\s]+)&gt;/g, '<a href="$1" rel="noopener">$1</a>');
}
/** Tiny renderer for the plain Markdown the extract script writes: paragraphs, ## headings, - lists, links. */
export function mdLite(src: string): string {
  return src.split(/\n{2,}/).map((blk) => {
    const lines = blk.split('\n');
    if (lines.every((l) => l.startsWith('- '))) return `<ul>${lines.map((l) => `<li>${inline(l.slice(2))}</li>`).join('')}</ul>`;
    if (blk.startsWith('## ')) return `<h2>${inline(blk.slice(3))}</h2>`;
    return `<p>${inline(blk.replace(/\n/g, ' '))}</p>`;
  }).join('\n');
}

/** "Active · Nov 2026" when the latest dated activity is within a year of the build date, else "Last update 2023". */
export function activityLabel(last: string | null): string {
  if (!last) return 'No dated activity found';
  const [y, m] = last.split('-').map(Number);
  const fmt = m ? new Date(Date.UTC(y, m - 1, 15)).toLocaleDateString('en-GB', { month: 'short', year: 'numeric', timeZone: 'UTC' }) : String(y);
  const monthsAgo = (TODAY.getUTCFullYear() - y) * 12 + (TODAY.getUTCMonth() + 1 - (m ?? 6));
  return monthsAgo <= 12 ? `Active · ${fmt}` : `Last update ${fmt}`;
}

export const SOCIAL_LABEL: Record<string, string> = {
  twitter: 'X (Twitter)', facebook: 'Facebook', facebook_group: 'Facebook group', instagram: 'Instagram', linkedin: 'LinkedIn',
  youtube: 'YouTube', github: 'GitHub', slack: 'Slack', discord: 'Discord', telegram: 'Telegram', whatsapp: 'WhatsApp',
  whatsapp_channel: 'WhatsApp channel', luma: 'Luma', linktree: 'Linktree', kakaotalk: 'KakaoTalk', email: 'Email',
  bluesky: 'Bluesky', twitch: 'Twitch',
};

export const initials = (n: string) => n.replace(/^RSG-?\s*/, '').split(/[\s-]+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join('').toUpperCase();

export function activityDate(last: string | null): string {
  if (!last) return 'No dated activity found';
  const [y, m, d] = last.split('-').map(Number);
  if (!m) return String(y);
  return new Date(Date.UTC(y, m - 1, d ?? 15)).toLocaleDateString('en-GB', { ...(d ? { day: 'numeric' } : {}), month: 'long', year: 'numeric', timeZone: 'UTC' });
}
