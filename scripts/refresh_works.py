#!/usr/bin/env python3
"""
Rebuild the list of OpenAlex works for each program in programs.json.

    python3 scripts/refresh_works.py            # rewrite works.js and works.csv
    python3 scripts/refresh_works.py --check    # print what would change, write nothing

Outputs (next to index.html):
  works.js   read by the dashboard: the OpenAlex work IDs in each program
  works.csv  one row per work with the rule that matched it, plus works that were
             excluded, skipped as duplicate versions, or look Radial-affiliated but
             matched no program ("unassigned"). Open it in a spreadsheet to review.

Only the Python standard library is used. No API key is needed for a few hundred works.
Set "contact_email" in programs.json (or OPENALEX_MAILTO) to identify yourself to OpenAlex.
"""
import argparse
import csv
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.openalex.org/works"
SELECT = "id,doi,title,type,publication_date,primary_location"
MAX_OR_VALUES = 90   # OpenAlex allows at most 100 values joined with "|" in one filter
PER_PAGE = 100


def short_id(url_or_id):
    return str(url_or_id or "").rstrip("/").split("/")[-1]


class OpenAlex:
    def __init__(self, mailto="", api_key=""):
        self.mailto, self.api_key, self.requests = mailto, api_key, 0

    def get(self, params):
        params = dict(params)
        if self.mailto:
            params["mailto"] = self.mailto
        if self.api_key:
            params["api_key"] = self.api_key
        url = API + "?" + urllib.parse.urlencode(params, safe=":,|!")
        last = None
        for attempt in range(5):
            try:
                self.requests += 1
                with urllib.request.urlopen(url, timeout=60) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                last = e
                # 4xx other than throttling is a bad filter: report it instead of retrying
                if e.code != 429 and e.code < 500:
                    detail = e.read().decode("utf-8", "replace")[:300]
                    raise SystemExit(f"OpenAlex rejected the request ({e.code}): {detail}\n  filter: {params.get('filter')}")
            except Exception as e:  # network error or timeout
                last = e
            time.sleep(1.5 * 2 ** attempt)
        raise SystemExit(f"OpenAlex request failed after retries: {last}\n  filter: {params.get('filter')}")

    def works(self, flt, select=SELECT):
        """Every work matching a filter (page= paging; cursor paging needs an API key)."""
        out, page = [], 1
        while True:
            d = self.get({"filter": flt, "per-page": PER_PAGE, "page": page, "select": select})
            results = d.get("results") or []
            out.extend(results)
            total = (d.get("meta") or {}).get("count") or 0
            if not results or len(out) >= total or page * PER_PAGE >= 10000:
                return out
            page += 1


def chunks(seq, n):
    seq = list(seq)
    return [seq[i:i + n] for i in range(0, len(seq), n)] or [[]]


def author_ids(mapping):
    ids = []
    for v in (mapping or {}).values():
        ids.extend(v or [])
    return sorted(set(ids))


def expand_rule(rule_filter, authors):
    """A rule becomes one filter, or several if {authors} holds more than MAX_OR_VALUES IDs."""
    if "{authors}" not in rule_filter:
        return [rule_filter]
    if not authors:
        return []  # nobody to match yet
    return [rule_filter.replace("{authors}", "|".join(c)) for c in chunks(authors, MAX_OR_VALUES)]


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", str(t or "").lower()).strip()


