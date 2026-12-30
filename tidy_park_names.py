"""
Give every listing at a park the same park name.

    python tidy_park_names.py data.json

Adverts spell one park in several ways ("Eryl Hall Holiday Park" on the
operator's site, "Lyons Eryl Hall Holiday Park, North Wales" on a listing
site). The park filter on caravans.html is built from "location", so each
spelling showed up as a separate park. This sets location, park and
canonical_park to the name in parks.json. Run it after the postcodes are in
data.json and before build_places.py and build_history.py.

A listing is only matched when it is safe to:
  1. same postcode as a park on the list, and the same name, or a name whose
     distinctive words agree with only one of the parks at that postcode;
  2. otherwise the exact name of a park, if only one park has that name and
     the listing's postcode is missing or in the same district;
  3. with no postcode, a name that fits only one park, when the advert also
     gives that park's county or town.
Listings at parks that aren't on the list are only made consistent with each
other (same postcode, same distinctive words). Anything else is left alone.
Parks that share a name keep the county after it ("Riverside Caravan Park,
Denbighshire") so they stay separate in the filter.
"""

import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# Words that don't tell one park from another.
GENERIC = set("""a and at of the in by ltd holiday holidays home homes caravan caravans park parks leisure
country lodge lodges village resort resorts centre center coastal retreat touring static camping campsite
site sites estate spa golf club luxury boutique hotel residential premier lyons""".split())

# Misspellings and old names, by postcode.
ALIASES = {
    ("EX6 6JL", "woodley caravan park"): "Woodleigh Caravan Park",
    ("HG4 3NS", "winskley bank"): "Winksley Banks",
    ("EX6 6EW", "springfield retreat"): "Springfield Retreat Lodge Park",
    ("TA8 2SF", "happy days caravan pak"): "Happy Days Caravan Park",
    (None, "kaims country park"): "The Kaims",
    ("TQ14 0BG", "coastview shaldon"): "Coast View Holiday Park",
}

# Parks that adverts give a neighbour's postcode: (postcode, name) -> the right one.
# Lossiemouth Holiday Park is not Silver Sands (IV31 6SP), seven minutes away.
WRONG_POSTCODES = {
    ("IV31 6SP", "lossiemouth"): "IV31 6NW",
    ("IV31 6SP", "lossiemouth holiday park"): "IV31 6NW",
}


def words(text):
    text = (text or "").lower().replace("’", "'").replace("'", "")
    return re.findall(r"[a-z0-9]+", text)


def norm(text):
    return " ".join(w for w in words(text) if w not in ("and", "the"))


def distinctive(text):
    """The words that name the park, ignoring a final s ("Nursery Gardens" = "Nursery Garden")."""
    return frozenset(w[:-1] if len(w) > 4 and w.endswith("s") else w for w in words(text) if w not in GENERIC)


def joined(text):
    """The same words run together, so "Shawhall" = "Shaw Hall Holiday Park"."""
    return "".join(w for w in words(text) if w not in GENERIC)


def tidy_postcode(value):
    """'NE662FR' and 'CH8  9RD' -> 'NE66 2FR', 'CH8 9RD'. Anything else is left as it is."""
    if not value:
        return value
    squashed = re.sub(r"\s+", "", str(value)).upper()
    if re.fullmatch(r"[A-Z]{1,2}\d[A-Z\d]?\d[A-Z]{2}", squashed):
        return squashed[:-3] + " " + squashed[-3:]
    return value


def without_plot(name):
    """'Gayton (Main Showground) (Plot 2)' -> 'Gayton (Main Showground)'."""
    name = re.sub(r"\s*\((?:plot|pitch)[^)]*\)", "", name, flags=re.I)
    return re.sub(r"\s+(?:plot|pitch)\s+\w+$", "", name, flags=re.I).strip()


def first_part(text):
    return (text or "").split(",")[0].strip()


def listing_names(row):
    """The names the advert goes by, most reliable first."""
    seen = []
    for value in (row.get("canonical_park"), row.get("park"), first_part(row.get("location"))):
        value = without_plot(re.sub(r"\s+", " ", value or "").strip())
        value = ALIASES.get((row.get("postcode"), norm(value)), value)
        if value and value not in seen:
            seen.append(value)
    return seen


