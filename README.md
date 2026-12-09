# OpenAlex Publication Dashboard

A single-page dashboard for exploring the research output of a group of institutions (a conference, consortium, or university system) using open data from [OpenAlex](https://openalex.org). It runs entirely in the browser and needs no database, server-side code or build step.

This copy is configured for **Radial**, the life-science division of the Astera Institute, and shows the research outputs of each Radial-funded program (Prism, OpenADMET, The Deliverome Project, Residency). It is a fork of [brawlins4/OpenAlex-Dashboard](https://github.com/brawlins4/OpenAlex-Dashboard), which ships configured for the 16 Southeastern Conference universities. The fork adds one feature: a member of the group can be a curated list of works instead of an OpenAlex institution. See [Radial setup](#radial-setup-programs-as-work-lists).

**Contents**

- [Features](#features)
- [Radial setup: programs as work lists](#radial-setup-programs-as-work-lists)
- [Quick start](#quick-start)
- [Project files](#project-files)
- [Configuration](#configuration)
- [Common changes](#common-changes)
- [How the code works](#how-the-code-works)
- [Function reference](#function-reference)
- [Troubleshooting](#troubleshooting)
- [OpenAlex usage limits](#openalex-usage-limits)
- [Notes on the data](#notes-on-the-data)

## Features

- **Overview:** total works, open access (OA) count and share, retractions, publication trends, breakdowns by domain, OA status and type, a research-fields treemap, top and trending topics, and the most recent works. Citation and estimated article processing charge (APC) totals are calculated on demand.
- **Benchmarking:** compare the selected institution with a peer under the same filters.
- **Collaborations:** a heatmap of co-authored works between group members, maps of the top partners worldwide and outside the US, a partner table, and an opportunity finder that suggests researchers at other member institutions who work on your growing topics.
- **Authors:** the top 20 authors, the domain and OA mix of their work, author detail pop-ups, and an interactive co-author network.
- **Publishers:** top publishers and journals with OA share, a publisher trend chart, and publisher detail pop-ups with an APC estimate.
- **Funders:** top funders plus a trend line, OA breakdown and top topics for a selected funder.
- **UN SDGs:** works tagged with each UN Sustainable Development Goal.

Counts and tables link through to the matching works on OpenAlex.

## Radial setup: programs as work lists

### Why work lists

OpenAlex has no reliable way to ask for "everything Radial funded":

- Neither Astera nor Radial has an OpenAlex funder record, and funding acknowledgements are rarely captured.
- Radial's institution record (`I4405266033`) also contains papers from an unrelated psychiatry clinic with the same name.
- Most funded teams publish under their home institutions (UCSF, Cornell, OMSF, Octant and others), and those institutions publish far more than the funded work.
- OpenAlex often splits one person across several author records, or merges two people into one.

So each program is defined by an explicit list of OpenAlex work IDs. A script builds the lists from rules that anyone can read and correct, and the dashboard reads the lists.

### The files

| File | Role |
| --- | --- |
| `programs.json` | The definitions: one entry per program with its rules, team author IDs, logged DOIs and exclusions. Edit this file |
| `scripts/refresh_works.py` | Runs the rules against OpenAlex and writes the two files below. Python 3, no packages to install |
| `works.js` | Generated. The work IDs per program, loaded by `index.html` before `config.js` |
| `works.csv` | Generated. One row per work with the rule that matched it, plus excluded, duplicate and unassigned works. Use it to review the lists |

### How a program is defined

Each program in `programs.json` has:

| Key | Meaning |
| --- | --- |
| `key`, `name`, `color` | Identifier, display name and badge color. The key must not look like an OpenAlex ID |
| `since` | Earliest publication date counted, normally the start of Radial funding |
| `notes` | One or two sentences shown under the dropdown when the program is selected |
| `rules` | OpenAlex filters. A work that matches any rule is included. `{authors}` expands to the program's author IDs |
| `authors` | Team members and their OpenAlex author IDs. Several IDs per person are normal |
| `dois` | Outputs added by hand, for example from an internal output log |
| `exclude` | Work IDs to leave out, each with a reason |

Current definitions:

| Program | Included when |
| --- | --- |
| Prism | A Prism team member is an author **and** the work carries a Radial or Astera affiliation, or the DOI is logged in `dois` |
| OpenADMET | An author affiliation names OpenADMET, or the title or abstract names OpenADMET and the work comes from OMSF, Octant or a listed team member |
| The Deliverome Project | An affiliation, title or abstract names Deliverome |
| Residency (Polytope Bio) | An affiliation names Polytope Bio, or a resident is an author with a Radial or Astera affiliation |

Preprint servers and Zenodo register each version as a separate work. The script keeps the newest record per title and type and lists the others in `works.csv` as `duplicate version`.

### Refreshing the lists

```bash
python3 scripts/refresh_works.py
```

The script prints what was added or removed per program and rewrites `works.js` and `works.csv`. Use `--check` to see the changes without writing. Commit both generated files. A run uses about a dozen OpenAlex requests. Set `OPENALEX_MAILTO` or `OPENALEX_API_KEY` in the environment if you want them sent.

### Weekly refresh on GitHub

`.github/workflows/refresh-works.yml` runs the script every Monday and commits `works.js` and `works.csv` when they change. The run's summary on the Actions tab shows what was added or removed and lists any unassigned works. You can also start it by hand with **Run workflow**.

- GitHub only runs scheduled workflows from the default branch, and in a fork they stay off until you enable them on the Actions tab.
- Point GitHub Pages at the same branch, so the commits reach the site.
- GitHub pauses scheduled workflows in a public repository after 60 days without activity. The Actions tab shows a notice with a button to turn them back on.
- If a program would lose more than half of its works, the script stops without writing, because that usually means OpenAlex returned a faulty answer. Run it by hand with `--allow-shrink` if the drop is intended.
- Optional: set the repository variable `OPENALEX_MAILTO` or the secret `OPENALEX_API_KEY` under Settings → Secrets and variables → Actions.

### Work that matches no program

The `watchlist` block in `programs.json` catches outputs the program rules miss, such as the first paper from a new resident or lab. It looks for works that OpenAlex links to Radial's institution record, and Astera works whose affiliation text mentions Radial. What happens to a match depends on the evidence:

| The work | Result |
| --- | --- |
| Carries a Radial affiliation, and an affiliation on the work mentions Astera or Emeryville, an author is linked to Astera, or the work is published on The Stacks | Added to the dashboard automatically as its own entry, named after the author on the most works, for example "Jane Doe (auto-detected)". Works that share a Radial-affiliated author go into the same entry |
| Carries a bare "Radial" affiliation with none of that evidence | Listed as `unassigned` in `works.csv` and in the weekly run summary. Not shown on the dashboard |

The evidence check exists because OpenAlex files an unrelated psychiatry clinic and other organizations named Radial under the same record. In December 2026 those accounted for 18 of the 24 works linked to it, and their affiliation text is often the single word "Radial", the same as on Radial's own Stacks reports.

Automatic entries are rebuilt on every run and are not written to `programs.json`. To give one a proper name or fold it into a program, add its authors (and a rule, if the program has none that uses `{authors}`) to that program. The automatic entry disappears on the next run because its works now belong to the program. To drop an unrelated work, add its author to `ignore_authors` or the work to `ignore_works`. Set `auto_add.enabled` to `false` to turn automatic entries off.

Two limits remain. A paper that lists only Astera, with no mention of Radial, matches nothing. A paper with a bare "Radial" affiliation outside The Stacks waits in `unassigned` until someone adds it.

### Common edits

- **Add a missing output:** add its DOI to the program's `dois` and run the script. If the script reports the DOI as missing, OpenAlex has not indexed it yet.
- **Remove a wrong match:** add the work ID to `exclude` with a reason.
- **Add a team member:** find their author records at [openalex.org](https://openalex.org) (check for more than one) and add the IDs under `authors`.
- **Add a program:** copy an existing entry, give it a new `key`, and write at least one rule or DOI. It appears in the dashboard after the next refresh.

### What the lists do not capture

- Work that never names the program or Radial in its metadata and is absent from `dois`. The internal output logs are the remedy.
- Third-party papers that reuse a program's data or tools. Those are uses of the output, and the rules leave them out on purpose.
- Citation counts and funder data for datasets, software and very recent preprints are sparse in OpenAlex.

### How the dashboard uses the lists

The dashboard still writes `authorships.institutions.lineage:<key>` into its filters, as it does for institutions. Before a request is sent, `fetchJson()` replaces any such clause whose values are all program keys with `openalex:<work IDs>`. OpenAlex accepts at most 100 values in one filter, so a longer list is split into several requests and the answers are merged (`fetchWorksetParts()`). Real institution IDs pass through unchanged, so a group can mix both kinds of member.

`selfInstitutions` lists the group's own OpenAlex institutions (Radial and Astera). The partner table and maps leave them out, so the collaborations view shows outside partners.

## Quick start

1. Download or clone this repository.
2. Optional: open `config.js` and set `contactEmail` to an address you are happy to share with OpenAlex. It is empty in this copy.
3. Serve the folder with any static web server. For example, with Python installed:

   ```bash
   python3 -m http.server 8000
   ```

4. Open <http://localhost:8000>.

The dashboard is plain HTML and JavaScript, so it also works on static hosting such as GitHub Pages: publish the repository root and keep `config.js`, `works.js` and `works.csv` next to `index.html`.

## Project files

| File | What it contains |
| --- | --- |
| `index.html` | The whole dashboard: page styles, the HTML for every tab and pop-up, and all of the JavaScript |
| `config.js` | Display settings (titles, email, work types, optional API key and analytics). The member list is read from `works.js` |
| `programs.json` | Program definitions used to build the work lists |
| `scripts/refresh_works.py` | Rebuilds `works.js` and `works.csv` from `programs.json` |
| `works.js`, `works.csv` | Generated work lists: one for the dashboard, one for review |
| `.github/workflows/refresh-works.yml` | Weekly GitHub Action that runs the refresh script and commits the result |
| `README.md` | This guide |
| `LICENSE` | MIT license |
| `.gitignore` | Keeps backups, editor files and a local config copy out of the repository |

`index.html` is organized top to bottom as follows. Search for the headings in quotes to jump to each part.

| Part | What it is |
| --- | --- |
| `<style>` block in `<head>` | Page styles: KPI cards, OA status chips (`.gold`, `.green`, …), treemap, maps, colors |
| `<script src="config.js">` and the analytics loader | Loads settings; adds Google Analytics only if `googleAnalyticsId` is set |
| Header card | Logo placeholder, title, institution and benchmark dropdowns, year range |
| `id="apiErrorBanner"` | Yellow "couldn't load" banner with the Retry button |
| `id="pills-tab"` | The row of tab buttons |
| `id="pills-home"` | Overview tab: filters, KPI cards, benchmark card, charts, treemap, topic tables, works list |
| `id="pills-collab"` | Collaborations tab: heatmap, opportunity finder, two maps, partner table |
| `id="pills-authors"` | Authors tab: top authors table, two pie charts, co-author network |
| `id="pills-publishers"` | Publishers tab: trend chart, publishers table, journals table |
| `id="pills-funders"` | Funders tab |
| `id="pills-sdgs"` | UN SDGs tab |
| Main `<script>` | All dashboard logic (see [Function reference](#function-reference)) |
| `id="authorModal"`, `id="publisherModal"` | Author and publisher detail pop-ups |
| `id="map-tooltip"` | Shared tooltip used by the maps, heatmap and network |

## Configuration

All settings live in [`config.js`](config.js). Everything in that file is sent to the browser, so anyone visiting the page can read it.

| Setting | Default | What it does |
| --- | --- | --- |
| `title` | `"Radial Research Outputs"` | Page heading and browser-tab title |
| `groupName` | `"Radial"` | Short name used in headings, e.g. "Radial Collaboration Heatmap" |
| `allInstitutionsLabel` | `"All Radial programs"` | Label for the first dropdown option, which combines every member |
| `memberNoun` | `"program"` | What a member is called in prompts ("Select a program"). Defaults to "institution" |
| `contactEmail` | `""` | Sent to OpenAlex as `mailto=` with each request. Leave empty to send none |
| `openAlexApiKey` | `""` | Optional OpenAlex API key (see [usage limits](#openalex-usage-limits)) |
| `googleAnalyticsId` | `""` | Optional Google Analytics 4 ID such as `"G-XXXXXXXXXX"`. Empty means no analytics |
| `minYear` | `2025` | Earliest year in the year dropdowns. The latest year is always the current year |
| `sdgImage` | `""` | Optional image path for the top of the UN SDGs tab. Empty hides the image |
| `workTypes` | articles, preprints, datasets, software and more | OpenAlex work types counted everywhere. Also fills the type dropdown |
| `selfInstitutions` | Radial and Astera, from `works.js` | The group's own OpenAlex institution IDs, left out of partner tables and maps |
| `institutions` | the programs in `works.js` | The members, in dropdown order |

In this copy `institutions` is built from `works.js`, one entry per program. An entry can also be an ordinary OpenAlex institution, which looks like this:

```js
{ name: "University of Kentucky", id: "I143302722", color: "#0033a0" }
```

- `name` is what appears in the dropdowns, heatmap and benchmark chart.
- `id` is the OpenAlex institution ID. To find one, search for the institution at [openalex.org](https://openalex.org), open it, and copy the ID that starts with `I` from the address bar.
- `color` is used for the institution badge and benchmark bars. If you leave it out, blue is used.

Data for an institution includes its OpenAlex "lineage", so works credited to its units (for example a university hospital) are counted too.

## Common changes

### Use your own group of institutions

For a group defined by work lists, edit `programs.json` and run the refresh script (see [Radial setup](#radial-setup-programs-as-work-lists)). For a group of institutions, edit `config.js`: change `title`, `groupName` and `allInstitutionsLabel`, and replace the `institutions` list. Nothing in `index.html` needs to change. The dashboard works with any number of institutions, but very long lists make the heatmap and opportunity finder slower (they make one request per member).

### Add your logo

Near the top of `index.html`, find the comment `LOGO PLACEHOLDER` and replace the `<span class="logo logo-placeholder">` element with:

```html
<img class="logo" src="images/your-logo.png" alt="Your organization logo" />
```

The `.logo` style limits it to 50 px wide; change `.logo { max-width: 50px; }` in the `<style>` block to resize it.

### Change colors and styles

- Page styles are in the `<style>` block in `<head>`. For example, `.bc-1` to `.bc-8` set the colored left border of the KPI cards, and `.gold`, `.green`, `.hybrid`, `.bronze` and `.closed` set the OA status chip colors.
- Pie and doughnut chart colors come from the `PIE_COLORS` list in the main script.
- Line colors for the publication trends chart are set in `updateTimeline()`.
- Heatmap colors are the `range([...])` list in `renderHeatmap()`.

### Change which publication types are counted

`workTypes` in `config.js` lists the OpenAlex work types the dashboard includes, using OpenAlex type names such as `preprint`, `dataset` or `software`. The type dropdown on the Overview tab is filled from the same list. If `workTypes` is missing, the dashboard counts articles, book chapters, books, reviews, reports and editorials. Radial programs release much of their work as preprints, datasets and software, so this copy counts those too.

### Change the filter dropdowns

The OA status, type and domain dropdowns are plain HTML on the Overview tab (`id="oaFilter"`, `id="typeFilter"` and `id="domainFilter"`). Each option's `value` is used directly in the OpenAlex filter, so it must be a valid OpenAlex value (for example, OA statuses are `gold`, `green`, `hybrid`, `bronze`, `diamond` and `closed`; domains are `1` to `4`). The filters are combined into each query by `buildFilter()`.

### Change the default year range

The start year is `minYear` in `config.js`. The dropdowns default to `minYear` through the current year; to default to a shorter range, change `startSel.value = MIN_YEAR;` in `init()`.

### Change list sizes

| What | Where |
| --- | --- |
| Top authors (20) | `per-page=20` in `updateTopAuthorsTable()` |
| Top publishers and journals (15) | `per-page=15` in `updatePublishersTable()` and `updateJournalsTable()` |
| Topics shown (10) | `.slice(0, 10)` in `renderTopicTable()` |
| Partners in the table (15) | `.slice(0, 15)` in `updatePartnerList()` |
| Markers per map (20) | `.slice(0, 20)` in `renderCollabMap()` |
| Recent works per page (10) | `WORKS_PAGE_SIZE` |
| Co-author network size | `buildAuthorNetworkData({ topAuthors: 15, topCoauthors: 8 })` in `init()` |
| Opportunity finder thresholds | The numbers in `updateCollabOpportunities()` (for example, topics need at least 10 recent works, and partners at least 50 works on a topic) |

### Add a new chart or table to an existing tab

1. Add the HTML (for example a `<canvas id="myChart">` inside a card) to the tab's section of `index.html`. Give chart containers a fixed height, such as `style="height: 300px"`.
2. Write an `async function updateMyChart()` that follows the pattern used throughout the file:

   ```js
   async function updateMyChart() {
     const gen = refreshGen;                       // remember which refresh this belongs to
     const f = buildFilter(instId, { includeOAStatusFilter: true });
     const data = await fetchJson(`https://api.openalex.org/works?filter=${encodeURIComponent(f)}&group_by=language`);
     if (gen !== refreshGen) return;               // filters changed while waiting: drop this result
     if (!data) { /* show an error message, e.g. loadErrorRow(2) for a table */ return; }
     Chart.getChart("myChart")?.destroy();          // replace any existing chart on the canvas
     new Chart(document.getElementById("myChart"), { /* ... */ });
   }
   ```

3. Add `updateMyChart()` to the tab's entry in `TAB_LOADERS` so it runs when the tab is shown and whenever the filters change.

### Add a new tab

1. Add a button to the `id="pills-tab"` list, copying an existing one and changing `id`, `data-bs-target` and `aria-controls` (for example `data-bs-target="#pills-mytab"`).
2. Add a matching `<div class="tab-pane fade" id="pills-mytab" role="tabpanel">` inside `id="pills-tabContent"`.
3. Add an entry to `TAB_LOADERS`, for example `"pills-mytab": () => updateMyTab()`. `init()` automatically loads it the first time the tab is shown after a filter change.

### Use an OpenAlex API key

Set `openAlexApiKey` in `config.js`; `fetchJson()` adds it to every request. Because `config.js` is public, only do this for a private or internal deployment. For a public site, run a small server-side proxy that adds the key, and change the `https://api.openalex.org/` addresses in `index.html` to point to it.

### Tune request speed

At the start of the "OpenAlex request layer" section of the main script:

| Setting | Default | Effect |
| --- | --- | --- |
| `MAX_CONCURRENT_REQUESTS` | 4 | Requests in flight at once |
| `MIN_REQUEST_GAP_MS` | 120 | Minimum gap between request starts (about 8 per second) |
| `MAX_RETRIES` | 4 | Retries after rate limiting (HTTP 429), server errors, network errors or timeouts |
| `REQUEST_TIMEOUT_MS` | 45000 | A request still waiting after this long is cancelled and retried |

Raising the first two makes OpenAlex more likely to refuse requests unless you have an API key.

## How the code works

### Start-up and refreshes

1. `config.js` sets `window.DASHBOARD_CONFIG`. The main script turns it into `INST_MAP` (dropdown name → OpenAlex ID and color). The first entry combines every member, with IDs joined by `|` (OpenAlex's "or").
2. `init()` (called on the last line of the script) applies the titles, fills the dropdowns, attaches every button and dropdown handler, and selects the combined entry with `setInstitution()`.
3. Changing the institution, years or filters calls `refreshAll()`, which:
   - increases `refreshGen`, a counter that identifies the current set of filters;
   - resets the citation and APC cards and the co-author network;
   - loads the KPI cards with `loadDashboard()`;
   - loads only the visible tab with `loadTabIfStale()`.
4. Other tabs load when they are first shown after a change, because `init()` connects each tab's "shown" event to `loadTabIfStale()`. `TAB_LOADERS` lists what each tab loads.

### Building queries

`buildFilter(institutionIds, { includeOAStatusFilter })` turns the current filters (`active.yearStart`, `active.yearEnd`, `active.oa_status`, `active.type`, `active.domain`) plus `ALLOWED_TYPES` into an OpenAlex `filter=` string. Most functions call it and then add their own conditions, such as a publisher or funder ID.

Some views deliberately leave a filter out so the chart stays meaningful:

| View | Leaves out |
| --- | --- |
| Publication Trends chart | OA status (the chart is split by OA status) |
| Trending Research Topics | OA status and the year range (always the last three years) |
| "OA works" and "OA %" columns, OA breakdowns | OA status |
| Selected funder's top topics | OA status |
| Top authors' domain chart | Domain |
| Top authors' access-type chart | OA status |
| Author pop-up trend | Institution (shows the author's whole output in the year range) |
| Opportunity finder | The start year: it compares the three years ending in the selected end year with the three years before |

### Requests to OpenAlex

All requests go through `fetchJson(url)`, which:

- adds `mailto=` and, if set, `api_key=`;
- queues requests (`acquireSlot()` / `releaseSlot()`) and spaces them out;
- retries throttling, server errors and timeouts with increasing waits (`requestWithRetry()`);
- caches results, so repeated questions are answered without another request (the cache is cleared when the institution changes; pass `{ cache: false }` to skip it);
- skips queued requests that belong to an older `refreshGen`;
- returns the parsed JSON, or `null` if the request failed, and shows the error banner.

Every function that displays data checks `if (gen !== refreshGen) return;` after waiting for a response, so a slow answer to an old question never overwrites newer results.

### Totals without paging

OpenAlex only returns 200 groups per `group_by` request, and without an API key it will not page further. To add up citations or APCs exactly, `sumNumericField()` asks for the counts of each distinct value (for example "how many works have 5 citations") within a value range. If a range has 200 or more distinct values, it splits the range in two and asks again, then adds up value × count. `sumCitations()` and `sumAPC()` use this for the KPI cards, the APC chart and the publisher pop-up.

## Function reference

Functions are listed in the order they appear in the main script.

### Settings and helpers

| Name | What it does |
| --- | --- |
| `CONFIG`, `INST_MAP`, `ALL_LABEL`, `INSTITUTIONS` | Settings from `config.js`; `INST_MAP` maps dropdown names to `{ id, color }` |
| `MIN_YEAR`, `CURRENT_YEAR`, `MAILTO` | Year range limits and contact email |
| `WORKSETS`, `isWorksetKey()` | Work lists from `works.js`, keyed by program key |
| `SELF_INSTITUTIONS`, `NOUN`, `A_NOUN` | The group's own institution IDs and the member noun from `config.js` |
| `WORK_TYPES`, `ALLOWED_TYPES` | OpenAlex work types included in every query |
| `active` | The current filter values |
| `nfmt`, `fmtInt`, `moneyUSD` | Number and currency formatting |
| `esc` | Escapes text before it is inserted as HTML |
| `plainEsc` | Removes markup from API text (such as `<i>` in titles), then escapes it |
| `getYearRange()` | Returns the year range as `"2010-2026"` |
| `buildFilter()` | Builds the OpenAlex filter for an institution and the current filters |
| `PIE_COLORS` | Colors for pie and doughnut charts |

### Request layer

| Name | What it does |
| --- | --- |
| `fetchJson(url, { cache })` | The single entry point for OpenAlex requests (see above). Translates work-list members, then calls `fetchJsonRaw()` |
| `fetchJsonRaw()` | Queue, retry and cache for one request |
| `splitWorksetFilter()` | Splits a filter into its work IDs and the remaining conditions |
| `fetchWorksetParts()` | Sends a list of more than 100 works as several requests and merges counts, groups and sorted pages |
| `resolveOpenAlexLink()` | Rewrites links to openalex.org so they carry work IDs instead of program keys (first 100 works) |
| `requestWithRetry()` | One request with timeout and retries |
| `acquireSlot()`, `releaseSlot()` | Limit how many requests run at once and how quickly they start |
| `showApiErrorBanner()`, `hideApiErrorBanner()` | Show or hide the yellow error banner |
| `loadErrorRow(colspan)` | Table row saying data couldn't be loaded |
| `sumNumericField()` | Exact sum of a numeric field over all matching works, by splitting value ranges |
| `sumCitations()`, `sumAPC()` | Citation and APC totals using `sumNumericField()` |
| `maxCitedByCount()` | Highest citation count, used to bound the citation search |
| `getWorldAtlas()` | Downloads the world map outline once and reuses it |
| `tipShow()`, `tipHide()` | Show or hide the shared tooltip (hidden tooltips don't block clicks) |
| `refreshGen` | Counter that identifies the current filters; used to drop stale results |

### Loading and refreshing

| Name | What it does |
| --- | --- |
| `init()` | Starts the dashboard: titles, dropdowns, event handlers, first load |
| `applyConfigText()` | Applies `title`, `groupName` and `sdgImage`; warns if settings are missing |
| `setInstitution(name)` | Switches institution, clears the cache and refreshes |
| `refreshAll()`, `refreshAllDebounced()` | Refresh after any change (the debounced version waits 150 ms so quick changes run once) |
| `TAB_LOADERS` | What each tab loads |
| `loadTabIfStale(tabId)` | Loads a tab if it hasn't been loaded for the current filters |
| `activeTabId()` | The ID of the visible tab |
| `loadDashboard()` | Total works, OA works, OA % and retractions cards |
| `updateBoxLinks()` | Points the KPI cards at the matching works on OpenAlex |
| `resetStatsUI()` | Resets the citation and APC cards (yours and the peer's) |

### Overview tab

| Name | What it does |
| --- | --- |
| `runDeepCalculations(type)` | "Calculate APCs" / "Calculate Citations" for the selected institution |
| `runDeepCalculationsFor(id, type, ui)` | Shared calculation for the main and peer cards; `MAIN_DEEP_UI` and `PEER_DEEP_UI` name their elements |
| `resetDeepUI(ui)`, `resetPeerDeepUI()` | Reset a set of citation/APC cards |
| `updateTimeline()` | Publication Trends line chart (total, all OA, gold, hybrid) |
| `resetAPCTimeline()`, `updateAPCTimeline()` | APC-by-year chart; it loads only when the button is clicked because it needs several requests per year |
| `updateGroupDoughnut()` | Shared doughnut chart builder |
| `updateDomainChart()`, `updateOAChart()`, `updateTypeChart()` | The three doughnut charts |
| `updateFunderChart()` | Top 10 funders bar chart |
| `updateTreemap()`, `renderTreemapLayer()`, `resetTreemap()` | Research Fields treemap, its drill-down, and the Back button |
| `renderTopicTable()` | Shared top-10 topics table |
| `updateTrendingTopics()`, `updateRecentTopics()` | Top Research Topics and Trending Research Topics tables |
| `loadWorks({ reset })` | Most Recent Works list and Load More (up to 10,000 works) |
| `updateBenchmark()` | Peer comparison cards and bar chart |
| `setPeerKpiDefaults()`, `runPeerDeep()`, `resetPeerDeepCalc()` | Peer card reset and peer citation/APC calculations |

### Collaborations tab

| Name | What it does |
| --- | --- |
| `loadPartnerGroups()` | Collaborating institutions, excluding the selected institution(s), their parent systems and their own units |
| `updatePartnerList()` | Top Collaborating Partners table |
| `renderCollabMap(selector, { nonUS })` | Partner map; `updateCollaborationMap()` and `updateCollaborationMapNonUS()` call it for the two maps |
| `renderHeatmap()` | Shared-works heatmap between the selected institution and each other member |
| `updateCollabOpportunities()` | Opportunity finder: finds the institution's fast-growing and emerging topics, then members with no shared work on them, then their leading researchers |
| `resetCollabOpportunitiesUI()` | Clears the opportunity finder |

### Authors tab

| Name | What it does |
| --- | --- |
| `updateTopAuthorsTable()` | Top 20 authors table; also starts the two pie charts |
| `renderTopAuthorsPie()` | Shared pie builder; one query covers all top authors so shared papers count once |
| `updateTopAuthorsDomainPie()`, `updateTopAuthorsOAPie()` | Domain and access-type pies |
| `openAuthorModal()` | Author pop-up: recent works, top journals, top co-authors |
| `loadAuthorTrend()` | Publication trend chart in the author pop-up |
| `buildAuthorNetworkData()` | Fetches top authors and their main co-authors for the network |
| `renderAuthorNetwork()` | Draws the network; click a top author to expand or collapse, double-click any author for details |
| `resetAuthorNetworkUI()` | Clears the network |

### Publishers tab

| Name | What it does |
| --- | --- |
| `updatePublisherTrendChart()` | Works per year for the top publishers (Top 3/5/8 dropdown) |
| `updatePublishersTable()` | Top publishers with works, OA works and OA % |
| `updateJournalsTable()` | Top journals with their publisher, works, OA works and OA % |
| `openPublisherModal()` | Publisher pop-up: totals, OA breakdown chart, top journals |
| `calcPublisherModalAPC()` | APC estimate for the publisher in the pop-up |

### Funders tab

| Name | What it does |
| --- | --- |
| `updateFunderInsights()` | Loads the tab and selects the top funder |
| `loadTopFunders()` | Top Funders table and the funder dropdown |
| `selectFunder()` | Loads the three detail views for a funder |
| `updateSelectedFunderTrend()`, `updateSelectedFunderOA()`, `updateSelectedFunderTopics()` | Trend chart, OA breakdown and top topics for the selected funder |
| `resetFunderInsightsUI()`, `showFunderLoading()`, `hideFunderLoading()` | Reset and loading indicator |
| `normalizeOAStatusLabel()` | Capitalizes OA status names |

### UN SDGs tab

| Name | What it does |
| --- | --- |
| `updateSDGs()` | Works per Sustainable Development Goal, linked to OpenAlex |
| `SDG_NAMES` | Goal numbers and names |
| `showSDGLoading()`, `hideSDGLoading()` | Loading indicator |
| `openAlexWorksUrl()` | Builds a link to matching works on openalex.org |

## Troubleshooting

| Problem | Likely cause and fix |
| --- | --- |
| The browser downloads the page instead of showing it | The file isn't named `index.html` or isn't being served as HTML. Keep the name `index.html` and use a web server |
| The page says "No programs configured" | `works.js` or `config.js` is missing or has a syntax error. Run the refresh script, then open the browser's developer console to see the error |
| A program shows zero works | Its rules matched nothing after `since`. Check `works.csv` and the script output, then add DOIs or author IDs |
| Yellow "Some data couldn't be loaded" banner | OpenAlex refused or timed out on some requests, often because of the daily limit. Click **Retry**, wait, or add an API key |
| Numbers look low for an institution | Check its OpenAlex ID, the year range and the filters. OpenAlex coverage also varies by field and year |
| A new chart is blank or tiny | Give its container a fixed height; charts are set to fill their container |
| A new chart shows old data after filters change | Add the `refreshGen` check shown in [Add a new chart](#add-a-new-chart-or-table-to-an-existing-tab) |

## OpenAlex usage limits

Without an API key, OpenAlex allows roughly **1,000 requests per day per IP address**, shared by everyone on that network, and it does not allow paging through long result lists. The dashboard is built around these limits:

- Each tab loads only when it is opened, so a typical page load uses about 15 requests.
- Requests are queued, spaced out, and retried automatically when OpenAlex is busy.
- Citation and APC totals are calculated without paging through every work, usually in a few dozen requests.
- If something can't be loaded, the page says so and offers a **Retry** button instead of showing empty results.

For heavier use, get a free API key at <https://openalex.org/settings/api> (see [Use an OpenAlex API key](#use-an-openalex-api-key)).

## Notes on the data

- All figures come from OpenAlex and inherit its coverage and metadata quality. Funder and APC data in particular are incomplete.
- APC figures are estimates based on OpenAlex's `apc_paid` field (from OpenAPC and publisher list prices) for gold and hybrid OA works. Actual costs can differ because of read-and-publish agreements, waivers and other factors.
- For institution members, counts use the institution's OpenAlex lineage, so works by affiliated units (for example, a university hospital) are included. For work-list members, counts cover the listed works only.
- A work can belong to two programs. "All Radial programs" counts it once.
- OpenAlex indexes new works with a delay of days to weeks, and classifies some preprints and Zenodo records as `article` or `other`.
- With lists this small, the opportunity finder and APC estimates usually have little to show.

## Built with

[Bootstrap](https://getbootstrap.com), [Chart.js](https://www.chartjs.org), [D3](https://d3js.org), [TopoJSON](https://github.com/topojson/topojson) and [world-atlas](https://github.com/topojson/world-atlas), all loaded from public CDNs.

## License

[MIT](LICENSE)