def row_for(work, program, status, matched_by):
    src = ((work.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    return {
        "program": program,
        "status": status,
        "openalex_id": short_id(work.get("id")),
        "doi": work.get("doi") or "",
        "publication_date": work.get("publication_date") or "",
        "type": work.get("type") or "",
        "title": re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", work.get("title") or "")).strip(),
        "source": src,
        "matched_by": matched_by,
    }


def newest_versions(works):
    """Preprint servers register each revision as a separate work. Keep the newest record
    per (title, type) so one paper is not counted two or three times.
    works: {work id: work}. Returns (ids to keep, newest first; ids of older versions)."""
    groups = {}
    for wid, work in works.items():
        title = norm_title(work.get("title"))
        groups.setdefault((title, work.get("type")) if title else (wid, None), []).append(wid)
    date_of = lambda w: (works[w].get("publication_date") or "", w)
    keep, older = [], []
    for wids in groups.values():
        wids.sort(key=date_of, reverse=True)
        keep.append(wids[0])
        older.extend(wids[1:])
    keep.sort(key=date_of, reverse=True)
    return keep, older


AUTO_COLORS = ["#475569", "#9D174D", "#3F6212", "#7C2D12", "#155E75", "#5B21B6", "#854D0E", "#1E3A8A"]


def auto_detect(unassigned, watch, ignore_authors, taken_keys):
    """Turn unassigned watchlist works into automatic entries, one per group of co-publishing authors.

    A work qualifies only with evidence that the affiliation is this organization and not
    another one of the same name: evidence text in an affiliation, an evidence institution,
    or an evidence source. Works without evidence stay "unassigned" for a person to review.
    Returns (program entries, {work id: (key, evidence)}).
    """
    cfg = watch.get("auto_add") or {}
    if not cfg.get("enabled"):
        return [], {}
    aff_inst = set(cfg.get("affiliation_institutions") or [])
    aff_text = [t.lower() for t in cfg.get("affiliation_text") or []]
    ev_text = [t.lower() for t in cfg.get("evidence_text") or []]
    ev_inst = set(cfg.get("evidence_institutions") or [])
    ev_src = set(cfg.get("evidence_sources") or [])
    label = cfg.get("label") or "(auto-detected)"
    ignore_authors = set(ignore_authors)

    def evidence(work):
        src = short_id(((work.get("primary_location") or {}).get("source") or {}).get("id"))
        if src and src in ev_src:
            return "published on a listed source"
        for a in work.get("authorships") or []:
            if ev_inst & {short_id(i.get("id")) for i in a.get("institutions") or []}:
                return "an author is linked to a listed institution"
            for raw in a.get("raw_affiliation_strings") or []:
                hit = next((t for t in ev_text if t in raw.lower()), None)
                if hit:
                    return f'an affiliation mentions "{hit}"'
        return ""

    def members(work):
        """(author key, display name, position) for authors who carry the affiliation."""
        out = []
        for pos, a in enumerate(work.get("authorships") or []):
            insts = {short_id(i.get("id")) for i in a.get("institutions") or []}
            raws = " | ".join(a.get("raw_affiliation_strings") or []).lower()
            if not (aff_inst & insts or any(t in raws for t in aff_text)):
                continue
            author = a.get("author") or {}
            aid = short_id(author.get("id"))
            name = (author.get("display_name") or a.get("raw_author_name") or "").strip()
            if aid in ignore_authors or not (aid or name):
                continue
            out.append((aid or "name:" + norm_title(name), name, pos))
        return out

    qualified = {}   # work id -> (work, evidence, members)
    for wid, work in unassigned.items():
        ev, who = evidence(work), members(work)
        if ev and who:
            qualified[wid] = (work, ev, who)

    # Group works that share an author (union-find over author keys)
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for _, _, who in qualified.values():
        for k, _, _ in who[1:]:
            parent[find(k)] = find(who[0][0])
    groups = {}
    for wid, (_, _, who) in qualified.items():
        groups.setdefault(find(who[0][0]), []).append(wid)

    entries, assigned = [], {}
    ordered = sorted(groups.values(), key=lambda wids: min(qualified[w][0].get("publication_date") or "" for w in wids))
    for wids in ordered:
        names, counts = {}, {}
        for w in wids:
            for k, name, _ in qualified[w][2]:
                names[k] = name
                counts[k] = counts.get(k, 0) + 1
        # Name the entry after the author on the most works; ties go to the later position
        # on the newest work (the senior-author convention), then to the name.
        newest = max(wids, key=lambda w: (qualified[w][0].get("publication_date") or "", w))
        pos_newest = {k: pos for k, _, pos in qualified[newest][2]}
        lead = max(names, key=lambda k: (counts[k], pos_newest.get(k, -1), names[k]))
        key = "auto-" + (norm_title(names[lead]).replace(" ", "-") if lead.startswith("name:") else lead.lower())
        while key in taken_keys:
            key += "-x"
        taken_keys.add(key)
        keep, _older = newest_versions({w: qualified[w][0] for w in wids})
        people = sorted(names.values(), key=lambda n: (-counts[next(k for k in names if names[k] == n)], n))
        entries.append({
            "key": key,
            "name": f"{names[lead]}{' et al.' if len(names) > 1 else ''} {label}",
            "color": AUTO_COLORS[len(entries) % len(AUTO_COLORS)],
            "since": watch.get("since") or "",
            "notes": "Added automatically from the affiliation on these works, which match no named program. "
                     "Authors with the affiliation: " + ", ".join(people) + ".",
            "works": keep,
            "auto": True,
        })
        for w in wids:
            assigned[w] = (key, qualified[w][1], w in keep)
    return entries, assigned


def collect_program(api, prog):
    since = prog.get("since")
    authors = author_ids(prog.get("authors"))
    found = {}   # work id -> (work, [labels])

    def add(work, label):
        wid = short_id(work.get("id"))
        if since and (work.get("publication_date") or "9999") < since:
            return
        found.setdefault(wid, (work, []))[1].append(label)

    for rule in prog.get("rules") or []:
        for flt in expand_rule(rule["filter"], authors):
            if since:
                flt += f",from_publication_date:{since}"
            for w in api.works(flt):
                add(w, rule.get("label") or rule["filter"])

    dois = [d.lower().replace("https://doi.org/", "") for d in prog.get("dois") or []]
    missing = set(dois)
    for group in chunks(dois, 40):
        if not group:
            continue
        for w in api.works("doi:" + "|".join("https://doi.org/" + d for d in group)):
            missing.discard((w.get("doi") or "").lower().replace("https://doi.org/", ""))
            add(w, "listed DOI")
    return found, sorted(missing)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=os.path.join(ROOT, "programs.json"))
    ap.add_argument("--check", action="store_true", help="report changes without writing files")
    ap.add_argument("--allow-shrink", action="store_true",
                    help="write even if a program loses more than half of its works (normally treated as an OpenAlex fault)")
    args = ap.parse_args()

    with open(args.config, encoding="utf-8") as f:
        cfg = json.load(f)
    api = OpenAlex(
        mailto=os.environ.get("OPENALEX_MAILTO") or cfg.get("contact_email") or "",
        api_key=os.environ.get("OPENALEX_API_KEY") or "",
    )

    rows, programs_out, assigned = [], [], set()
    for prog in cfg["programs"]:
        key = prog["key"]
        found, missing_dois = collect_program(api, prog)
        exclude = {short_id(k): v for k, v in (prog.get("exclude") or {}).items()}

        kept = {}
        for wid, (work, labels) in found.items():
            if wid in exclude:
                rows.append(row_for(work, key, "excluded", exclude[wid] or "listed under exclude"))
            else:
                kept[wid] = (work, labels)

        final, older_versions = newest_versions({wid: work for wid, (work, labels) in kept.items()})
        for older in older_versions:
            rows.append(row_for(kept[older][0], key, "duplicate version", "older record with the same title and type"))

        for wid in final:
            work, labels = kept[wid]
            rows.append(row_for(work, key, "included", "; ".join(dict.fromkeys(labels))))
        assigned.update(found.keys())
        programs_out.append({
            "key": key,
            "name": prog["name"],
            "color": prog.get("color") or "",
            "since": prog.get("since") or "",
            "notes": prog.get("notes") or "",
            "works": final,
        })
        print(f"{prog['name']}: {len(final)} works" + (f"  (DOIs not in OpenAlex: {', '.join(missing_dois)})" if missing_dois else ""))

    # Works that look affiliated with the funder but matched no program
    watch = cfg.get("watchlist") or {}
    ignore = author_ids(watch.get("ignore_authors"))
    ignore_works = {short_id(k) for k in (watch.get("ignore_works") or {})}
    unassigned = {}
    for flt in watch.get("filters") or []:
        if watch.get("since"):
            flt += f",from_publication_date:{watch['since']}"
        for group in chunks(ignore, MAX_OR_VALUES):
            if group:
                flt += ",authorships.author.id:!" + "|".join(group)
        for w in api.works(flt, select=SELECT + ",authorships"):
            wid = short_id(w.get("id"))
            if wid not in assigned and wid not in ignore_works:
                unassigned[wid] = w

    # Unassigned works with evidence of the affiliation become automatic entries
    auto_entries, auto_assigned = auto_detect(unassigned, watch, ignore, {p["key"] for p in programs_out})
    for wid, (key, ev, kept_version) in auto_assigned.items():
        w = unassigned.pop(wid)
        if kept_version:
            rows.append(row_for(w, key, "included", "auto-detected: carries the affiliation and " + ev))
        else:
            rows.append(row_for(w, key, "duplicate version", "older record with the same title and type"))
    for entry in auto_entries:
        programs_out.append(entry)
        print(f"Auto-detected: {entry['name']}: {len(entry['works'])} works")

    for w in sorted(unassigned.values(), key=lambda w: w.get("publication_date") or "", reverse=True):
        rows.append(row_for(w, "", "unassigned", "matches the watchlist but no program rule, and lacks evidence for automatic addition"))
    if unassigned:
        print(f"Unassigned candidates to review in works.csv: {len(unassigned)}")
        for w in sorted(unassigned.values(), key=lambda w: w.get("publication_date") or "", reverse=True)[:25]:
            print(f"  ? {w.get('publication_date') or ''}  {(w.get('title') or '(no title)')[:110]}  {w.get('doi') or w.get('id')}")

    # Compare with the current works.js so a scheduled run can report what moved
    js_path, csv_path = os.path.join(ROOT, "works.js"), os.path.join(ROOT, "works.csv")
    old = {}
    if os.path.exists(js_path):
        m = re.search(r"window\.DASHBOARD_WORKSETS\s*=\s*(\{.*\})\s*;", open(js_path, encoding="utf-8").read(), re.S)
        if m:
            try:
                old = {p["key"]: set(p.get("works") or []) for p in json.loads(m.group(1)).get("programs", [])}
            except ValueError:
                old = {}
    changed, shrunk = False, []
    for p in programs_out:
        before, after = old.get(p["key"], set()), set(p["works"])
        if before != after:
            changed = True
            print(f"  {p['name']}: +{len(after - before)} / -{len(before - after)} since the last run")
        if len(before) >= 4 and len(after) < len(before) / 2:
            shrunk.append(p["name"])
    if not changed and old:
        print("No change in any program's work list.")

    print(f"({api.requests} OpenAlex requests)")
    if args.check:
        return
    if shrunk and not args.allow_shrink:
        # A scheduled run commits whatever is written, so refuse a result that looks like a fault.
        raise SystemExit(f"Not writing: {', '.join(shrunk)} lost more than half of its works. "
                         "If that is intended, run again with --allow-shrink.")

    payload = {
        "generated": datetime.date.today().isoformat(),
        "selfInstitutions": sorted(set((cfg.get("self_institutions") or {}).values())),
        "programs": programs_out,
    }
    with open(js_path, "w", encoding="utf-8") as f:
        f.write("// Generated by scripts/refresh_works.py from programs.json. Do not edit by hand.\n")
        f.write("window.DASHBOARD_WORKSETS = " + json.dumps(payload, indent=1, ensure_ascii=False) + ";\n")
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        cols = ["program", "status", "publication_date", "type", "title", "source", "doi", "openalex_id", "matched_by"]
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {os.path.relpath(js_path)} and {os.path.relpath(csv_path)}")


if __name__ == "__main__":
    sys.exit(main())
