/**
 * Facts only the Student Council can supply, kept in facts.json so the editing
 * panel can change them. A null value renders nothing (or a neutral sentence)
 * on the public site, and a dashed "To be confirmed by the Executive Team" block
 * in review mode (add ?review to any URL). /review/ lists everything still missing.
 */
import data from './facts.json';

export interface Facts {
  renewal: { deadline: string | null; formUrl: string | null; templateUrl: string | null };
  funding: {
    calls: { label: string; opens: string | null; closes: string | null; decision: string | null }[];
    reimbursementRules: string | null;
    feeRules: string | null;
    maxPerEvent: string | null;
    applicationFormUrl: string | null;
    fellowshipCallUrl: string | null;
  };
  support: { tiers: { label: string; name: string | null; amount: string | null; benefits: string | null }[]; contact: string | null; brochureUrl: string | null };
  forms: { addEvent: string | null; digest: string | null; mentoring: string | null; slack: string | null; mentorOffer: string | null; submitOpportunity: string | null };
  resources: { logoPsd: string | null; logoSvg: string | null; slideTemplate: string | null; posterTemplate: string | null };
  governance: { nominationsCall: string | null; bylawsUrl: string | null; meetingNotesUrl: string | null; annualReportsUrl: string | null };
}

export const facts = data as Facts;

/** Where each fact is used, for the /review/ page. */
export const FACT_META: Record<string, { label: string; page: string; href: string }> = {
  'renewal.deadline': { label: 'Renewal deadline date', page: 'RSG renewal', href: '/rsgs/renewal/' },
  'renewal.formUrl': { label: 'Renewal Google Form link', page: 'RSG renewal', href: '/rsgs/renewal/' },
  'renewal.templateUrl': { label: 'Renewal DOCX template link', page: 'RSG renewal', href: '/rsgs/renewal/' },
  'funding.calls.*.opens': { label: 'Funding call opening date', page: 'Funding', href: '/funding/' },
  'funding.calls.*.closes': { label: 'Funding call deadline', page: 'Funding and Deadlines', href: '/funding/' },
  'funding.calls.*.decision': { label: 'Funding call decision date', page: 'Funding', href: '/funding/' },
  'funding.reimbursementRules': { label: 'Reimbursement rules', page: 'Funding', href: '/funding/' },
  'funding.feeRules': { label: 'Participant fee rules', page: 'Funding', href: '/funding/' },
  'funding.maxPerEvent': { label: 'Largest grant', page: 'Funding', href: '/funding/' },
  'funding.applicationFormUrl': { label: 'Funding application form link', page: 'Funding', href: '/funding/' },
  'funding.fellowshipCallUrl': { label: 'RSG Leader\u2019s Fellowship call link', page: 'Funding', href: '/funding/' },
  'support.tiers.*.name': { label: 'Sponsorship tier name', page: 'Support us', href: '/support/' },
  'support.tiers.*.amount': { label: 'Sponsorship tier contribution', page: 'Support us', href: '/support/' },
  'support.tiers.*.benefits': { label: 'Sponsorship tier benefits', page: 'Support us', href: '/support/' },
  'support.contact': { label: 'Dedicated sponsorship contact (falls back to et@iscbsc.org)', page: 'Support us', href: '/support/' },
  'support.brochureUrl': { label: 'Sponsorship brochure link', page: 'Support us', href: '/support/' },
  'forms.addEvent': { label: 'Add-an-event Google Form', page: 'Shared calendar', href: '/calendar/' },
  'forms.digest': { label: 'E-mail digest sign-up form', page: 'Newsletter and Home', href: '/newsletter/' },
  'forms.mentoring': { label: 'Mentoring request form', page: 'Mentoring', href: '/rsgs/mentoring/' },
  'forms.mentorOffer': { label: 'Mentor offer form', page: 'Mentoring', href: '/rsgs/mentoring/' },
  'forms.slack': { label: 'Slack invite link', page: 'Home and Newsletter', href: '/newsletter/' },
  'forms.submitOpportunity': { label: 'Opportunity submission form', page: 'Opportunities', href: '/opportunities/' },
  'resources.logoPsd': { label: 'RSG logo template (.psd)', page: 'RSG resources', href: '/rsgs/resources/' },
  'resources.logoSvg': { label: 'RSG logo template (.svg)', page: 'RSG resources', href: '/rsgs/resources/' },
  'resources.slideTemplate': { label: 'Slide template', page: 'RSG resources', href: '/rsgs/resources/' },
  'resources.posterTemplate': { label: 'Poster template', page: 'RSG resources', href: '/rsgs/resources/' },
  'governance.nominationsCall': { label: 'Current call for nominations', page: 'Governance', href: '/about/governance/' },
  'governance.bylawsUrl': { label: 'Bylaws or charter', page: 'Governance', href: '/about/governance/' },
  'governance.meetingNotesUrl': { label: 'Meeting notes', page: 'Governance', href: '/about/governance/' },
  'governance.annualReportsUrl': { label: 'Annual reports', page: 'Governance', href: '/about/governance/' },
};

/** Things that are missing but do not live in facts.json. */
export const OTHER_MISSING = [
  { label: 'Who is responsible for data collected through the forms, retention, and the data-request address', page: 'Privacy', href: '/privacy/' },
  { label: 'Length of an RSG mentoring pairing and who confirms matches', page: 'Mentoring', href: '/rsgs/mentoring/' },
  { label: 'Symposia Committee approval of the draft organiser\u2019s guide', page: 'Organise a symposium', href: '/events/organise/' },
  { label: 'First year of recognition for each RSG (firstRecognised in the RSG files)', page: 'Mentoring', href: '/rsgs/mentoring/' },
  { label: 'Internship and fellowship deadlines (src/content/opportunities)', page: 'Opportunities', href: '/opportunities/' },
  { label: 'Whether the 2015 RSG Start-up Kit rules are still current', page: 'Start an RSG', href: '/rsgs/start/' },
];

/** Every null leaf in facts.json, as a dotted path with array indices replaced by *. */
export function missingFacts(): { path: string; example: string; label: string; page: string; href: string }[] {
  const out: { path: string; example: string; label: string; page: string; href: string }[] = [];
  const walk = (v: unknown, path: string[], generic: string[]) => {
    if (v === null) {
      const g = generic.join('.');
      const m = FACT_META[g] ?? { label: g, page: 'Unknown', href: '/' };
      out.push({ path: g, example: path.join('.'), ...m });
    } else if (Array.isArray(v)) {
      v.forEach((x, i) => walk(x, [...path, String(i)], [...generic, '*']));
    } else if (typeof v === 'object' && v) {
      for (const [k, x] of Object.entries(v)) walk(x, [...path, k], [...generic, k]);
    }
  };
  walk(facts, [], []);
  return out;
}