class Parks:
    def __init__(self, parks):
        self.all = parks
        self.by_postcode = collections.defaultdict(list)
        self.by_name = collections.defaultdict(list)
        for p in parks:
            self.by_postcode[tidy_postcode(p.get("postcode"))].append(p)
            self.by_name[norm(p["park_name"])].append(p)

    def match(self, row):
        names = listing_names(row)
        postcode = row.get("postcode")
        here = self.by_postcode.get(postcode, []) if postcode else []
        for name in names:
            same = [p for p in here if norm(p["park_name"]) == norm(name)]
            if len(same) == 1:
                return same[0]
        for name in names:
            mine = distinctive(name)
            if not mine:
                continue
            close = [p for p in here if distinctive(p["park_name"])
                     and (mine <= distinctive(p["park_name"]) or distinctive(p["park_name"]) <= mine)]
            if len(close) == 1:
                return close[0]
        for name in names:
            together = [p for p in here if joined(name) and joined(p["park_name"]) == joined(name)]
            if len(together) == 1:
                return together[0]
        for name in names:
            same = self.by_name.get(norm(name), [])
            if len(same) == 1:
                theirs = tidy_postcode(same[0].get("postcode")) or ""
                if not postcode or theirs.split(" ")[0] == postcode.split(" ")[0]:
                    return same[0]
        if not postcode:
            # "Hoburne Cotswold Reach, Gloucestershire": the name fits one park only,
            # and the advert gives that park's county or town
            rest = " ".join(words((row.get("location") or "").partition(",")[2]))
            for name in names:
                same = [p for p in self.all if distinctive(name) and distinctive(p["park_name"]) == distinctive(name)]
                if len(same) == 1 and any(same[0].get(k) and " ".join(words(same[0][k])) in rest for k in ("county", "town")):
                    return same[0]
        return None


def best_spelling(names):
    """From several spellings of a park that isn't on the list, the fullest properly written one."""
    def score(item):
        name, count = item
        proper = name != name.upper() and name != name.lower()
        full = any(w in GENERIC for w in words(name))
        return (proper, full, count, len(name))
    return max(names.items(), key=score)[0]


def tidy(rows, parks):
    for r in rows:
        r["postcode"] = tidy_postcode(r.get("postcode"))
        r["postcode"] = WRONG_POSTCODES.get((r["postcode"], norm(r.get("canonical_park"))), r["postcode"])
    lookup = Parks(parks)
    chosen, loose = {}, collections.defaultdict(collections.Counter)
    for i, r in enumerate(rows):
        park = lookup.match(r)
        if park:
            chosen[i] = (park["park_name"], park.get("county"), tidy_postcode(park.get("postcode")))
        elif r.get("postcode") and listing_names(r):
            name = listing_names(r)[0]
            if distinctive(name):
                loose[(r["postcode"], joined(name))][name] += 1
    for i, r in enumerate(rows):
        if i in chosen or not listing_names(r):
            continue
        if not r.get("postcode"):
            # no postcode to go by: only drop a plot number ("Associated Parks (Plot 9)")
            if without_plot(r.get("location") or "") != (r.get("location") or ""):
                name = listing_names(r)[0]
                chosen[i] = (name, None, None)
            continue
        group = loose.get((r["postcode"], joined(listing_names(r)[0])))
        if group:
            chosen[i] = (best_spelling(group), r.get("county"), r["postcode"])

    places = collections.defaultdict(set)
    for name, county, postcode in chosen.values():
        places[norm(name)].add(postcode)
    changed = 0
    for i, (name, county, postcode) in chosen.items():
        shared = len(places[norm(name)]) > 1 or len(lookup.by_name.get(norm(name), [])) > 1
        location = f"{name}, {county}" if shared and county else name
        r = rows[i]
        if (r.get("location"), r.get("park"), r.get("canonical_park")) != (location, name, name):
            r["location"], r["park"], r["canonical_park"] = location, name, name
            changed += 1
    return changed


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python tidy_park_names.py <data.json>")
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        text = f.read()
    rows = json.loads(text)
    with open(os.path.join(HERE, "parks.json"), encoding="utf-8") as f:
        parks = json.load(f)
    before = len({r["location"] for r in rows if r.get("location")})
    changed = tidy(rows, parks)
    after = len({r["location"] for r in rows if r.get("location")})
    with open(path, "w", encoding="utf-8", newline="") as f:
        json.dump(rows, f, indent=2, ensure_ascii="\\u" in text)
        if text.endswith("\n"):
            f.write("\n")
    print(f"{changed} of {len(rows)} listings renamed; park filter entries {before} -> {after}.")


if __name__ == "__main__":
    main()
