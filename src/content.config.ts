import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// Every collection is one file per entry, so a volunteer can edit a single
// file. Anything the original site does not state is `null`, never a guess.

const rsgs = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/rsgs' }),
  schema: z.object({
    name: z.string(),
    country: z.string().nullable().default(null), // not on the source site; derived
    region: z.enum(['Africa', 'Asia-Pacific', 'Europe', 'Latin America', 'Middle East', 'North America']), // derived
    website: z.url().nullable().default(null),
    contact: z.email().nullable().default(null),
    // Year of the latest recognition table the RSG appears in; null = "recognised in the past".
    latestRecognised: z.number().int().nullable().default(null),
    // Not on the source site; the RSG Committee can fill it in per file.
    // From the 2026-12-06 research pass over each group's own website.
    description: z.string().nullable().default(null),
    founded: z.number().int().nullable().default(null),
    hosts: z.array(z.string()).default([]),
    social: z.record(z.string(), z.string()).default({}),
    lastActivity: z.string().nullable().default(null), // YYYY, YYYY-MM or YYYY-MM-DD
    siteStatus: z.enum(['live', 'redirects', 'dead', 'placeholder', 'compromised', 'no-website']).nullable().default(null),
    sources: z.array(z.url()).default([]),
    logo: z.string().nullable().default(null),
    logoSource: z.string().nullable().default(null), // where the logo file came from
    logoOnDark: z.boolean().default(false), // white-on-transparent: show on a navy tile
    // The only address the UI may link: null for dead, placeholder, compromised or unrelated-redirect sites.
    websiteLink: z.url().nullable().default(null),
    siteChecked: z.string().nullable().default(null), // date the site was last checked
    firstRecognised: z.number().int().nullable().default(null),
  }),
});

const events = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/events' }),
  schema: z.object({
    title: z.string(),
    series: z.enum(['SCS', 'ESCS', 'ASCS', 'AfSCS', 'LA-SCS']),
    year: z.number().int(),
    edition: z.string().nullable().default(null),
    date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).nullable().default(null), // ISO day, only when the post states it
    dateNote: z.string().nullable().default(null), // free text when only a month or a relation is stated
    venue: z.string().nullable().default(null),
    place: z.string().nullable().default(null),
    format: z.string().nullable().default(null),
    hero: z.string().nullable().default(null),
    website: z.url().nullable().default(null),
    contact: z.string().nullable().default(null),
    people: z.array(z.object({ group: z.string(), name: z.string(), detail: z.string().nullable().default(null), talk: z.string().optional() })).default([]),
    resources: z.array(z.object({ label: z.string(), url: z.string() })).default([]),
    social: z.array(z.object({ label: z.string(), url: z.string() })).default([]),
    conferenceDates: z.object({ name: z.string(), start: z.string(), end: z.string() }).nullable().default(null),
    gallery: z.array(z.object({ src: z.string(), alt: z.string(), caption: z.string(), width: z.number().int(), height: z.number().int() })).default([]),
    deadlines: z.array(z.object({ label: z.string(), date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/), type: z.enum(['deadline', 'date']).default('deadline') })).default([]),
    sourcePost: z.url(),
  }),
});

const people = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/people' }),
  schema: z.object({
    name: z.string(),
    affiliation: z.string().nullable().default(null),
    photo: z.string().nullable().default(null),
    executiveTitle: z.string().nullable().default(null),
    executiveOrder: z.number().int().nullable().default(null),
    bio: z.string().nullable().default(null),
    pastTitle: z.string().nullable().default(null),
  }),
});

const committees = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/committees' }),
  schema: z.object({
    name: z.string(),
    order: z.number().int(),
    description: z.string().nullable().default(null),
    contact: z.string().nullable().default(null),
    chair: z.string().nullable().default(null), // people id
    chairOpen: z.boolean().default(false),
    openSlots: z.number().int().nullable().default(null), // null = not stated on the source site
    members: z.array(z.object({ person: z.string(), role: z.string() })).default([]),
    note: z.string().nullable().default(null),
    call: z.string().nullable().default(null),
  }),
});

