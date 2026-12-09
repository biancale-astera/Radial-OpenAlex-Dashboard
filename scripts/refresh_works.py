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

    def works(self, flt):
        """Every work matching a filter (page= paging; cursor paging needs an API key)."""
        out, page = [], 1
        while True:
            d = self.get({"filter": flt, "per-page": PER_PAGE, "page": page, "select": SELECT})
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

        # Preprint servers register each revision as a separate work. Keep the newest
        # record per (title, type) so one paper is not counted two or three times.
        groups = {}
        for wid, (work, labels) in kept.items():
            title = norm_title(work.get("title"))
            groups.setdefault((title, work.get("type")) if title else (wid, None), []).append(wid)
        date_of = lambda w: (kept[w][0].get("publication_date") or "", w)
        final = []
        for wids in groups.values():
            wids.sort(key=date_of, reverse=True)
            final.append(wids[0])
            for older in wids[1:]:
                rows.append(row_for(kept[older][0], key, "duplicate version", "older record with the same title and type"))
        final.sort(key=date_of, reverse=True)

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
        for w in api.works(flt):
            wid = short_id(w.get("id"))
            if wid not in assigned and wid not in ignore_works:
                unassigned[wid] = w
    for w in sorted(unassigned.values(), key=lambda w: w.get("publication_date") or "", reverse=True):
        rows.append(row_for(w, "", "unassigned", "matches the watchlist but no program rule"))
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
