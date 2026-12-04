# OpenAlex Publication Dashboard

A single-page dashboard for exploring the research output of a group of institutions (a conference, consortium, or university system) using open data from [OpenAlex](https://openalex.org). It runs entirely in the browser and needs no database, server-side code or build step.

It comes configured for the 16 Southeastern Conference (SEC) universities. Point it at your own institutions by editing `config.js`.

**Contents**

- [Features](#features)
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

## Quick start

1. Download or clone this repository.
2. Open `config.js` and set `contactEmail` to an address you are happy to share with OpenAlex.
3. Serve the folder with any static web server. For example, with Python installed:

   ```bash
   python3 -m http.server 8000
   ```

4. Open <http://localhost:8000>.

The dashboard is plain HTML and JavaScript, so it also works on static hosting such as GitHub Pages: publish the repository root and keep `config.js` next to `index.html`.

## Project files

| File | What it contains |
| --- | --- |
| `index.html` | The whole dashboard: page styles, the HTML for every tab and pop-up, and all of the JavaScript |
| `config.js` | Every setting you are expected to change (institutions, titles, email, optional API key and analytics) |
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
| `title` | `"SEC Publication Dashboard"` | Page heading and browser-tab title |
| `groupName` | `"SEC"` | Short name used in headings, e.g. "SEC Collaboration Heatmap" |
| `allInstitutionsLabel` | `"All SEC Institutions"` | Label for the first dropdown option, which combines every institution |
| `contactEmail` | `"you@example.org"` | Sent to OpenAlex as `mailto=` with each request. Leave empty to send none |
| `openAlexApiKey` | `""` | Optional OpenAlex API key (see [usage limits](#openalex-usage-limits)) |
| `googleAnalyticsId` | `""` | Optional Google Analytics 4 ID such as `"G-XXXXXXXXXX"`. Empty means no analytics |
| `minYear` | `2010` | Earliest year in the year dropdowns. The latest year is always the current year |
| `sdgImage` | `""` | Optional image path for the top of the UN SDGs tab. Empty hides the image |
| `institutions` | 16 SEC universities | The member institutions, in dropdown order |

Each entry in `institutions` looks like this:

```js
{ name: "University of Kentucky", id: "I143302722", color: "#0033a0" }
```

- `name` is what appears in the dropdowns, heatmap and benchmark chart.
- `id` is the OpenAlex institution ID. To find one, search for the institution at [openalex.org](https://openalex.org), open it, and copy the ID that starts with `I` from the address bar.
- `color` is used for the institution badge and benchmark bars. If you leave it out, blue is used.

Data for an institution includes its OpenAlex "lineage", so works credited to its units (for example a university hospital) are counted too.

## Common changes

### Use your own group of institutions

Edit `config.js`: change `title`, `groupName` and `allInstitutionsLabel`, and replace the `institutions` list. Nothing in `index.html` needs to change. The dashboard works with any number of institutions, but very long lists make the heatmap and opportunity finder slower (they make one request per member).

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

`ALLOWED_TYPES` near the top of the main script lists the OpenAlex work types the dashboard includes (articles, book chapters, books, reviews, reports and editorials). Add or remove types there, using OpenAlex type names such as `types/preprint` or `types/dissertation`. If you want users to be able to filter by a new type, also add an `<option>` to the `typeFilter` dropdown on the Overview tab.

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
| `ALLOWED_TYPES` | OpenAlex work types included in every query |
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
| `fetchJson(url, { cache })` | The single entry point for OpenAlex requests (see above) |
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
| The page says "No institutions configured" | `config.js` is missing, has a syntax error, or `institutions` is empty. Open the browser's developer console to see the error |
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
- Counts use each institution's OpenAlex lineage, so works by affiliated units (for example, a university hospital) are included.

## Built with

[Bootstrap](https://getbootstrap.com), [Chart.js](https://www.chartjs.org), [D3](https://d3js.org), [TopoJSON](https://github.com/topojson/topojson) and [world-atlas](https://github.com/topojson/world-atlas), all loaded from public CDNs.

## License

[MIT](LICENSE)
