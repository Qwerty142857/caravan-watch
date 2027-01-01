# Static Caravan Watch – guide for Claude

A static website listing static caravans for sale across UK holiday parks, refreshed monthly.
Hosted on **GitHub Pages** from `main` of this repo (Qwerty142857/caravan-watch); publishing = merging a PR
into `main`, live within a few minutes (users may need Ctrl+F5).

## Working with the owner
- The owner is not a programmer. Explain in plain English; give Windows Command Prompt steps **one line
  at a time**, starting with `cd /d "D:\Caravan Scrapper for Drummond"`, using `py` (not `python`).
- **"Make it live"** means: open a PR and merge it. Otherwise push to the session branch and wait.
- Commit/PR messages explain *why*. Don't put model names in anything committed.

## What's in this repo (the website)
| File | Purpose |
|---|---|
| `index.html` | Home page |
| `caravans.html` | All listings (grid/table/map, filters, chain price comparison) – reads `data.json`, `parks.json`, `counties.json`, `regions.json` |
| `caravan.html` | One listing (`?id=…&i=<index>`) – reads `data.json`, `parks.json` |
| `compare.html` | Compare/search a caravan – reads `data.json`, `parks.json`, `counties.json`, `regions.json` |
| `map.html` | Park search by region/county/chain – reads `parks.json`, `counties.json`, `regions.json`, `towns.json`, `postcodes.json` |
| `park.html` | One park (`?park=<name>&pc=<postcode>`) – reads `parks.json`, `data.json` |
| `manufacturers.html` | "Manufacturers" – list of makers with this month's listing count, reads `manufacturers.json`, `data.json` |
| `manufacturer.html` | One maker (`?maker=<slug>`) – website, about, RRP lists by year; reads `manufacturers.json`, `data.json` (listing count) |
| `manufacturers.json` / `rrp/` | Maker details and links to each year's RRP lists / the PDFs we host (`*-compiled.pdf` = put together by us) |
| `history.html` | "Past months" – reads `history/months.json`, links `history/listings_YYYY-MM.csv` |
| `data.json` | This month's listings (~9.6k rows, list of objects) |
| `parks.json` / `parks_for_website.csv` | Master parks list (2,575 parks on 30 Dec 2026): name, postcode, website, telephone, county, town, region, status, chain, Latitude/Longitude (json only). Keep both in step. |
| `history/` | Condensed monthly archive (Aug to Dec 2026 so far) + `months.json` summary |
| `build_history.py` | `python build_history.py data.json YYYY-MM` – adds/replaces a month in `history/` |
| `tidy_park_names.py` | `python tidy_park_names.py data.json` – gives every listing its park's name from `parks.json` (location, park, canonical_park), so each park is one entry in the park filter. Run after postcodes, before `build_places.py` and `build_history.py` |
| `build_places.py` | `python build_places.py data.json` – sets each listing's `county`/`region` (park → postcode district → town → county in advert; same outlines as the pages). Run by `website_update.py` |
| `build_postcodes.py`, `build_towns.py`, `build_county_map.py` | One-off builders for the map data files |

**File formats – preserve exactly** (or the diff balloons): `parks.json` is `indent=2` with **CRLF** line
endings; `parks_for_website.csv` uses **LF**; `data.json` is `indent=2` (as written by `csv_to_json.py`:
numbers become float/int, empty → null, `is_twin` stays the string "True"/"False").

