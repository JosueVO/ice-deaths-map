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
- The **Names** section below the map lists everyone shown with the current filters.

No installation is needed. The link above opens in any browser.

## Data sources

**Deaths in custody (61 people).** UCLA Law Behind Bars Data Project, ICE custody mortality dataset, validated file updated November 19, 2026: https://github.com/uclalawbehindbars/ICE_custody_mortality. Each entry links to ICE's own press release and detainee death report.

**Deaths during operations (11 people).** Compiled from news coverage (Associated Press, Al Jazeera, NBC News, The Week, Newsweek, Michigan Advance and others). Each entry links to its sources. Included: on-duty, interior immigration enforcement where the person was shot or died fleeing agents. Not included: border incidents, an off-duty shooting, and shootings the person survived. Coordinates for these entries are approximate, mostly at the city center.

**Causes of death.** ICE press releases and detainee death reports (as summarized in Wikipedia's List of deaths in ICE detention), medical examiner and autopsy findings, and news coverage. Each card links to where the cause came from. Causes were compiled in November 2026, so some that were "pending" may have been released since.

**Map shapes.** U.S. Census Bureau cartographic boundaries via us-atlas 3.0.1. Built with Leaflet 1.9.4.

## Files

| File | What it is |
| --- | --- |
| `index.html` | The page: layout, styles and map code |
| `deaths.csv` | One row per person, with sources |
| `states-10m.json` | U.S. state shapes for the base map |
| `leaflet.css` | Leaflet stylesheet |
| `causes.csv` | Reported cause of death for each person, with source and any dispute |
| `scripts/build_csv.py` | Script that built `deaths.csv` from the UCLA dataset, the hand-compiled operation deaths, and `causes.csv` |
| `scripts/make_causes.py` | Script that wrote `causes.csv` |
| `images/` | Photos shown on each person's card |
| `fonts/` | Source Sans Pro and Merriweather, the open-source fonts of the U.S. Web Design System, with their licenses |

## Adding photos

1. Save the photo into the `images/` folder with a simple name, like `images/isidro-perez.jpg`. Keep each file under about 300 KB.
2. In `deaths.csv`, put that path in the person's `photo` column and the credit in `photo_credit` (for example, `Family photo via NBC News`).
3. Upload the image and the updated `deaths.csv` to the repo.

If the `photo` column is empty, or the file can't be found, the card shows "No public photo." Only use photos that a family or news outlet has made public, and always fill in the credit.

## Running it locally (optional)

The page loads its data files, so it needs to be served rather than opened by double-clicking:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.