const podcast = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/podcast' }),
  schema: z.object({
    episode: z.number().int(),
    sourceCode: z.string().nullable().default(null), // "S3.02" as printed on the source; not renumbered
    title: z.string().nullable().default(null),
    spotify: z.url(),
    video: z.url().nullable().default(null),
    date: z.string().nullable().default(null), // the site's post dates are batch-import dates, so unused
    summary: z.string(),
    image: z.string().nullable().default(null),
    imageAlt: z.string().nullable().default(null),
    sourcePost: z.url(),
  }),
});

const newsletters = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/newsletters' }),
  schema: z.object({
    title: z.string(),
    month: z.string().regex(/^\d{4}-\d{2}$/),
    link: z.url().nullable().default(null),
    cover: z.string().nullable().default(null),
    body: z.string().nullable().default(null),
    sourcePost: z.url(),
  }),
});

const pages = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/pages' }),
  schema: z.object({
    title: z.string(),
    summary: z.array(z.string()).optional(),
    figure: z.string().nullable().optional().default(null),
    applyForm: z.url().optional(),
    stale: z.string().optional(),
    sourcePage: z.url(),
  }),
});

const rsgEvents = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/rsg-events' }),
  schema: z.object({
    title: z.string(),
    rsg: z.string(), // rsgs id, e.g. "turkiye"
    type: z.enum(['symposium', 'workshop', 'hackathon', 'meetup', 'webinar', 'other']),
    start: z.string().regex(/^\d{4}-\d{2}(-\d{2})?$/),
    end: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).nullable().default(null),
    precision: z.enum(['day', 'month']).default('day'),
    when: z.string(),
    location: z.string().nullable().default(null),
    description: z.string().nullable().default(null),
    links: z.array(z.object({ label: z.string(), url: z.url() })).default([]),
    image: z.string().nullable().default(null),
    imageAlt: z.string().nullable().default(null),
    imageWidth: z.number().int().nullable().default(null),
    imageHeight: z.number().int().nullable().default(null),
    imageSource: z.string().nullable().default(null),
    source: z.string().default(''),
  }),
});

const conferences = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/conferences' }),
  schema: z.object({
    name: z.string(),
    start: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
    end: z.string().regex(/^\d{4}-\d{2}-\d{2}$/),
    place: z.string().nullable().default(null),
    url: z.url(),
    student: z.string().nullable().default(null),
    deadlines: z.array(z.object({ label: z.string(), date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/), url: z.string().optional() })).default([]),
    note: z.string().nullable().default(null),
    source: z.string().default(''),
  }),
});

const talks = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/talks' }),
  schema: z.object({
    channel: z.string(),
    url: z.url(),
    rsg: z.string().nullable().default(null),
    order: z.number().int().default(0),
    videos: z.array(z.object({ id: z.string(), title: z.string(), date: z.string().nullable().default(null) })).default([]),
  }),
});

const testimonials = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/testimonials' }),
  schema: z.object({
    quote: z.string(),
    person: z.string(),
    role: z.string(),
    order: z.number().int().default(0),
  }),
});

const tasks = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/tasks' }),
  schema: z.object({
    committee: z.string(),
    title: z.string(),
    what: z.string(),
    skills: z.string(),
    effort: z.enum(['One-off', 'Recurring', 'Ongoing']),
    gap: z.string(), // the visible gap in the site data this task comes from
    order: z.number().int(),
  }),
});

const opportunities = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/opportunities' }),
  schema: z.object({
    type: z.enum(['position', 'internship', 'fellowship', 'call']),
    title: z.string(),
    host: z.string(),
    region: z.string(),
    description: z.string(),
    deadline: z.string().regex(/^\d{4}-\d{2}-\d{2}$/).nullable().default(null), // null = To be confirmed
    // For RSG funding calls the deadline lives in src/data/facts.ts (index into funding.calls).
    callIndex: z.number().int().nullable().default(null),
    link: z.string().nullable().default(null),
    linkLabel: z.string().default('Details'),
  }),
});

export const collections = { opportunities, rsgs, events, people, committees, podcast, newsletters, pages, 'rsg-events': rsgEvents, tasks, conferences, talks, testimonials };
