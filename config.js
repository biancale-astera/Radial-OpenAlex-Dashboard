/*
 * Dashboard settings for Radial
 * -----------------------------
 * Everything here is sent to the browser, so anyone visiting the page can read it.
 *
 * The programs themselves (names, colors and which works count) are defined in
 * programs.json. Run `python3 scripts/refresh_works.py` after editing it; that
 * rewrites works.js, which this file reads below.
 */
window.DASHBOARD_CONFIG = {
  // Shown in the browser tab and the page header
  title: "Radial Research Outputs",

  // Short name for the group, used in headings such as "Radial Collaboration Heatmap"
  groupName: "Radial",

  // Label for the option that combines every program below
  allInstitutionsLabel: "All Radial programs",

  // What one member of the group is called in on-screen messages
  memberNoun: "program",

  // Sent to OpenAlex with each request so they can contact you about heavy usage.
  // Use an address you are comfortable sharing with OpenAlex. Empty sends none.
  contactEmail: "",

  // Optional OpenAlex API key (https://openalex.org/settings/api).
  // Anything put here is visible to every visitor; a server-side proxy is safer.
  openAlexApiKey: "",

  // Optional Google Analytics 4 measurement ID, e.g. "G-XXXXXXXXXX". Leave empty to disable.
  googleAnalyticsId: "",

  // Earliest year offered in the year filters (Radial's first program started in June 2025)
  minYear: 2025,

  // Optional image shown at the top of the UN SDGs tab, e.g. "images/un_sdgs.png".
  sdgImage: "",

  // OpenAlex work types to count. Radial publishes datasets, software and Stacks
  // publications (type "other") alongside papers, so the list is wider than the default.
  workTypes: [
    "article", "preprint", "review", "report", "dataset", "software", "software-paper",
    "data-paper", "other", "book", "book-chapter", "editorial", "letter",
    "conference-paper", "conference-abstract", "supplementary-materials",
    "dissertation", "peer-review"
  ],

  // Radial's own institution records in OpenAlex (Radial, Astera Institute). They are
  // left out of the "collaborating partners" table and maps.
  selfInstitutions: (window.DASHBOARD_WORKSETS || {}).selfInstitutions || [],

  // One entry per program, taken from works.js. Each program is a curated list of
  // OpenAlex works, not an institution ID (see README, "Members defined by work lists").
  institutions: ((window.DASHBOARD_WORKSETS || {}).programs || []).map(function (p) {
    return { name: p.name, id: p.key, color: p.color };
  })
};
