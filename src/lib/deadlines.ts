import { getCollection } from 'astro:content';
import { facts } from '../data/facts';
import { todayIso } from './calendar';

export interface Deadline {
  id: string;
  type: 'Renewal' | 'Funding call' | 'Symposium' | 'Conference' | 'Opportunity';
  title: string;
  date: string | null; // YYYY-MM-DD; null = not yet set
  href: string;
}

export async function getDeadlines() {
  const items: Deadline[] = [];
  items.push({ id: 'renewal', type: 'Renewal', title: 'RSG recognition renewal', date: facts.renewal.deadline, href: '/rsgs/renewal/' });
  facts.funding.calls.forEach((c, i) => items.push({ id: `call-${i + 1}`, type: 'Funding call', title: `RSG funding program, ${c.label.toLowerCase()}: applications close`, date: c.closes, href: '/funding/' }));
  for (const e of await getCollection('events')) {
    e.data.deadlines.filter((d) => d.type === 'deadline').forEach((d, i) => items.push({ id: `${e.id}-${i}`, type: 'Symposium', title: `${e.data.title}: ${d.label.toLowerCase()}`, date: d.date, href: `/events/${e.id}/` }));
  }
  for (const c of await getCollection('conferences')) {
    c.data.deadlines.forEach((d, i) => items.push({ id: `${c.id}-${i}`, type: 'Conference', title: `${c.data.name.split(':')[0]}: ${d.label.toLowerCase()}`, date: d.date, href: d.url ?? c.data.url }));
  }
  for (const o of await getCollection('opportunities')) {
    if (o.data.callIndex === null) items.push({ id: `opp-${o.id}`, type: 'Opportunity', title: `${o.data.title}: deadline`, date: o.data.deadline, href: o.data.link ?? '/opportunities/' });
  }
  const dated = items.filter((i) => i.date);
  return {
    items,
    upcoming: dated.filter((i) => i.date! >= todayIso).sort((a, b) => a.date!.localeCompare(b.date!)),
    past: dated.filter((i) => i.date! < todayIso).sort((a, b) => b.date!.localeCompare(a.date!)),
    undated: items.filter((i) => !i.date),
  };
}
