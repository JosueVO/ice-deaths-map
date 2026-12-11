# Deaths Connected to ICE Since January 2025

An interactive public-memory map for RHE 309J, Project 4: Public Memory.
Josue Ortiz, Fall 2026.

**View the map:** https://josuevo.github.io/ice-deaths-map/

Each pin is one person who died in Immigration and Customs Enforcement custody or during an immigration enforcement operation between January 2025 and October 2026.

## How to use it

- **Red circles** are deaths in ICE custody, placed at the person's last detention facility.
- **Blue diamonds** are deaths during enforcement operations (shootings by agents, or deaths while fleeing agents), placed at the approximate location.
- **Click a pin or a name** to see who the person was. For deaths during operations, the card shows the official account next to other accounts of the same death.
- Each card shows the **reported cause of death** and who reported it (ICE, a medical examiner, police, or family). When ICE never released a cause, the card says "No official cause made public." When a family, witness, or expert disputes the official cause, that appears under "What others say."
- **Play** or drag the timeline to watch the deaths add up month by month.
- **Zoom to Texas** shows the deaths closest to UT.
- **How close is this to you?** is the first thing on the page. Type any U.S. city to drop a pin there, draw a line to the nearest death, and list the next closest. The city is looked up in a list stored with the page, so nothing typed is sent anywhere.
- **Filter the map** holds the type filters, the state picker and the timeline. It starts folded on every screen so the map comes first; open it to filter or play the timeline.
- **Names** lists everyone on the map in order of death, whatever the filters show.
- **What isn't known** lists the people with no official cause of death made public and the people with no family statement or profile.
- On phones the page keeps the same order, with the card under the map.

No installation is needed. The link above opens in any browser.

## Data sources

**Deaths in custody (61 people).** UCLA Law Behind Bars Data Project, ICE custody mortality dataset, validated file updated November 19, 2026: https://github.com/uclalawbehindbars/ICE_custody_mortality. Each entry links to ICE's own press release and detainee death report.

**Deaths during operations (11 people).** Compiled from news coverage (Associated Press, Al Jazeera, NBC News, The Week, Newsweek, Michigan Advance and others). Each entry links to its sources. Included: on-duty, interior immigration enforcement where the person was shot or died fleeing agents. Not included: border incidents, an off-duty shooting, and shootings the person survived. Coordinates for these entries are approximate, mostly at the city center.

**Causes of death.** ICE press releases and detainee death reports (as summarized in Wikipedia's List of deaths in ICE detention), medical examiner and autopsy findings, and news coverage. Each card links to where the cause came from. Causes were compiled in November 2026, so some that were "pending" may have been released since.

**Map shapes.** U.S. Census Bureau cartographic boundaries via us-atlas 3.0.1. Built with Leaflet 1.9.4.

**City list.** GeoNames (CC BY 4.0), via the cities.json npm package: U.S. and territory places with more than 1,000 people. License in `LICENSE-cities-geonames.txt`.

## Files

| File | What it is |
| --- | --- |
| `index.html` | The page itself, with the security policy at the top |
| `styles.css` | The page's colors, fonts and layout |
| `app.js` | The map, the city search, the cards and the lists |
| `vendor/` | The three code libraries the map uses (Leaflet, PapaParse, topojson-client), stored here instead of loaded from other sites, each with its license |
| `deaths.csv` | One row per person, with sources. The `profile` column is the short paragraph about who the person was, and `profile_source` links to where it came from |
| `states-10m.json` | U.S. state shapes for the base map |
| `leaflet.css` | Leaflet's stylesheet (same BSD license as `vendor/leaflet.js`) |
| `cities.json` | U.S. city names and coordinates for the distance search |
| `LICENSE-cities-geonames.txt` | License for the city list |
| `causes.csv` | Reported cause of death for each person, with source and any dispute |
| `scripts/build_csv.py` | Script that built `deaths.csv` from the UCLA dataset, the hand-compiled operation deaths, and `causes.csv` |
| `scripts/make_causes.py` | Script that wrote `causes.csv` |
| `scripts/add_profiles.py` | The short profile of each person and the source it came from, written into `deaths.csv` |
| `scripts/make_cities.py` | Script that built `cities.json` from GeoNames |
| `images/` | Photos shown on each person's card |
| `fonts/` | Source Sans Pro and Merriweather (regular for names, bold for titles), the open-source fonts of the U.S. Web Design System, with their licenses |
| `share.png` | The preview image that shows when the link is posted (a map with pins only, no photos of people) |
| `favicon.svg` | The small icon in the browser tab |

## Sharing the link

When the link is posted on social media or in a text, the preview shows the page title, a one-line description and `share.png`. These are set in the `og:` and `twitter:` lines at the top of `index.html`. If the site ever moves to a new address, update `og:url` and `og:image` there.

## Photos

Each card shows a photo when one is set in the `photo` column of `deaths.csv`, with the credit from `photo_credit`. To hide every photo, set `SHOW_PHOTOS` to `false` near the top of `app.js`; each card then leads with the person's written profile alone.

To add a photo:

1. Save it into the `images/` folder with a simple name, like `images/isidro-perez.jpg`, under about 300 KB.
2. Remove its hidden metadata (camera, date, GPS location). On a Mac, open it in Preview, choose Tools > Show Inspector, and on the GPS tab click Remove Location Info; on Windows, right-click the file > Properties > Details > Remove Properties and Personal Information. All current photos have none.
3. Put the path in the person's `photo` column and the credit in `photo_credit` (for example, `Family photo via NBC News`), then upload the image and `deaths.csv`.

Only use photos that a family or news outlet has made public, and always fill in the credit. If the `photo` column is empty, the card says "No public photo."

## Running it locally (optional)

The page loads its data files, so it needs to be served rather than opened by double-clicking:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Privacy and security

- The page loads only its own files: no outside scripts, fonts, trackers, analytics or map tiles. A Content-Security-Policy line at the top of `index.html` tells browsers to block anything else.
- The city search runs entirely in the visitor's browser. Nothing typed is sent or saved.
- Every piece of data shown on the page is escaped before display, so a mistake or bad text in `deaths.csv` can't run as code.
- Links to sources open in a new tab without telling the other site where the visitor came from.
- There are no passwords, keys or personal files in this repo. Keep it that way: never upload a `.env` file, keys or tokens.
- GitHub hosts the page and keeps its own server logs under its privacy policy.

## Third-party material

- **Data.** Deaths in custody come from the UCLA Law Behind Bars Data Project (built on Andrew Free's records). Deaths during operations come from the news sources linked on each entry. Facts like names, dates and places are credited to their sources.
- **Photos** belong to the families, photographers and outlets credited on each card. They are shown for remembrance and education and are not covered by any license in this repo. Do not reuse them from here.
- **Code libraries:** Leaflet (BSD 2-Clause), PapaParse (MIT) and topojson-client (ISC), with licenses in `vendor/`.
- **Fonts:** Source Sans Pro and Merriweather, SIL Open Font License, with licenses in `fonts/`.
- **City list:** GeoNames, CC BY 4.0, license in `LICENSE-cities-geonames.txt`.
- **Map shapes:** U.S. Census Bureau boundaries (public domain) via us-atlas.

## Removal requests

The page footer says anyone can ask for a photo, or anything on a card about them or their family, to be changed or taken down. To remove a photo: clear that person's `photo` and `photo_credit` cells in `deaths.csv`, upload it, and delete the image from `images/`. To change a profile, edit that person's row in `scripts/add_profiles.py` (or the `profile` cell in `deaths.csv`) and upload the updated `deaths.csv`.
