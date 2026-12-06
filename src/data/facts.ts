/**
 * Facts only the Student Council can supply. Every `null` below renders as a
 * "To be confirmed by the Executive Team" block on the page that needs it, so
 * the structure is visible while the fact is missing. Fill a value in and the
 * placeholder disappears; nothing else needs to change.
 */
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
}

export const facts: Facts = {
  renewal: { deadline: null, formUrl: null, templateUrl: null },
  funding: {
    calls: [
      { label: 'Call 1', opens: null, closes: null, decision: null },
      { label: 'Call 2', opens: null, closes: null, decision: null },
      { label: 'Call 3', opens: null, closes: null, decision: null },
    ],
    reimbursementRules: null,
    feeRules: null,
    maxPerEvent: null,
    applicationFormUrl: null,
    fellowshipCallUrl: null,
  },
  support: {
    tiers: [
      { label: 'Tier 1', name: null, amount: null, benefits: null },
      { label: 'Tier 2', name: null, amount: null, benefits: null },
      { label: 'Tier 3', name: null, amount: null, benefits: null },
    ],
    contact: null,
    brochureUrl: null,
  },
  forms: { addEvent: null, digest: null, mentoring: null, slack: null, mentorOffer: null, submitOpportunity: null },
  resources: { logoPsd: null, logoSvg: null, slideTemplate: null, posterTemplate: null },
};