`data.json` columns: name, make, model, dimensions ("35ft x 12ft", longer first), bedrooms, year,
year_assumed ("Y" or null), location, park, postcode, availability, property_type, price_display,
price_number, source_site, date_scraped, listing_url, is_twin, canonical_park (standard park name from
the parks list), county, region (from `build_places.py`; null if unknown – pages
use them when a listing can't be matched to a park by name).

## Where the data comes from (NOT in this repo)
The scraper lives on the owner's memory stick, `D:\Caravan Scrapper for Drummond` (a complete copy was
given to the owner as `Caravan_Watch_Complete_Nov2026.zip`, with a README). The owner runs it on Windows.
- `combined_full_scraper.py` – 45 sites built in, plus `extra_sites\` (29 site scripts run via
  `EXTRA_SITE_SCRIPTS`: Luke's 26 standalone scrapers incl. myholidayparks.com, and Thornley Leisure,
  Abbeyford Leisure, Lovat Parks via the shared `park_operator_scraper.py`). Total 74 websites.
  Harvey Longsons and Harrison use real Chrome via `nodriver`. Output:
  `combined_all_listings_<Mon>_<Year>.csv`, already cleaned by `post_process()`.
- `make_model_cleanup.py` (next to the scraper, called first in `post_process()`): makes → manufacturer
  only, models lose advert wording; applies the owner's `make_model_corrections.csv`
  (make,model,new_make,new_model) and saves `make_model_review.csv` (uncertain items for the owner).
- `website_update.py <that csv>` – postcodes → `combined_all_listings_with_postcodes_<Mon>_<Year>.csv`,
  adds county/region (`build_places.py`), writes `website\data.json`, runs `build_history.py`. Rebuilt Oct 2026 identically to what's live.
- Failing sites save page copies to a `diagnostics\` folder – ask the owner to zip and send it.
- **This cloud environment cannot reach the scraped websites** (network allowlist). Scraper fixes are
  written blind, tested offline against saved pages/stand-ins, then run by the owner. Ask for the
  diagnostics folder rather than guessing.

## Monthly update (when the owner sends a new scrape)
1. Check per-site counts against last month (`history/months.json`, previous `data.json`); look for sites
   at 0 or sharply down, junk rows, missing fields. Fix scraper code if needed and send the owner the
   updated file(s) plus a small re-run program for just those sites.
   From the Dec 2026 run also ask for `sources_check_<Mon>_<Year>\` (zipped) and `park_website_rows_<Mon>_<Year>.csv`
   (see "Listing websites as back-up" below): check `copies_removed.csv`, the homes read from newly tried park
   websites (junk? right park?), then add the good websites to the reader's SITES (hand-tuned) and any new groups
   to the parks list; tell the owner what was added.
2. Postcodes + `data.json` + archive: same steps as `website_update.py` (it can be copied in and run here
   against a checkout).
   Between the postcodes and `build_places.py`, run `tidy_park_names.py` (not in the owner's `website_update.py` yet).
3. Test (below), commit, and publish when the owner says "make it live".

## Rules agreed with the owner
- **Duplicates** (same make, model, year, size, bedrooms, price and park on two websites): keep one copy,
  preferring the park's own operator > chain operator site (Park Holidays, Away Resorts, Discover Parks,
  Morris Leisure) > broker (Harvey Longsons, Private Sale Caravans, Ideal, Lloyds, North Wales Caravans,
  I&S Davies) > listing site (My Holiday Caravan, Parklink, Caravan4you, Parkmove, myholidayparks.com).
  Identical caravans on the **same** site are separate units and are all kept.
  Since Nov 2026 a final pass (`drop_lookalike_copies` in the scraper) also matches on the standard park
  name (canonical_park) + make + model + price, with year (±1) and size (±1ft) agreeing or missing; the
  kept copy takes any year/size/bedrooms/postcode only the dropped copy had.
- **Lodges (from Nov 2026):** lodges by a main manufacturer (`MAIN_LODGE_MAKERS` in the scraper) are kept,
  `property_type = "Lodge"`; bespoke lodges (no recognised make, or a no-make home 20ft+ wide) are dropped.
  Never drop a caravan just for "Lodge" in its name. Park homes and tourers are removed; homes 16ft+ wide
  are flagged `is_twin`. Lodges show mixed in with caravans; owner said hold off on a lodge filter (Nov 2026).
- Sold / under offer listings are left out.
- **"New"/"brand new" with no year** → current year, `year_assumed = "Y"` (from Nov 2026); shown on the
  caravan page and explained on Past months.
- Postcodes: never guess between parks sharing a name ("Seaview", "Golden Sands", "Silver Sands") unless
  the listing's location says which; leave blank instead.
- **Glass's Guide data (holiday-home trade prices/depreciation) must never be put in this repo or on the
  site** – licence restriction. Keep any such work local.

## Testing changes
```
python3 -m http.server 8765      # from the repo root, in the background
```
Load the pages with Playwright (pre-installed: `require('playwright')`, `chromium.launch()`), check for
page errors and that counts look right, at desktop and phone width (390px, no sideways scrolling).
Stop the server with `kill $(pgrep -f "[h]ttp.server 8765")` (a bare `pkill -f` matches its own shell).

## Sources project (started 6 Nov 2026) – rely less on aggregators
Owner's aim: get listings from the operators' own websites (primary) and use aggregators only as back-up.
October 2026 analysis (`data.json`, parks matched by canonical_park / postcode / name):
- Aggregators gave ~6,700 of 10,161 listings: My Holiday Caravan 3,610, myholidayparks 1,009, Parklink 992,
  Harvey Longsons 653, Caravan4you 235, Private Sale 68 (+ brokers Ideal, Lloyds, NWC, I&S Davies, Parkmove).
- Operators NOT scraped directly, by aggregator listings: **Haven 1,734** (36 parks, almost all via MHC),
  **Parkdean 920** (55 parks, MHC), **Park Leisure 208**, Unity 58, Ladysmile 34, Leisure Resorts 24,
  Wyldecrest 22, Arden 20, Sandy Bay Preesall 19, Avon Estates 17, UK Leisure Parks 16, … ; independents
  with the most: Seal Bay Resort (cove.co.uk) 79, Whitehouse Leisure Park 63, Greenacres 37.
- **Park Holidays is scraped but incomplete**: aggregators show 1,233 more listings on its parks (Seawick
  196 vs 26 direct; 14 PH parks with no direct listings) – check `scrape_park_holidays` gets every park/page.
- ~340 cross-site double counts fixed by `drop_lookalike_copies` (Oct data now 9,852 listings).
- This cloud environment can't reach the sites; a personal environment **caravan_watch** was created
  (6 Nov 2026) allowing haven.com, parkdeanresorts.co.uk, parkholidays.com, parkleisure.co.uk, the other
  operators above and the 4 big aggregators – do the scraper building in a session on that environment.
- Plan: new operator scrapers (Haven, Parkdean, Park Leisure first) as priority 1 ("chain") sources; fix
  Park Holidays coverage; then re-measure what share still comes only from aggregators.
- **Progress 6 Nov 2026** – three standalone scrapers written and tested live (given to the owner as
  `new_operator_scrapers_Nov2026.zip`; not in this repo; each has `scrape()` returning rows in the scraper's
  column format + `run_new_operator_sites.py`). None needs a browser:
  - `haven_scraper.py`: haven.com/search-results/caravans?parkCode=XX&page=N (Next.js `self.__next_f`
    data, 15/page; park codes from the "choose a park" page). 39 parks, **1,739** listings. Pre-order models
    share one id across parks → dedupe on (park, id). MHC mirrors Haven exactly (same X… ids).
    468 of the 1,739 are such "Pre-order" catalogue models (49 models × 39 parks, ids `to-…`); MHC carried
    458 of them in Oct. **Owner decided (6 Nov): keep them all, one per park** – prices differ by park
    (e.g. Ashberry £39,995–£54,995), so they aren't treated as duplicates. No scraper change needed. Owner's own run (6 Nov) matched the test exactly.
  - `park_holidays_scraper.py`: JSON at parkholidays.com/getHolidayHomesForSale/from=N&size=100 (size 1000
    → HTTP 500). 972 homes, **882** for sale (90 Under Offer dropped) vs 746 in Oct. Includes the Park
    Leisure parks. Title "Make Model Year" (multi-word makes listed in the script; one title says "undefined").
  - `park_leisure_scraper.py`: parkleisure.co.uk persisted GraphQL (`Items`/`GetLocationData`, header
    `x-phuk-stack: parkleisure`); 10 parks, 140 for sale. Back-up only – same stock is on parkholidays.com.
  - **Park Holidays "gap" was mostly aggregator mis-assignment**, not missed listings: e.g. myholidayparks
    put 169 Clacton-area homes at Seawick (Seawick really has 28). Treat myholidayparks park names with care.
  - **Parkdean**: Cloudflare "Just a moment" challenge – not scraped; keep MHC for Parkdean (don't try to get
    round the challenge).
  - Environment now also allows the bare domains the smaller operators redirect to (unityholidays.co.uk,
    ladysmile.co.uk, leisureresorts.co.uk, wyldecrestholidayparks.co.uk, ardenparks.co.uk,
    sandybaypreesall.co.uk, avon-estates.co.uk, ukleisureparks.co.uk, cove.co.uk, sfparks.co.uk –
    Whitehouse Leisure Park is now under sfparks.co.uk).
  - **`small_operators_scraper.py`** (6 Nov, tested live, ~297 listings): Unity 73 (WP `/ownership/holiday-homes/
    all-stock/` cards carry `data-item-meta` JSON; homes with no park tag → park from the sales phone on the
    detail page), Ladysmile 16 (WP REST `holidayhomesforsale` acf; `which_park` lm/oak/sold; free-text sizes),
    Wyldecrest 58 (REST `holiday-homes` list + each detail page for price/size), Arden 15 (WooCommerce Store
    API; holiday-park categories only, residential/park homes skipped), Avon Estates 14 (`/holiday-home-search/`
    `property-card` classes; 3 lodges tagged "Firefly Fields" but under Dovecote's pages – postcode left
    blank), UK Leisure Parks 56 (REST `sale` acf: price, size, beds, sale_option; few years), Seal Bay 23
    (cove.co.uk list page), SF Parks 42 (park-specific only via `?site=sgg|whlp|sbcp|sunvalley&ppp=-1`;
    the other ~98 are North Wales Caravans stock "on a range of parks", left to the NWC scraper).
    Skipped: Leisure Resorts (only "from £X" ranges), Sandy Bay Preesall (no prices published).
  - Aggregator park assignment again looks loose: MHC put 63 at Whitehouse (SF Parks has 4 there), and
    Seal Bay 66 on aggregators vs 23 on its own site.
  - Owner's full run of all new scrapers (6 Nov): 2,917 rows, matches the tests (Haven 1,738 – one sold since).
  - **Wired in (6 Nov, `scraper_update_Nov2026.zip`)**: `combined_full_scraper.py` gets
    `OPERATOR_SITE_SCRIPTS` / `_run_operator_site()` (imports haven/park_holidays/small_operators scripts from
    `extra_sites\` and calls their functions – no CSV), run before Track 1; Track 1's "Park Holidays" entry now
    uses `park_holidays_scraper.py` (old `scrape_parkholidays` asked for "Static Caravan" type only – missed
    ~130 Villas + lodges – and kept Under Offer; left in the file unused); "Haven"/"Park Leisure" added to
    `CHAIN_OPERATOR_SOURCES`; new `drop_mhc_copies_of_haven()` (MHC link ends in Haven's stock number; `to-…`
    pre-order ids must also match park) runs before `drop_lookalike_copies`; post_process now drops rows whose
    `availability` says Sold/Reserved/Under offer (Oct live data had 130: Parklink 111). Only 3 original lines
    changed. Test: post_process on Oct data.json (minus PH) + owner's 6 Nov new-site CSV → 12,023 in, 9,519 out;
    every new-source row kept except bespoke lodges. (Test ran without `make_model_cleanup.py`, not available here.)
  - **Partial update (6 Nov, owner's request – no full re-run until end of Nov)**: live data.json (31 Oct) minus
    old Park Holidays rows + owner's 6 Nov operator-site run, through the new post_process (with the owner's
    make_model_cleanup.py, corrections, aliases, postcode lookup) and website_update.py steps 1–6. **History
    archive NOT changed** (Oct stays as published; Nov to be added from the end-of-month full run).
    Result 9,424 listings (was 9,852): operators' own sites 35% → 60%, listing sites 57% → 34%, brokers 6%;
    0 sold/reserved. Pages say "Last updated 6 November 2026". Fixes made along the way (also in the scrapers
    sent to the owner): Haven `tidy_model()` strips Haven's notes ("(Storage)", "H/F", "Deck"); SF Parks and
    Wyldecrest postcodes set in the scraper (Wyldecrest's Bradgate Park is Kent CT9 4LG, not LE6 0HE; Seaview
    Park Cornwall = Sennen TR19 7AD); `drop_lookalike_copies` treats a one-number size ("10ft", MHC Seal Bay)
    as unknown; alias row Kiln Park Holiday Centre→itself (Haven gives it SA70 7RB = Penally Court's postcode).
  - **park.html now matches listings by postcode too** (plus canonical_park), not only by the advert's park
    name: before, 2,074 live listings (21%) appeared on no park page; now 343 (Blue Anchor 96 the biggest).
    Shared postcodes need a shared distinctive word; a listing named exactly as another listed park stays
    with that park. ~850 listings show on 2+ park pages, almost all duplicate rows in the parks list (Amble
    Links ×3, St Osyth ×3, Brynteg ×3, Plas Coch ×2…) – worth tidying the parks list.
  - **Next:** owner installs `scraper_update_Nov2026.zip` (re-sent with the fixes above + updated
    park_name_aliases.csv) and runs the full month at the end of November.

## End-of-November run (29 Nov 2026)
- Owner's first Nov run crashed and saved nothing: `combined_full_scraper.py` on the stick (dated 21 Nov,
  653 KB, made in a separate chat) was an OLD base – Luke's scrapers pasted inline + Sunnyvale, but none of
  the Oct fixes (Parklink 0, Harrison, Coastfields, Long Ashes, Maguires, Hoburne retry) or the 6 Nov update
  (no `post_process`, operator sites, cleanup). Crash: Sunnyvale gives `price_number` "" for P.O.A.
- Sent `scraper_fix_29Nov2026.zip`: the 6 Nov update file + `extra_sites\sunnyvale_scraper.py` (as an
  OPERATOR_SITE_SCRIPTS entry) + `pd.to_numeric` on price_number in post_process + raw rows saved to
  `raw_listings_<Mon>_<Year>.csv` before clean-up (`py combined_full_scraper.py --finish` redoes clean-up only).
- Second run (29 Nov–2 Dec, files named **Dec_2026** but it is NOVEMBER's data → archive as 2026-11):
  16,552 raw → 10,214. All sites fine except Shorefield (timeout, 0). Found 28 sold caravans with SOLD in the
  title and 2 silly prices (Unity 999,999,999; Ladram 719,950). Sent `scraper_fix_2Dec2026.zip`
  (520,593 bytes): title-SOLD rule + prices >£650k blanked in post_process, Shorefield uses fetch_with_retry,
  new `rerun_sites.py "<site name>"` (re-scrapes named sites into the raw file, then `finish_from_raw`).
  Raw→finish here without make_model_cleanup gives 10,226 (cleanup lets cross-site dedup match ~150 more).
- Owner re-ran Shorefield (66 found) → final `combined_all_listings_Dec_2026.csv` 10,207. Owner's uploaded
  data.json was the OLD October one (website_update not run), so website_update.py (owner's copy) is now run
  HERE: scratchpad `build_nov.sh` used stand-ins for merge_postcodes.py/postcode_lookup.csv (not available) →
  94.6% postcodes (live had 95.4%). Asked owner for those two files to finish. Dropped Pure Leisure
  "2 Storey Lodge FE" (make "2", bespoke lodge) – json conversion made make the number 2 and crashed
  caravans/compare pages; website_update.py now keeps TEXT_COLUMNS as strings (copy sent to owner).
  pandas 3 here: run website_update with `pd.set_option('future.infer_string', False)`.
- Owner then sent merge_postcodes.py + postcode_lookup.csv → final 10,205 listings, 95.1% postcodes. Fixed
  lookup "Bradgate Park" LE6 0HE → CT9 4LG (Wyldecrest's Kent park; corrected lookup sent to owner) and
  dropped the Harvey Longsons copy of Wyldecrest's Bradgate Victory Baywood (wrong postcode had hidden it;
  Wyldecrest copy took its year 2022). Parks list row "Bradgate Park, LE6 0HE, Leicestershire" is still a
  wrong duplicate of "Bradgate Caravan Park" (CT9 4LG) – part of the parks-list tidy-up.
- **Seal Bay price fix (4 Dec 2026):** the Seal Bay (cove.co.uk) scraper took the first £ on each card, which is
  the "Save £X!" banner (Oakley showed £6,000, real £37,995; 18 of 20 wrong). `small_operators_scraper.py` now uses
  `seal_bay_price()` (strips "Save £…", takes the last `| £… |` figure); fixed file sent to the owner for `extra_sites\`.
  Live data.json corrected by URL and `drop_lookalike_copies` re-run: 15 Harvey Longsons copies of Seal Bay stock
  now match and were dropped → **10,190** listings; Nov archive rebuilt (note kept). Owner confirmed the Oakley
  is 36ft (cove page says 32ft in text, 36ft in spec; scraper reads the text) – set by hand in data.json.
- Before trusting a run, check the scraper on the stick is the expected version (ask for the file, or
  `dir` sizes: 6 Nov update = 516,882 bytes; 29 Nov fix = 519,044; 2 Dec fix = 520,593;
  12 Dec new park websites = 520,971; 15 Dec listing sites as back-up = 526,088 + `sources_check.py` 47,684).
  `extra_sites\new_parks_scraper.py`: first version 42,814 bytes, 12 Dec fix = 77,265; 15 Dec (135 sites) = 89,915;
  15 Dec group websites (136 sites) = 93,403.

## Site Fees check and parks-list tidy (12 Dec 2026)
- Compared our parks list with sitefees.co.uk (973 park pages, 44 operators). Results in the owner's Sheet
  "Site Fees vs Static Caravan Watch – parks and operators check" (claude.ai/artifact/LB1VenrWRCgggF8yMGuBgt):
  tabs Changes to our parks list / Missing parks / Check before next run / Operators / All Site Fees parks.
- Fixed: Sandy Bay (NE63 9YD) is Parkdean's Ashington park (chain was "Sandy Bay Preesall"); the Kent row
  CT21 4NF was really Sandy Bay Preesall → FY6 0HG. CF64 5XS left only on Bay Caravan Park (Sully); Ryan Bay →
  DG9 8QP; Riverside Leisure Hexham → NE46 3RY. Removed 9 duplicate rows (Ryan Bay CP, CF64 5XS copies, Riverside
  Leisure Ltd, Parc Farm CP, Flask Inn, FfermHendre Wen, Beachbank). Renamed 7 old names (Newhouse→Kingdom Park,
  Glentrool→Galloway Forest, Floods Ferry→Knightsbridge, Threapland→Forest Views, Cable Gap→Sandy Beach, Beach
  Road→Castle View, Rhynys→Woodland Falls). Holgates Ribble Valley chain → Holgates. Lakeview Manor was BS23 4TE,
  really Dunkeswell EX14 4SH (row and its 5 listings fixed).
- Added 94 parks (data_source "sitefees.co.uk check (Dec 2026)", lat/long from postcodes.io, county/region from
  build_places outlines; Coldstream region set to Scotland by hand). 33 existing listings linked to them.
- New scraper `extra_sites\new_parks_scraper.py` (general reader for 89 park websites: finds "for sale" pages,
  reads price blocks / one-home pages / WordPress & WooCommerce data, keeps only park-specific rows on group
  sites via must_mention, saves pages to diagnostics\new_parks + site_report.csv). Entry "New park websites
  (Dec 2026)" added to OPERATOR_SITE_SCRIPTS. `run_new_park_sites.py` runs it alone (+ post_process). Sent as
  `new_park_websites_12Dec2026.zip`; written blind (tested on stand-in pages) – waiting for the owner's first run
  (CSV + new_parks_diagnostics.zip) to check results and overlap with other sources.
- 27 Site Fees parks with no website (+ Sunnydene, added with none) to check by hand before the December run –
  tab "Check before next run"; a reminder is scheduled in the chat for 27 Dec 2026.
- Published 12 Dec 2026 (branch `claude/parks-list-tidy-dec2026`, merged to main): parks list now 3,448 parks.

## New park websites – first results (12 Dec 2026)
- Owner ran `run_new_park_sites.py` (first version): 298 raw rows, 239 after clean-up, plus
  `new_parks_diagnostics.zip` (every page it read). Many junk/double rows, so the scraper was improved and
  re-run HERE against those saved pages (replay of the diagnostics: no web access needed). Fixes: card + own page
  of one home counted once (also when two pages show it as cards), price filters / "Key facts" / "Find out
  more" / category pages ("Caravans with Hot Tubs", "lodge prices run from") not read as homes, links to
  arrange-a-viewing / email-protection / images ignored, a "Find out more" link shared by different homes is
  nobody's own page (Maes Mynan: the bespoke YourRetreats "Solhare Lodge" had taken Omar from the next card),
  "All rights reserved" ≠ Reserved, acf "sold: none" ≠ sold, years > next year ignored, model tidying
  ("Henley 28′", "SAFFRON DELUXE", "Park Lane", "Hemsworth Lodge – 3 Bedroom"), maker guessed from the model.
  Site list: The Cove dropped (Holgates already scraped), Coppice Gate covered by Holidays and Horses, Cot
  House / Newbridge / Seacote / Robin Hood / Stewart's / Bank Farm get the group's other parks.
- Result: **198 listings on 38 of the new parks** (163 caravans, 35 lodges), 87 sites tried, 35 with listings.
  Overlap with other sources was small: 7 aggregator copies dropped in favour of the parks' own sites (Hoddom
  Castle 2 Parklink; Lakeview Manor 1 Parkmove + 4 myholidayparks, same homes at older prices – within 20%;
  the kept copy took their year/size). Coldstream (9 myholidayparks), Newbridge (4), Riverside TD9 (6) and
  Allerthorpe (1 Parkmove) aggregator listings are different homes and stay. Live data.json: **10,381**.
  History archive NOT changed (Dec gets added from the full end-of-month run).
- Sites that refused or were down on the owner's run (no listings possible): connection errors – Oban, Great
  Birchwood, Pendle View, Hoey Parks (Hesket), Glan Ceirw, Fairview, Oak View Lodges; 503 – Carnmoggas, Oak
  Tree, Grouse Hill, Manorbier Bay, Park Avenue; 403 – Milton of Fonab, Seaview Leysdown; 404 home page –
  Station Lodge, Coachman; 500 – Troutbeck. A Chrome (nodriver) retry for these was offered, not built
  (must not try to get round challenge pages). Most other empty sites publish no prices.
- Also fixed: McCarthy's "Castle View Holiday Park" listings (Carnforth LA6 1FE) were linked by name to the
  Gwynedd park renamed Castle View on 12 Dec → canonical_park "Castle View Caravan Park"; park.html now keeps a
  listing off a same-named park's page when its canonical_park names a different listed park (140 listings
  affected, e.g. Bradgate, Seaview Sennen, Oaklands). 2 Sunnyvale (SA69 9BP) rows had park "Sunnyvale" (matched
  the Conwy park) → "Sunnyvale Holiday Park". build_places.py: when a border park's point falls in a Scottish
  county but an English region (Coldstream), the county decides the country – so Coldstream stays Scotland.
  Ryan Bay's 5 listings now Dumfries and Galloway (was Vale of Glamorgan from the old postcode).
- Next month the scraper's own post_process will name McCarthy's park "Castle View Holiday Park" again and
  match the Gwynedd park – add an alias (park_name_aliases.csv) or check after the run. Sunnyvale Holiday Park
  (Saundersfoot SA69 9BP) is not on the parks list.
- Published 15 Dec 2026 (branch `claude/new-park-listings-dec2026`, merged to main): 10,381 listings live.

## Listing-site parks: own websites checked (15 Dec 2026)
- Grouped the four big listing sites' listings (MHC 1,689, myholidayparks 884, Parklink 875, Harvey Longsons 499 =
  3,947 on 412 parks) by park in the owner's Sheet "Listing-site homes by park – what we could read directly"
  (claude.ai/artifact/6XQwFKxRfjdGVHZsrtjUDA): ~1,050 on 53 Parkdean parks (blocked); ~2,230 on parks whose own or
  operator's site we already read (listing-site extras/copies/misplaced); 436 on 93 parks whose own/group website we
  didn't read -> `check_aggregator_parks.py` (79 websites, uses new_parks_scraper.py; sent as
  `park_website_check_15Dec2026.zip`). Owner ran it on his LAPTOP (no Python before: installed Python 3.15 + `py -m pip
  install requests beautifulsoup4`): 578 rows, 56 parks; saved pages replayed here after fixes.
- Group websites found: Inspire Leisure (inspireleisure.com, WooCommerce categories = park) sells Spring Willows,
  Heathergate (so not "agents only"), Springhouse, Nostell Priory, Holderness; Hill Brothers (hill-brothers.com) is
  Coquet View's site but lists ~10 parks' stock, none priced at Coquet View (`strict_park` setting); Hagans Leisure =
  Ryan Bay; Landscove Coastal Retreats = Landscove + Riviera Bay; Plough Leisure = Golden Leas + Plough. Church Farm
  (Aldeburgh) left out: one flat page whose prices don't line up.
- Reader fixes (also re-checked on the 12 Dec pages): badge words as models ("Full", "Private", "Just Added", "See"),
  advert words cut ("Manor blends traditional"), "-Price reduced!", plot codes, park name as model -> page address,
  maker from the address ("swift-ardennes"; "love-hazelwood" read as Atlas), "St David" from addresses, finance
  deposits / "site fees at just £X" / "for sale online for £X" not prices, a home's own page sets the price when the
  card's price isn't on it ("Was" prices, Watermill's misaligned list) but not from its "Also view" part, WooCommerce
  categories = park and "Sold" (Northwood: 8 of its 12 live listings were in its shop's Sold section), "listing-
  locations-*" classes, banner cards with no make/model, residential/park-home addresses, one page showing the same
  cards twice (Leonards Cove), category titles judged by their own title. 48 of the 79 sites added to SITES (135 now).
- Result: 585 listings from parks' own websites after clean-up (the 12 Dec set re-read too); 72 listing-site copies of
  the same homes dropped (Parklink 31, MHC 20, myholidayparks 13, Harvey Longsons 8; same park/make/model, price within
  20%, year ±1). data.json 10,381 -> **10,696**. Published 15 Dec 2026 (PR #27, merged to main).
- No listings from: Seaview Gorran Haven/Juliots Well (SW Holiday Parks), Springfield/Woodleigh (site refused),
  Highfield, Premier Leisure Parks, Maesmawr, Clifftop/Glororum, Kingfisher Caravan Park, Cliffe Country, Cheverton
  Copse, Cenarth Falls, Fishguard Bay (lodges with no make), Riverview, Blackadder, Largo Leisure (refused), Coast View,
  Scarborough Lodge Retreat, James Park Estates, Golden Beach, Meadow Lakes (503), Freshwater Beach, Natland, Newport,
  Bodafon (refused), Whitehill, Oakwood Retreat, Hoey's, Amroth Castle.

## Operator groups added to the parks list (15 Dec 2026)
- Owner asked for Inspire Leisure and the other groups found by the park-website work to be chains. Set from the groups'
  own pages saved in the diagnostics (park menus, shop categories, postcodes on adverts) – 44 rows of `parks.json`/CSV
  (script `/home/claude/work/chains/apply_chains.py`, scratch only):
  - New chains: **Inspire Leisure** (Spring Willows, Heathergate, Springhouse, Nostell Priory, Holderness; Spring Willows
    and Heathergate each have two rows), **Hill Brothers** (hill-brothers.com, Morecambe: Beacon Fell View, Castledene,
    Coquet View, Forest of Pendle, Glasson Marina, Park Lane CH47 8XX, River Dane, Shaw Hall), Crow's Nest Holidays (Crows
    Nest, Jasmine Park, Robin Hood YO62), Culligan Parks (Cot House, Cullen Bay), Holidays and Horses (Bank Farm DY12,
    Coppice Gate, Lodge Coppice), Landscove Coastal Retreats (Landscove, Riviera Bay), Prestige Country Parks (Allerthorpe
    Golf, Moor Valley, Malton Grange), Berwyns Caravan Parks (Parc Farm, Minafon), Hagans Leisure (Ryan Bay, Causeway
    Coast NI), Somerset Leisure (Westbrook Farm, Happy Days TA8 2SF).
  - Added to existing chains: Acorn Leisure + Misty Waters, Ty Bont; Lusso Parks + Hoddom Castle, Riverview Holiday Park
    TD9 0TF (Newcastleton – was chain "Riverview" with Monifieth's website riverview.co.uk); Stewart's Resort Group +
    Glenesk; James Park Estates + Plough Leisure (its site's footer lists JPE's parks); South West Holiday Parks + Coast
    View, Juliots Well Lodge Retreat, Seaview International (duplicate rows); Pennant Park Wayfind Escapes → **Arden Parks**
    ("now part of the Arden Parks family"; Arden's own shop doesn't carry Pennant's homes, so no double count).
  - Empty or wrong websites on those rows set to the group's park page ("no website found" → "listings not scraped");
    Beacon Fell View pointed at hagansleisure.co.uk, Park Lane/Shaw Hall/Heathergate Boutique at parklink.uk.
  - map.html `CHAIN_HOME_OVERRIDES` gained 7 groups whose parks don't share one website.
- Left out (not confirmed): Golden Leas (same postcode/website as Plough in our list but 21 listing-site adverts of its own
  and not on Plough's site); Hill Brothers' Riverside, Hawthorne Sands, Fox Hunter, Lighthouse View, Links View (no clear
  row – "The Foxhunter Park" CT12 is Kent); Prestige's Brickyard Lakes (YO17 6UP, not our Lincolnshire "Brickyard Farm"),
  Wild Rose (Gilberdyke HU15 2SB, not Harrison's Cumbria park), Galtres/Manor Country Park/Vale of York (not in list);
  Culligan's Scalby Close, Crow's Nest's Lebberston (not in list); Seacote/Seven Acres and Hoey Parks/Hesket (no pages).
  Riverview Caravan Park (Monifieth) stays chain "Riverview" (its group's Woodlands/Calvine parks aren't in our list).

## Listing websites as back-up (15 Dec 2026) - from the end-of-December run
- Owner's plan: parks'/operators' own websites are the primary source; listing websites are a back-up and a check;
  homes only they have are fetched from the park's own website where possible (not Parkdean); only then are the
  listing websites' leftovers kept; tell the owner about new websites/groups to build in. Sent as
  `listing_sites_as_backup_15Dec2026.zip` (combined_full_scraper.py, new `sources_check.py`, parks_for_website.csv as
  live, extra_sites\new_parks_scraper.py, README). Code only on the owner's stick/zip (scratch copy
  `/home/claude/work/sources/`, offline test harness `sources/test/harness.py` + `replay_sites.py`).
- `combined_full_scraper.py`: `BACKUP_SOURCES` = My Holiday Caravan, Parklink, Myholidayparks, Harvey Longsons,
  Caravan4you, Parkmove, Private Sale Caravans (dealers Ideal/Lloyds/NWC/I&S Davies count as primary). main() runs
  stage 1 (everything else) then stage 2 (those), saves raw, then `_sources_stage3` -> post_process ->
  `_sources_stage4`; `--finish` does the same. `COPY_LOG` records every cross-site copy the clean-up drops (exact
  dedup, lookalike, MHC-of-Haven) for the report. `_operator_rows()` split out of `_run_operator_site`.
- `sources_check.py`: parks matched by name / alias / postcode (a postcode whose park shares a word wins over a
  same-name park elsewhere) / distinctive words, never guessing between same-named parks; rows with the same
  postcode and a shared distinctive word are one "place" (duplicate rows: Brynteg x3, Amble Links x3).
  A park counts as read if an operator (rank <= 1) had homes there, its own website was read (this or last month,
  or it's in the reader's SITES), or its group's main website (most of the chain's parks) was read.
  Stage 3: parks with listing-site homes, not read, not Parkdean (`CANT_READ_*`), with an own website (not a
  listing/directory host; `DONT_TRY_HOSTS` = Church Farm) -> general reader, grouped by shared website OR same chain
  (others + must_mention + strict_park; group starts at the chain's main website); up to 150 sites; rows saved
  to `park_website_rows_<tag>.csv` (reused by --finish). Stage 4 removes listing-site copies: same place, make,
  model first word, price within 20%, year +-1, size ok (one copy per park advert per listing site); same chain
  other park, whole model, price within 1%, same year (listing site gave the wrong park); same caravan on two
  listing sites (price within 2%, broker kept). `KEEP_BACKUP_EXTRAS_ON_READ_PARKS = True` (owner can choose).
  Report folder: summary.txt, copies_removed.csv, listing_site_homes.csv, parks_to_look_at.csv,
  new_websites_to_add.csv (with "possible group" where our parks share a website), park_websites_tried.csv.
- Reader changes in the same zip: Hill Brothers group entry (Coquet View + 7 parks, strict_park; each home's park
  from WordPress `listing-locations`, now also carried to the page copy of the home for strict sites, as are shop
  categories); Prestige + Moor Valley/Malton Grange, Somerset Leisure + Happy Days, Acorn + Misty Waters/Ty Bont,
  Lusso + Riverview, Berwyns + Minafon (the Malton is at Minafon, was put on Parc Farm), Hagans + Causeway Coast
  (NI), Crow's Nest + Jasmine (must_mention now keeps Lebberston out), Plough's site -> Plough Leisure (not Golden
  Leas); "Model"/"Bedroom(s)" cut from model ends. Replay of all 136 sites: +73 homes, nothing else changed.
- Tests (offline, saved pages): live data + today's 72 copies -> 9,850 (with or without postcodes on listing-site
  rows); with the 15 Dec websites taken out of SITES, stage 3 found 53 websites / 364 homes by itself (15 Dec by
  hand: 396). **The live data.json (10,696) holds ~850 double counts** - mostly listing-site copies of Park
  Holidays, Away Resorts, Lyons, Meadow Bay etc. that the scraper's clean-up missed because postcodes are only
  added later by website_update (e.g. Harvey Longsons "Chantry Country and Leisure Park" Delta Sienna 2022 =
  Park Holidays "Chantry"; myholidayparks' Clacton-area homes at Seawick).
- **Live clean-up (16 Dec 2026, owner's go-ahead):** stage 4 (`final_check`) run on the live data.json alone (no
  post_process re-run; scratch `/home/claude/work/live_dedup/run.py`): 846 listing-site copies removed (Harvey
  Longsons 241, Parklink 229, myholidayparks 197, MHC 109, Caravan4you 62, Private Sale 5, Parkmove 3; 676 same park,
  106 another park of the same group, 63 on two listing sites); 220 kept adverts took a year/size/bedrooms/postcode
  only the copy had; no park/operator advert removed. data.json 10,696 -> **9,850**; history archive not changed.
  Owner chose to KEEP the ~1,700 listing-site homes not shown on read parks' own websites
  (`KEEP_BACKUP_EXTRAS_ON_READ_PARKS = True` stays).

## Park coordinates filled in (16 Dec 2026)
- 207 GB parks (161 in Scotland) had no Latitude/Longitude, so map.html left them off the map and out of its total
  (3,161 shown of 3,448; the other 80 are NI/BT, left out on purpose). Coordinates added from postcodes.io (bulk
  lookup, unit postcode). LN12 1QH (The Dunes Holiday Estate, Mablethorpe) was terminated Jun 2026 - its last known
  point was used at first; then the owner removed the park (no website, phone or listings - no way to contact it).
  Parks list now **3,447**; map total **3,367**.
- Owner's parks check spreadsheet (caravan_parks_check.xlsx: all parks, no-website / shared-postcode flags, possible
  duplicates, manual check list) was made in the same session; scripts in scratch only.

## Red-park clean-up, region by region (from 17 Dec 2026)
- "Red" parks = no website and no phone in parks.json (1,706 on 16 Dec). Each is searched online, results in the
  owner's spreadsheet (caravan_parks_check.xlsx, tab "Online checks"). **Owner's rules:** remove a duplicate row (the
  copy without a website), anything that is not a holiday park (residential park homes, cottages, a petrol station...),
  parks that can't be found, closed parks, and parks with neither a website nor a phone number. Keep parks with a phone
  but no website as **"Phone only"**. Only websites confirmed by more than one directory are added; a website seen on one
  directory only is used just when the park has no phone at all.
- Site: map.html cards for parks with no website open park.html and show "Phone only · <number>" (or "No contact details
  yet"); park.html shows a Category row (Park with a website / Phone only). The category is worked out from website and
  telephone, there is no field for it.
- Scripts in scratch: research/<region>.tsv (one row per park checked) + optional <region>_extra.json (renames, chain,
  postcode fixes) -> apply/apply_region.py (edits parks.json/CSV keeping formats).
- Done: North East (65 checked: 45 removed, 20 kept - 16 phone only). Also Kingfisher Leisure Park -> Verdant Leisure,
  Beadnell Bay Caravan Park Ltd postcode NE67 5BX -> NE67 5BN (5BX is the Camping & Caravanning Club site).
- Done: Yorkshire and Humber (109 checked: 63 removed - 15 duplicates, 12 not found, 8 not holiday parks, 3 closed,
  25 no website or phone; 46 kept, most phone only). Tarn Caravan Park = Partington's "Tarn House"; Cowden Caravan Park
  (HU11 4UL) = Larkham's Cowden Holiday Park - its 16 listings moved to Cowden Holiday Park / HU11 4UD in data.json;
  Boroughbridge Club site name/county fixed. Removed real-but-uncontactable parks include Sunnydene, The Pines at
  Runswick Bay, Stoupe Cross, Highgate Howe, Park Rose Village, Railings, Headlands (list in the owner's sheet).
- Done: General East (126 checked: 85 removed - 17 duplicates, 20 not found, 25 not holiday parks (mostly residential
  park-home estates), 23 no website or phone; 41 kept - 6 with a website, 5 with only a booking-site link, 30 phone only).
  Scratby Caravan Park (NR1 3HN, a Norwich postcode) -> Scratby Hall Caravan Park NR29 3SR with new coordinates;
  Woodland Leisure Park -> Woodland Holiday Park. Tingdene North Denes Park = North Denes Caravan Park (NR32 1UX).
  No listings were linked to the removed rows.
- Owner's corrections (17 Dec): removed White Rose Club Ltd (YO60 7QZ, a naturist reserve - not to be listed) and
  Haveringland Hall + Merryhill (residential). Owner's websites: Heron Lakes heron-lakes.co.uk, Elm Farm
  elmfarmcountrypark.co.uk, Brightlingsea (Countrywide Park Homes page), Aspen aspenlodgeescape.co.uk, White Rose
  Holiday Park (YO7 3BA) Harrison's park page. Booking-site links are a stop-gap: the owner finds the real site.
- Done: Central England (238 checked: 129 removed - 29 duplicates, 65 not found, 28 not holiday parks (residential
  park-home estates, Telford Naturist Park - naturist sites are never listed), 1 closed (Woodend Farm), 6 no website or
  phone; 109 kept - 10 with a website, 32 with only a booking/directory link, 67 phone only). Renamed to current names:
  Hopping Farm -> Bakewell Camping and Caravanning Club Site, The Star -> Alton, The Star C&CC Site, Sterretts -> Symonds
  Yat Caravan Park, Frisby Lakes Lodge Park, Sycamore Lakes Park, Golden Sands Ingoldmells, Sealands Holiday Home Park,
  Garden City Park, Highfields and The Haven, Poolview, Royal Hill, Gumburn Leisure Park, Peachley Touring, Seaways/
  Seafields/Mill Hill Caravan Park + Pine Trees (chain Blue Anchor Leisure), Saltmarshe Castle Park (chain Wyldecrest;
  its 4 listings' canonical_park updated). Postcodes fixed: Hawk Lake SY4 5GE, Long Acres WR11 7RP (new coordinates).
  Lincolnshire-coast parks sharing a postcode were matched to the listed park with a website before removing.
- Done: North Wales (228 checked: 89 removed - 32 duplicates or probable duplicates, 50 not found (e.g. the five at
  LL73 8PN, Traeth Bychan), 7 not holiday parks (Pant Mawr LL46 2SS over-50s park homes, holiday-cottage sites such
  as Natures Point and Cromlech Manor Farm, Moel-Y-Berth cafe, "Private Land"); 139 kept - 18 with a website, 43 with
  only a booking/directory link, 78 phone only). Renamed to current names: Mounds/Lyndale -> Lyons Mounds/Lyndale
  Holiday Park (chain Lyons Holiday Parks), Tyddyn Du, Tan-y-Fron, Pant Y Neuadd, Waenfach, Pen Y Garth Lodge Park
  (chain Bala Holiday Parks) and others. Listings relinked: Lyons Winkups Caravan Park (LL22 9EL) -> Lyons Winkups
  Holiday Park LL22 9EN; Sunnyvale -> Sunnyvale Caravan and Lodge site; Lyndale/Mounds listings now linked.
- Done: Scotland (200 checked - the 197 red parks plus 3 with no region that the map puts in Scotland: 59 removed -
  34 duplicates or probable duplicates (e.g. Loch Eck/Stratheck Country Park = Stratheck Holiday Park, Crosslaw =
  Coldingham Bay, Faskally Home Farm = Faskally Woods, Mouswald Lodge Park = Mouswald Caravan Park), 16 not found,
  6 not holiday parks (residential: Grampian Mobile Homes, Cherrytree, Nivensknowe, Beechtree, Annsmuir, Burnbank),
  2 closed (Brownmuir, Mossband), 1 with no contact (Headiton Holidays); 141 kept - 24 with a website, 24 with only a
  booking/directory link, 93 phone only). Renamed to current names: Peterhead Lido -> Marina Bay Holiday Park, Lovat
  Bridge -> Beauly Holiday Park, Free Church Site -> Portmahomack Caravan Site, Scone Palace -> Scone Camping and
  Caravanning Club Site, Nether Craig -> Nethercraig Holiday Park (postcode PH11 8HN), Springwood Estate -> Springwood
  Holiday Park and others; chains added: Argyll Holidays (Hunters Quay, St Catherine's, Springwood), Park Holidays
  (Turnberry), Wyldecrest (St Cyrus). Seaward Holiday Park now has region Scotland. No listings needed relinking.
- Done: North West (190 checked - the 182 red parks plus 8 with no region in Lancashire/Cumbria: 77 removed -
  33 duplicates or probable duplicates (e.g. Partingtons Holiday Centre = Broadwater, Ocean Edge FY7 8JY = Cala Gran,
  Hagans Leisure Park = Beacon Fell View, Plex Moss Lane = Moor Lane Leisure Park, Twyn Ghyll = Ribble Valley Holiday
  Park), 23 not found, 10 not holiday parks (naturist clubs Liverpool Sun & Air and Manchester Sun and Air Society;
  residential: Shireburne, Southwaite Green Mill, Weaver Vale, Summerville, Hunting Hill, Rowanwater, Greenfield Park;
  the company name McCarthy Caravan Parks), 1 closed (Hawkrigg), 10 with no website or phone; 113 kept - 15 with a
  website, 28 with only a booking/directory link, 70 phone only). Renamed to current names: Kneps Farm -> Waters Edge
  Country Park (formerly Kneps Farm), Meathop -> Meathop Fell C&MC Campsite, Thurstaston -> Wirral Country Park C&MC Site,
  Sandgate Farm -> Sandgate Country Park, Oak Head, Docker Holiday Park, Herdwick Croft Holiday Park (chain Lovat Parks)
  and others; Edenside postcode CA17 4PG. Region North West set on Poulton Plaiz, Sunset Park, Redwell, Crook O'Lune,
  Ings Mill, Glenfield. Listings relinked: Twyn Ghyll Leisure Park's 21 -> canonical_park "Ribble Valley Holiday Park".
- Done: South West (179 checked - the 171 red parks plus 8 with no region in Cornwall/Somerset/Glos: 89 removed -
  35 duplicates or probable duplicates (e.g. Priestway = Swanage Coastal Park, Haven Caravan Park DT3 6BQ = Weymouth Bay,
  Waterside DT3 6PP = Bowleaze Cove, Peppermint Park = Golden Sands, Maribou = Seven Bays Park, Chiverton Park = St Agnes
  Holiday Park, Newquay View Resort = Newquay Bay Resort), 13 not found, 20 not holiday parks (residential park home
  estates such as Stour Park, Pinehurst, Rydon Park, Wildwood, St Johns Priory, Golden Sands Hayle, Sun Valley TR9 6RN;
  the company name Shorefield Ltd; Craig Cahoons Watersports), 5 closed (Lookout, Pentire Haven, The Chase, Sunnybank,
  Wear Farm), 16 with no website or phone; 90 kept - 16 with a website, 7 with only a booking/directory link, 67 phone
  only). Trennance Holiday Park renamed Trenance Holiday Park. Region South West set on Hoburne Cotswold Reach (chain
  Hoburne, its own page), Retreat Caravan Park (Burnham-on-Sea), Fairways Holiday Park. Listings relinked to
  canonical_park: Springfield Holiday Park -> Springfield Retreat Lodge Park, Juliots Well Lodge Retreat -> Juliots Well
  Holiday Park, Oxenleaze Farm -> Oxenleaze Farm Caravans, Penmarlam Holiday Park -> Penmarlam Lodge Retreat.
- Done: South East (164 checked - the 161 red parks plus 3 with no region: 118 removed - 17 duplicates or probable
  duplicates (e.g. Solent Village = Thorness Bay, Higworth = Hayling Island Holiday Park, West Sands and Green Lawns =
  Seal Bay Resort, Mill Rythe = Mill Rythe Coastal Village, Pipers = E and J Piper), 33 not found (many tiny Winchelsea
  Beach / Romney Marsh names), 39 not holiday parks (residential park home estates such as Penton Park, Whelpley Hill,
  Roof of the World, Meadow View, Spill Land Farm, Lydd Caravan Park; the Neptune pub at Dymchurch), 3 closed (South
  Hants Country Club, Greenviews, Stalkhurst), 26 with no website or phone (owners-only parks such as Eastfleet, Jesson
  Court, Rye Bay, Sovereign View); 46 kept - 8 with a website, 38 phone only). Saddlebook renamed Saddlebrook Holiday
  Park, Bell Farm renamed Bell Caravan Park, Emberton Country Park postcode MK46 5FJ, The Willows PO20 3SU chain Island
  Meadow. Region South East set on Harbourside Park, Southsea Leisure Park, Spindlewood, The Foxhunter Park. Listings
  relinked: Mill Rythe -> Mill Rythe Coastal Village. Westlands Country Park CT6 7LE (11 sale listings) was removed,
  then put back at the owner's request (no website; phone 01273 372605 from the ukcaravancentre dealer page).
- Done: South Wales (139 red parks checked: 40 removed - 13 duplicates or probable duplicates (e.g. Glan Y Mor = Aber
  Bay, Parc Morlais = Seven Springs, Lydstep Beach Holiday Park = Haven Lydstep Beach, Penally Court Kiln Park = Kiln Park,
  Park Farm Caravans = Park Farm Holiday Park, Wood Park Caravans = Wood Park Leisure Park, Green Meadow Holiday Park =
  Green Meadow Premier Leisure Park), 18 not found, 6 not holiday parks (residential, e.g. Schooner Park), 1 closed,
  2 with no website or phone; 99 kept - 13 with a website, 56 phone only, 30 with only a booking/directory link).
  Renamed: Windmills Caravan Park (postcode SA70 8TT), Irfon River Caravan Park. Postcodes fixed: Old Vicarage SA34 0PE,
  Manorafon SA44 6QH, The Grove SA33 4PJ, Llanungar Fach SA62 6FG, Myrtle SA68 0RW. Green Meadow Premier Leisure Park
  SA3 1LU (no region before) given website premierleisureparks.com, phone 01792 391203, region South Wales.
  Troedrhiwgam Caravan Park kept (no website or phone, but a caravan for sale there) with its myholidaycaravan link.
  Not yet done: 3 no-region parks with county "Wales" that are really North Wales (Kingsley LL22 7PR, Woodlands Hall
  LL15 2AN, Cliff Caravan Park LL65 2UR). Kingsley and Woodlands Hall look like second copies of the Lyons parks
  already listed - both removed 19 Dec at the owner's request; Cliff Caravan Park is now The Cliff (Anglesey Caravan Parks). Troedrhiwgam later given phone 07947 355867 by the owner
  (now phone only).
- Done: Northern Ireland (52 red parks checked: 19 removed - 6 duplicates (e.g. Hayes = Causeway Coast Holiday Park,
  Loch Side = Loughside, Kirkistown = Cloughey, Mill and Walkers = Dunroamin), 10 not found, 2 not holiday parks (Lough
  Erne Yacht Club, Manor House Marine), 1 closed (Clogher Valley); 33 kept). Renamed: Benone Holiday and Leisure Park
  (council), Castlerock Holiday Park and Millfield Holiday Village (chain Bonalston Caravans), Tullans Country Holiday
  Park, The Skerries Holiday Park. Bryansford postcode BT33 0BT. Chain Milne Holiday Parks (milneholidayparks.com) on
  Mourneview, Shanlieve, Cranfield Bay, Silvercove. Note the map leaves out Northern Ireland (BT postcodes) on purpose.
  All regions have now had their red parks checked.
- **Anglesey Caravan Parks** chain (owner, 19 Dec): The Cliff Caravan Park LL65 2UR (was "Cliff Caravan Park",
  no region) and Valley of the Rocks Caravan Park LL65 2LL (phone 01407 765787 from one directory), each linked to its
  page on angleseycaravanparks.co.uk; chain home added to map.html CHAIN_HOME_OVERRIDES. The group also runs
  Porthdafarch South and The Cliff Touring Park - both added later the same day (below).
- Anglesey Caravan Parks, part 2 (19 Dec): added The Cliff Touring Park (LL65 2UR, next to The Cliff, seasonal
  touring, 07763 165779) and Porthdafarch South Caravan Park (LL65 2LS, sales 01407 860634; position from the
  group site's map). The Cliff phone 07763 165779. data.json: 2 homes added BY HAND from
  angleseycaravanparks.co.uk/for-sale/ (Willerby Avonmore 3 bed GBP45,000; Pemberton Abingdon 2024 38x12 GBP60,000,
  both at The Cliff; a sold Willerby Winchester left out). The scraper does not read this site yet: the next monthly
  data.json will drop them unless the site is added to the reader's SITES (cards are a JS slider; text in img alt
  and the card caption "Price: ...").
- **Shorewood Leisure** chain (owner, 17 Dec): Top View, North Bay, Witton Castle, Aldbrough, The White House (YO15 3QN),
  Hornsea, plus Percy Wood and Chesterfield (already chain "Shorewood", websites on shorewoodlg.co.uk). Owner's website
  addresses used; names left as they are because listings are linked by name. CHAIN_HOME_OVERRIDES -> shorewoodlg.co.uk.

## Before the end-of-December run (26 Dec 2026)
- The scraper names files by the date it finishes, so November's run (29 Nov-2 Dec) was labelled Dec_2026, the same as
  December's. Owner asked for it to be renamed Nov_2026 (on the stick). `sources_check.py` also finds "last month" by
  skipping files with the current label, so without the rename it would have skipped November.
- Sent `get_ready_for_december.zip`: `get_ready_for_december.py` (renames November's files without overwriting; checks file
  versions, extra_sites programs, Python add-ons; saves `ready_check.txt`) + current parks_for_website.csv (597,053
  bytes, 2,632 parks; the 15 Dec zip had 3,448). No scraper code changed since 15 Dec.
- After the run check: park_name_aliases.csv may still point to parks renamed/removed 16-19 Dec (never sent here; ask for
  it); McCarthy's "Castle View"; the 2 Anglesey Caravan Parks homes (not scraped, re-add by hand if still for sale).
- **Northumbrian Leisure** (owner, 26 Dec): the group runs 5 parks (northumbrianleisure.co.uk) but only Clifftop and
  Glororum had the chain. Golden Sands Holiday Park Northumberland (NE61 5LF), Riverside Warkworth (postcode NE65 9AD ->
  NE65 0UD, the riverside site by Warkworth; county/town/region/coordinates added) and Sandhaven Caravan Park -> Sandhaven
  Holiday Park (NE33 2NL kept: owner's NE33 2HL was terminated in 2001) now have the chain, the group's park pages and
  phone 01670 860256. data.json: 4 MHC Golden Sands NE61 5LF listings (location says Northumberland) relinked from
  Haven's Lincolnshire Golden Sands; Riverside's Parklink listing moved to NE65 0UD. "Clifftop and Stone Close"
  (NE68 7XY, 2 Parklink listings, no chain) is still a duplicate row of Clifftop Holiday Park.

## End-of-December run (26-27 Dec 2026)
- Owner's run: 16,184 raw -> 10,100. John Fowler and Ladram Bay gave 0 (both sites rebuilt) and myholidayparks (new page layout)
  had no makes/sizes. All three were re-read from here (addresses allowed on the environment) with the new
  `redesigned_sites_scraper.py` (functions `scrape_john_fowler`, `scrape_ladram_bay`, `scrape_myholidayparks`; sent to the owner
  for `extra_sites\`): 69, 15 and 713 homes. **Not wired into `combined_full_scraper.py` yet** - needs the owner's copy of that
  file; it should replace those three entries in `get_scrapers()` before the January run.
- `data.json` was built here from the owner's combined CSV by a scratch script, not `website_update.py` (postcodes: live data by
  link / site+park, then the parks list). Copies: `final_check` (rebuilt sources_check.py) plus a same-home-on-two-listing-sites pass:
  about 520 more removed. Result **9,618** listings, 96.1% with postcode; history month 2026-12 added with a note.
- Rows corrected or left out by checking the sites: Countrywide Park Homes (all were put at Brightlingsea; its residential homes
  dropped, 5 holiday homes put at Alder, Fir View, Amroth Castle); Butlins (Minehead -> Lakeside TA24 5SH, Skegness PE25 1NJ; repeats
  dropped); Andrewshayes (makes/models/years were wrong); Brookside "SOON!" price; Leisure Resorts "from" prices; open-day/offers pages;
  bespoke lodges with no maker. Caravan4you's Willerby Brookwood 2021 at GBP3,100 shown as P.O.A. (looks like GBP31,000).
- myholidayparks pages give map positions and its park pages a postcode: this showed Westlands Country Park is at **Annan DG12 6RS**, not
  Kent CT6 7LE (parks list and its 10 listings fixed; its phone 01273 372605 is still the dealer's), its "Golden Sands" homes are at Dawlish
  (not Mablethorpe) and its "Golden Beach" homes at Sea Palling (not Ingoldmells). Seven parks not on our list got postcodes: Alder
  NR28 0RA, Coastview Shaldon TQ14 0BG, Highfield Fisheries FY6 9DG, The Meadows PE31 7LA, Lagganhouse KA26 0LL, Middlemuir KA5 5NR,
  Kippford Bay DG5 4LF.
- The 2 Anglesey Caravan Parks homes were still for sale on 27 Dec and carried over by hand (again needed next month).
- Before January: 17 more park websites found by the run are in its `new_websites_to_add.csv`; the readers for Butlins, Andrewshayes and
  Countrywide need the fixes above built in; Parklink stops at 100 pages/1,200 homes ("there may be more"). Updated
  park_name_aliases.csv sent. The general reader's model names still pick up advert words ("ALL-IN PRICE", "MANAGERS SPECIAL").

## New readers for the park websites found by the December run (27 Dec 2026)
- `extra_sites\new_sites_scraper.py` (sent to the owner; borrows helpers from `redesigned_sites_scraper.py`; `SITES` dict, one function per site;
  `py extra_sites\new_sites_scraper.py <key>` tests one): Heron Lakes, Sandgreen, Retreat (Burnham), Willowbank, Castle View (Harlech), Normans Bay,
  Park Cliffe, Westlands, Hurley Riverside, Creebridge, Brookside, Andrewshayes, Butlins, Countrywide (holiday homes only), Northumbrian Leisure
  (no prices published -> P.O.A.), Mouswald, Boutique Resorts (Fishguard Bay, Maesmawr, Cenarth Falls; only lodges whose maker is given) and Tempo Leisure.
  **Still to be connected in `combined_full_scraper.py`** (owner's copy needed), with the three redesigned-site readers. Tempo is a sales agent: put
  it in `BACKUP_SOURCES` and only use it for parks whose own website isn't read (nearly all its adverts were copies).
- Andrewshayes refuses this cloud environment (403); its reader was tested on a saved page and its December rows kept from the owner's run.
  Creebridge marks all five of its homes "Out of stock", so none are listed.
- Not readable (visitor check or refused; don't try to get round): South West Holiday Parks, Gorselands, Highfield, Smytham, North Lakes. No homes shown:
  Freshwater Beach, Skelwith (mailing list only). Whitehill is a caravan dealer in Northern Ireland, not the Devon park (wrong website on our list). Leisure Resorts
  gives "from" prices only.
- data.json 9,618 -> **9,675** (6,819 from parks/operators/dealers, 2,856 from listing sites). Listing-site homes kept: Parkdean ~1,270; park's own site read
  but home not on it ~1,240; own site not readable ~240; no website or park not recognised ~120.
- The two Castle View parks were mixed up: castleviewpark.co.uk is Castle View Holiday Park, Harlech (LL46 2UG); Castle View Caravan Park LA6 1FE is
  McCarthy's (mccarthyparks.co.uk). Caravan4you's Bay View / Beetham / Silverdale adverts are Holgates parks. Westlands' website and phone filled in.
- cove.co.uk says Haven has managed Seal Bay since September 2026: its homes may move to Haven's website.

## The 27 Site Fees parks with no website, checked (28 Dec 2026)
- Searched online under the red-park rules; results in the Site Fees Sheet, tab "Check before next run", column G. None was in the December run
  (not on the list then) and no live listing is at any of them.
- Added 4, all phone only (data_source "sitefees.co.uk check (Dec 2026)"): Eryrys Park CH7 4BF (Denbighshire, 01824 780866), Hales Hill Park YO23 7BW
  (Site Fees' "Hales Hill Farm Caravan Site"; 07766 836354; haleshillpark.co.uk seen on one directory only), Lound House Farm Caravan Park YO22 5HY
  (touring, 01947 810383), South Moor Country Park YO42 2NX (Site Fees' "South Moor Park" YO42 4HX is a Barmby Moor village postcode; the park is on
  The Balk beside South Lea, same postcode and point; 01759 388060 from one directory, an older entry says 01759 301216). Parks list **2,636**.
- Left out: Meadfoot = Meadfoot Lodge Park, part of Hurst Lea Caravan Park (PR3 0YP, already listed). Saxdale House Farm (Caravan Club certificated
  site, 01723 892346), Newry Grange (CL) and The Ranch, Irton (5 pitches + pods, Pitchup only) - tiny touring sites, offered to the owner. Foxwist Green,
  Tyddyn Ucha (holiday licences), Elm Lodge HU11 4AZ (exists: pods, fishing lake), Goodwin, Landguard - no website or phone found. The other 14 not found.

## Duplicates taken out of the monthly archive (28 Dec 2026)
- Owner's request: remove duplicate listings from the stored months, dropping the listing-site copy. 4,233 copies removed: Aug 10,095 -> **8,593**,
  Sep 8,675 -> **7,730**, Oct 9,852 -> **8,924**, Nov 10,190 -> **9,360**, Dec 9,675 -> **9,647** (`data.json` changed in step). Only
  listing sites (3,478) and brokers (755) lost rows; no park, operator or dealer advert was removed. Log sent to the owner
  (`caravan_watch_duplicates_removed.csv`).
- Rules as agreed on 15 Dec (same park + make + model, year +-1, size +-1ft, price within 20%, one copy per advert per listing site), but
  stricter: a price more than 2% apart also needs the same bedrooms, year and model; "another park of the same group" only for an identical
  home from 2024 or older, because groups sell the same new model at one price on several parks. Kept adverts took a missing
  year/size/bedrooms/postcode from the copy.
- Left alone: identical adverts on the same website (separate units), and same-named parks with different postcodes (e.g. the two
  identical adverts at "Seaview" CT5 2RY and CH8 9JS). Don't re-run on cleaned files: it would start on second units.
- History notes in months.json say how many copies came out. Counting homes ACROSS months: park spellings differ between months
  ("Coghurst Hall" / "Coghurst Hall Holiday Park"), so match on postcode or a tidied name, not canonical_park alone.

- **29 Dec:** 8 more December copies removed (9,647 -> **9,639**, `data.json` and the 2026-12 archive): North Wales Caravans and SF Parks share stock
  numbers (`/caravan/id/<number>/` in both addresses), so the same number = the same caravan even when the park or year differs. Keep the SF Parks
  advert and take the year from North Wales Caravans (SF Parks' year is often missing; an Atlas Mirage said 2026, really 2008). The scraper does not
  do this yet: check it after each monthly run.

## Manufacturers pages (29 Dec 2026)
- 21 pages (every make with 15+ listings; Omar and Wessex share one, owner's choice, using `makes` and `websites`; "Jubilee" left out: it is a dealer's badge on Willerby, Atlas and Victory models). 10 have RRPs.
  To add a year: add to that maker's `rrps` in `manufacturers.json` (`kind`: `original` = the maker's own list, `compiled` = ours), PDF in `rrp/`.
- **Owner's rule:** use the maker's original list wherever one exists; only put one together where it doesn't. Ours say the year, that they
  were put together using historical data, and the source, at the bottom of every page, and carry no maker's logo.
- **Every list is hosted in `rrp/`** (owner, 29 Dec): no links to St Hermans or Surf Bay Leisure. Only Willerby's and Victory's own price pages are
  linked. The St Hermans and Surf Bay lists that are makers' own documents were copied page by page as pictures from the browser (the cloud
  environment can't download them), so their text can't be searched. Surf Bay's two ABI sheets with no ABI branding (2023, and later 2027) are ours.
- Owner's originals now replace ours for ABI 2024, Europa 2025 and Victory 2024 (his first 2024 list; prices rose later that year), and add
  Carnaby 2024 and Delta 2024. Willerby 2023 (31 Dec 2026): the owner's print of an archived copy of Willerby's price page, effective 3 October 2022. Swift 2022 (1 Jan 2027): page pictures from the owner's prints of a dealer's copy, effective 1 September 2021. Still missing: Europa and Regal 2024, Delta and Regal 2025, Carnaby 2027.
- Swift 2026 and 2027 lists came from Surf Bay Leisure, not Swift, which the owner believes no longer releases RRPs: keep the owner's note on them
  ("Suggested recommended retail prices, not published by Swift") and their `kind`: `suggested` (tag "Suggested prices").
- **Trade prices must never go on the site or in this repo** (the Carnaby 2026 and 2027 trade sheets the owner has are trade, not RRP).
- Closed: Atlas (March 2025; name bought by Rix, Victory's owner), Arronbrook (liquidation, December 2025), Tingdene (December 2023), Sunseeker (7 September 2026), BK
  Bluebird, Cosalt (Victory started in its old Hull factory in 2009; the Cosalt name went on separately until 2010). A closed maker's website
  can stay up as normal (Arronbrook's does), so check the company's status at Companies House, not just its website.
- `caravans.html?make=<make>` (or several, comma-separated) opens the listings with those makes ticked,
  as a table (one caravan per line). `caravans.html` shows a table whenever one manufacturer is picked, until the visitor chooses Grid or Map.

- **Older lists (31 Dec 2026):** ABI 2017, 2019 and 2021, Swift 2018 and 2021, Atlas 2021 (from ABI's and Surf Bay Leisure's websites, copied page by page as pictures). **Owner's rule:** makers' own
  lists are the primary source for RRPs; any other figure is replaced by the maker's list where the two differ. No lists found for 2012-2016, or before 2023 for the other makers.
- Atlas prices exclude double glazing and central heating, which its lists sell as extras (£3,353.44 inc VAT in November 2020; Florida £3,130.31, Festival £3,327.19). Image and the lodges include them.
  Atlas figures from other sources often include them, so check before comparing.

## One name per park (30 Dec 2026)
- Owner found Eryl Hall and Highview each showing as two parks. The park filter on `caravans.html` lists `location`, which was the advert's own
  wording. `tidy_park_names.py` now sets it to the parks-list name: 6,343 listings renamed, filter 1,257 -> **813** entries. Parks sharing a name keep
  the county ("Riverside Caravan Park, Denbighshire"). It matches on postcode + distinctive words, never on a shared name alone; misspellings go in its
  `ALIASES`. Cards show the county after the park, and the search box looks at county and region (they used to be in the advert's wording).
- parks.json: 61 duplicate rows merged (same postcode plus the same website, phone or operator; gaps filled from the removed row; the Kaims pair had
  neighbouring postcodes), and names that had lost their "&" or carried a plot number fixed. 2,636 -> **2,575**. Listings found the right county as a
  result (12 at Golden Sands Rhyl were in Devon).
- The 2026-12 archive was rebuilt from the tidied data; its park count fell (962 -> 799) because each park is counted once. Older months not changed.
- **Lyons prices:** Lyons' page description can hold "available from £200000" while the page shows POA. Four Eryl Hall homes set to P.O.A. The Lyons
  reader on the owner's stick still needs fixing: use the price shown on the page, never the page description.
- **Owner's rule:** parks with two different websites are different parks. Two sites for one park (an old address, or a group's second website, with the
  same phone or operator) don't count: Par Sands, Rye Harbour, Waterside (Paignton), Wood Farm, Praa Sands, Seven Lakes, Spring Willows, Heathergate.
- Decided with the owner: "Lakeside Holiday Park" PO20 1QH = Chichester Lakeside (the row had the contact details of Thornley's Lakeside in Winsford,
  CW7 4EF, which is separate); White Horse = Holme-Next-The-Sea (The White Horse). Coastview Shaldon = Coast View Holiday Park. Silver Sands (IV31 6SP)
  and Lossiemouth Holiday Park (IV31 6NW) are two parks; adverts give Lossiemouth its neighbour's postcode (`WRONG_POSTCODES` puts it right).

## Parks under the wrong chain (31 Dec 2026)
- Cause: the original 643-park list named owners as they were years ago, and nothing re-checked them when parks were sold. Lakesway was sold by Leisure
  Resorts to Pure Leisure in February 2023. Found by comparing each operator's own website listings with the chain on our parks list; repeat after each run.
- Chain corrected on 11 parks (Lakesway, Littondale, Golden Sands Rhyl, Newquay Bay, Newperran, Aber Bay, Cockburnspath, Seaview Sennen, Woodside Coastal
  Retreat, Ocean Heights, Oaklands St Osyth) and filled in on 21 that had none although a listed chain sells there from its own website.
- Same-name mix-ups: Away Resorts' "Golden Sands" is Rhyl LL18 5NA (not Dawlish) and Verdant's "Kingfisher" is DL13 2SJ (not Scotton HG5 9JB); 18 listings
  moved. The scraper will repeat both next month: put them right after the run.
- Not confirmed: Springfield/Woodleigh (Meadows Retreat), Snettisham Holiday Park (Coastfields), Mouswald (Border Caravans), Pentre Mawr (Lloyds), Thornley's 3
  adverts at Ocean Heights. McCarthy, SF Parks and Sunnyvale Holiday Parks have no chain on the parks list.

## New Horizon is its own model (31 Dec 2026)
- The model tidy-up drops the word "New", so ABI New Horizons were shown as "Horizon" (a different, older model). Owner: show "New Horizon" as its own model.
  Put right in `data.json` and the 2026-12 archive from the advert's name; the scraper's clean-up still does it, so check after each run (or fix
  `make_model_cleanup.py`). Seasons MK2 stays under "Seasons" (owner: a MK2 is just a later version of the same model).

## Open items (as of 1 Nov 2026)
- Apply the "new = current year" rule to all sites? (Holgates, St David's, Larkham, Wood Leisure have
  no-year "new" listings) – owner to decide.
- ~343 chain parks still link to the chain's home page rather than the park's own page.
- Owner hasn't decided on 8 suspected wrong chain assignments, 3 Haven-tagged parks not on their Haven
  list (Cardigan View, Garreg Wen, Quay West) or 3 likely duplicate park rows.
- "Abbeyford Caravan Park" (Towyn, LL22 9HN) may be Lyons' Abbeyffordd – chain left blank.
- "Robinson Crusoes Retreat Lower Largo" has a Denbighshire postcode (LL17 0LJ) but is in Fife.
- Scraper code is only on the memory stick and in the zip; owner may want it in a private repo.
