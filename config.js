/*
 * Dashboard settings
 * ------------------
 * Edit this file to point the dashboard at your own group of institutions.
 * Everything here is sent to the browser, so anyone visiting the page can read it.
 */
window.DASHBOARD_CONFIG = {
  // Shown in the browser tab and the page header
  title: "SEC Publication Dashboard",

  // Short name for the group, used in headings such as "SEC Collaboration Heatmap"
  groupName: "SEC",

  // Label for the option that combines every institution below
  allInstitutionsLabel: "All SEC Institutions",

  // Sent to OpenAlex with each request so they can contact you about heavy usage.
  // Use an address you are comfortable sharing with OpenAlex.
  contactEmail: "you@example.org",

  // Optional OpenAlex API key (https://openalex.org/settings/api).
  // Without one, OpenAlex allows roughly 1,000 requests per day per IP address.
  // Anything put here is visible to every visitor; a server-side proxy is safer.
  openAlexApiKey: "",

  // Optional Google Analytics 4 measurement ID, e.g. "G-XXXXXXXXXX". Leave empty to disable.
  googleAnalyticsId: "",

  // Earliest year offered in the year filters
  minYear: 2010,

  // Optional image shown at the top of the UN SDGs tab, e.g. "images/un_sdgs.png".
  // Leave empty to hide it. Check the UN's usage guidelines before using their SDG graphics.
  sdgImage: "",

  // Institutions to include. Find OpenAlex IDs at https://openalex.org (search an institution;
  // the ID starts with "I"). Colors are used for the institution badge and benchmark chart.
  institutions: [
    { name: "University of Alabama", id: "I17301866", color: "#9E1B32" },
    { name: "University of Arkansas", id: "I78715868", color: "#9D2235" },
    { name: "Auburn University", id: "I82497590", color: "#EE7624" },
    { name: "University of Florida", id: "I33213144", color: "#0021A5" },
    { name: "University of Georgia", id: "I165733156", color: "#BA0C2F" },
    { name: "University of Kentucky", id: "I143302722", color: "#0033a0" },
    { name: "Louisiana State University", id: "I121820613", color: "#461D7C" },
    { name: "University of Mississippi", id: "I368840534", color: "#CE1126" },
    { name: "Mississippi State University", id: "I99041443", color: "#5D1725" },
    { name: "University of Missouri", id: "I76835614", color: "#4A596E" },
    { name: "University of Oklahoma", id: "I8692664", color: "#841617" },
    { name: "University of South Carolina", id: "I155781252", color: "#73000A" },
    { name: "University of Tennessee", id: "I75027704", color: "#FF8200" },
    { name: "The University of Texas at Austin", id: "I86519309", color: "#BF5700" },
    { name: "Texas A&M University", id: "I91045830", color: "#500000" },
    { name: "Vanderbilt University", id: "I200719446", color: "#866D4B" }
  ]
};
