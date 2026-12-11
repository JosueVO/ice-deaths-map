"""Build deaths.csv for the ICE deaths map.

Custody deaths: UCLA Behind Bars Data Project, ice_deaths_validated.csv
(github.com/uclalawbehindbars/ICE_custody_mortality), filtered to 2025-01-01 onward.
Coordinates there are the person's LAST DETENTION FACILITY, not the hospital.

Operation deaths: compiled by hand from news coverage (sources in each row).
Scope: people who died during on-duty, interior immigration enforcement
(shootings, or deaths while fleeing agents). Border incidents, off-duty
shootings, and non-fatal incidents are excluded. Coordinates are approximate.

Causes of death: merged from causes.csv (see make_causes.py), matched by name.

Usage:
  python3 -I build_csv.py <ucla_csv> <causes_csv> <out_csv> [previous_deaths_csv]

If previous_deaths_csv is given, any profile, profile_source, photo, or
photo_credit already filled in there is kept, so rebuilding never wipes your
own edits.
"""
import csv
import sys

START = "2025-01-01"

FIELDS = [
    "id", "name", "age", "country", "date_of_death", "year", "type",
    "place_name", "city", "state", "lat", "lng", "location_precision",
    "how_died", "agency", "official_account", "other_account", "profile", "profile_source",
    "reported_cause", "cause_source", "cause_status", "cause_dispute", "cause_link",
    "source_1", "source_2", "photo", "photo_credit",
]
CAUSE_FIELDS = ["reported_cause", "cause_source", "cause_status", "cause_dispute", "cause_link"]
KEEP_FIELDS = ["profile", "profile_source", "photo", "photo_credit"]

STATE_ABBR = {
    "Alabama": "AL", "Arizona": "AZ", "California": "CA", "Colorado": "CO",
    "Florida": "FL", "Georgia": "GA", "Illinois": "IL", "Indiana": "IN",
    "Louisiana": "LA", "Maine": "ME", "Michigan": "MI", "Minnesota": "MN",
    "Mississippi": "MS", "New Jersey": "NJ", "New Mexico": "NM",
    "New York": "NY", "Pennsylvania": "PA", "Puerto Rico": "PR",
    "Texas": "TX", "Virginia": "VA",
}

# Profiles written only from ICE's own releases.
CUSTODY_PROFILES = {
    "Isidro Perez": (
        "Paroled into the U.S. in 1966. Diagnosed with several medical issues at intake; "
        "hospitalized June 17 for unstable angina, discharged back to detention June 25, "
        "and died the next night after reporting chest pains."
    ),
    "Tien Xuan Phan": (
        "Arrested by ICE June 2. Taken to a hospital July 18 after seizures, vomiting and "
        "unresponsiveness, then airlifted to another hospital, where he died the next day."
    ),
}

OPERATION_DEATHS = [
    {
        "name": "Ruben Ray Martinez", "age": "23", "country": "United States (citizen)",
        "date_of_death": "2025-03-15", "place_name": "Traffic stop, South Padre Island",
        "city": "South Padre Island", "state": "TX", "lat": 26.1118, "lng": -97.1681,
        "location_precision": "city", "how_died": "Shot", "agency": "ICE (HSI)",
        "official_account": "Officials said he refused orders to exit his car and ran over an agent. DHS did not acknowledge the death until February 2026.",
        "other_account": "His family said he was trying to comply. His mother said Texas Rangers told her video contradicted the federal account.",
        "source_1": "https://www.aljazeera.com/news/2026/7/13/nine-deaths-tied-to-trumps-immigration-enforcement-operations-in-us",
        "source_2": "https://theweek.com/politics/ice-deaths-shootings-trump-second-term-cbp-dhs",
    },
    {
        "name": "Jaime Alanis", "age": "57", "country": "Mexico",
        "date_of_death": "2025-07-12", "place_name": "Glass House Farms raid, Camarillo",
        "city": "Camarillo", "state": "CA", "lat": 34.2164, "lng": -119.0376,
        "location_precision": "city", "how_died": "Fell from a greenhouse roof during a raid (July 10); died two days later",
        "agency": "Immigration agents (raid)",
        "official_account": "DHS said he was never in custody and was not being chased by federal agents.",
        "other_account": "Relatives said he called them while hiding from immigration authorities.",
        "source_1": "https://www.aljazeera.com/news/2026/7/13/nine-deaths-tied-to-trumps-immigration-enforcement-operations-in-us",
        "source_2": "",
    },
    {
        "name": "Roberto Carlos Montoya Valdez", "age": "52", "country": "Guatemala",
        "date_of_death": "2025-08-14", "place_name": "Interstate 210 near a Home Depot, Monrovia",
        "city": "Monrovia", "state": "CA", "lat": 34.1442, "lng": -117.9990,
        "location_precision": "city", "how_died": "Struck by an SUV while crossing a freeway",
        "agency": "Immigration agents",
        "official_account": "DHS said he was not being pursued by federal agents when he ran.",
        "other_account": "Monrovia police said he ran across the freeway during an operation outside a Home Depot.",
        "source_1": "https://www.aljazeera.com/news/2026/7/13/nine-deaths-tied-to-trumps-immigration-enforcement-operations-in-us",
        "source_2": "",
    },
    {
        "name": "Silverio Villegas González", "age": "38", "country": "Mexico",
        "date_of_death": "2025-09-12", "place_name": "Traffic stop, Franklin Park",
        "city": "Franklin Park", "state": "IL", "lat": 41.9353, "lng": -87.8656,
        "location_precision": "city", "how_died": "Shot", "agency": "ICE",
        "official_account": "DHS said he tried to evade arrest by dragging an officer with his vehicle and the officer feared for his life.",
        "other_account": "Relatives said he had dropped a child off at daycare that morning. Local police video showed the agent describing his injuries as \"nothing major.\"",
        "source_1": "https://www.aljazeera.com/news/2026/7/13/nine-deaths-tied-to-trumps-immigration-enforcement-operations-in-us",
        "source_2": "https://www.nbcnews.com/news/us-news-ice-shootings-list-border-patrol-trump-immigration-operations-rcna254202",
    },
    {
        "name": "Josué Castro Rivera", "age": "24", "country": "Honduras",
        "date_of_death": "2025-10-23", "place_name": "Interstate 264, Norfolk",
        "city": "Norfolk", "state": "VA", "lat": 36.8508, "lng": -76.2859,
        "location_precision": "city", "how_died": "Struck by a pickup truck while fleeing on foot",
        "agency": "ICE",
        "official_account": "DHS called the stop a \"targeted, intelligence-based\" operation and said he \"resisted heavily and fled.\"",
        "other_account": "His brother said he was on his way to a gardening job and had been sending money to family in Honduras.",
        "source_1": "https://abc7.com/post/man-fleeing-immigration-agents-is-fatally-struck-vehicle-virginia-highway/18076914/",
        "source_2": "https://www.cbsnews.com/news/honduras-ice-agents-man-killed-fleeing-virginia-highway",
    },
    {
        "name": "Renée Good", "age": "37", "country": "United States (citizen)",
        "date_of_death": "2026-01-07", "place_name": "34th Street and Portland Avenue, Minneapolis",
        "city": "Minneapolis", "state": "MN", "lat": 44.9407, "lng": -93.2681,
        "location_precision": "intersection (approximate)", "how_died": "Shot", "agency": "ICE",
        "official_account": "DHS Secretary Kristi Noem called her actions \"an act of domestic terrorism.\"",
        "other_account": "The Minneapolis City Council called her \"a member of our community.\" Video showed her turning her wheels away from the officer when he fired.",
        "source_1": "https://theweek.com/politics/ice-deaths-shootings-trump-second-term-cbp-dhs",
        "source_2": "https://www.cbsnews.com/amp/minnesota/news/what-we-know-about-fatal-ice-shooting-minneapolis",
    },
    {
        "name": "Alex Pretti", "age": "37", "country": "United States (citizen)",
        "date_of_death": "2026-01-24", "place_name": "Whittier neighborhood, Minneapolis",
        "city": "Minneapolis", "state": "MN", "lat": 44.9557, "lng": -93.2783,
        "location_precision": "neighborhood (approximate)", "how_died": "Shot during a protest against the Metro Surge operation",
        "agency": "Border Patrol (CBP)",
        "official_account": "Federal authorities initially called him an \"armed agitator.\"",
        "other_account": "Bystander video showed him on the ground holding a phone. An officer had removed his permitted handgun before another officer fired.",
        "source_1": "https://www.aljazeera.com/news/2026/7/13/nine-deaths-tied-to-trumps-immigration-enforcement-operations-in-us",
        "source_2": "https://theweek.com/politics/ice-deaths-shootings-trump-second-term-cbp-dhs",
    },
    {
        "name": "Lorenzo Salgado Araujo", "age": "52", "country": "Mexico",
        "date_of_death": "2026-07-07", "place_name": "Vehicle stop, Houston",
        "city": "Houston", "state": "TX", "lat": 29.7604, "lng": -95.3698,
        "location_precision": "city", "how_died": "Shot", "agency": "ICE",
        "official_account": "DHS said he \"rammed an ICE law enforcement vehicle\" and an officer fired \"in self-defense.\"",
        "other_account": "His family said he had nearly finished getting legal status after 35 years in the U.S. His son said he was driving his construction crew to a job.",
        "source_1": "https://nbcnews.com/news/us-news/ice-shooting-houston-rcna353407",
        "source_2": "https://www.nbcnewyork.com/news/national-international/houston-ice-shooting/6524076/",
    },
    {
        "name": "Johan Sebastián Durán Guerrero", "age": "25", "country": "Colombia",
        "date_of_death": "2026-07-13", "place_name": "Pool and Hill streets, Biddeford",
        "city": "Biddeford", "state": "ME", "lat": 43.4926, "lng": -70.4534,
        "location_precision": "city", "how_died": "Shot", "agency": "ICE",
        "official_account": "DHS said an officer fired \"fearing for public safety\" as he \"attempted to flee the scene.\"",
        "other_account": "Senator Angus King's office said DHS confirmed he was not the target of any warrant. He was authorized to work in the U.S. and had a 3-year-old daughter.",
        "source_1": "https://krdo.com/?p=1742536",
        "source_2": "https://democracynow.org/2026/7/14/maine_ice_shooting_graham_platner",
    },
    {
        "name": "Juan Jairo Coronilla Durán", "age": "28", "country": "Mexico",
        "date_of_death": "2026-07-14", "place_name": "State Road 16, St. Augustine",
        "city": "St. Augustine", "state": "FL", "lat": 29.8946, "lng": -81.3145,
        "location_precision": "city", "how_died": "Struck by a tractor-trailer while fleeing on foot",
        "agency": "ICE and HSI",
        "official_account": "DHS said its officers \"conducted an operation\" and an incident resulted \"in the death of a Mexican national,\" without naming him.",
        "other_account": "A Mexican official said he was vacationing in the U.S. on a tourist visa.",
        "source_1": "https://www.newsweek.com/man-killed-florida-ice-encounter-named-12199894",
        "source_2": "https://abcnews.com/US/wireStory/mexican-man-killed-after-ice-encounter-florida-vacation-134964906",
    },
    {
        "name": "Mario David Coronado Juárez", "age": "35", "country": "Guatemala",
        "date_of_death": "2026-09-20", "place_name": "Century Avenue SW, Grand Rapids",
        "city": "Grand Rapids", "state": "MI", "lat": 42.9634, "lng": -85.6681,
        "location_precision": "city", "how_died": "Car crash after driving away from an attempted ICE stop",
        "agency": "ICE",
        "official_account": "DHS said officers had ended the pursuit and were about half a mile away when he crashed.",
        "other_account": "Friends said he worked construction and supported a wife and three children in Guatemala.",
        "source_1": "https://www.wdbo.com/news/homeland-security/AYWLSNJGH44XXGZTHDJRVESVBQ/",
        "source_2": "https://michiganadvance.com/2026/09/25/grand-rapids-community-demands-answers-after-guatemalan-man-dies-fleeing-attempted-ice-stop/",
    },
]


def clean(v):
    return "" if v is None or v.strip() in ("", "NA") else v.strip()


# Typos in the source data, corrected to the spelling in ICE's own notices.
NAME_FIXES = {
    "Franscico Gaspar Andres": "Francisco Gaspar Andres",
    "Nenko Stanvev Gantchev": "Nenko Stanev Gantchev",
}


# Facility names the source data gets wrong, corrected to the name in ICE's own
# press releases and detainee death reports (the coordinates are already right).
PLACE_FIXES = {
    "Karnes County Correctional Center": "Karnes County Immigration Processing Center",
}


def clean_name(name):
    # The UCLA file lists ICE's mistaken name as an alias; keep the real name only.
    name = name.split(" Aka ")[0].strip()
    return NAME_FIXES.get(name, name)


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(src, causes_path, out, previous=None):
    rows = []
    for r in read_csv(src):
        if r["dod"] < START:
            continue
        name = clean_name(clean(r["name"]))
        death_place = clean(r["death_location"])
        facility = clean(r["detention_center_name"])
        facility = PLACE_FIXES.get(facility, facility)
        same_place = death_place.lower() == facility.lower()
        how = f"Died at {death_place}" if death_place and not same_place else ""
        rows.append({
            "name": name,
            "age": clean(r["age"]),
            "country": clean(r["listed_citizenship"]),
            "date_of_death": r["dod"],
            "type": "custody",
            "place_name": facility,
            "city": clean(r["detention_center_city"]),
            "state": clean(r["detention_center_state"]) or STATE_ABBR.get(clean(r["death_state"]), ""),
            "lat": float(r["latitude"]),
            "lng": float(r["longitude"]),
            "location_precision": "detention facility",
            "how_died": how,
            "agency": "ICE custody",
            "official_account": "",
            "other_account": "",
            "profile": CUSTODY_PROFILES.get(name, ""),
            "source_1": clean(r["ice_press_release"]),
            "source_2": clean(r["ice_death_report"]),
        })
    for o in OPERATION_DEATHS:
        rows.append({**o, "type": "operation", "profile": o.get("profile", "")})

    causes = {c["name"]: c for c in read_csv(causes_path)}
    missing = []
    for r in rows:
        c = causes.get(r["name"])
        if c:
            for k in CAUSE_FIELDS:
                r[k] = c[k]
        else:
            missing.append(r["name"])
    unused = sorted(set(causes) - {r["name"] for r in rows})

    kept = 0
    if previous:
        prev = {p["name"]: p for p in read_csv(previous)}
        for r in rows:
            p = prev.get(r["name"])
            if not p:
                continue
            for k in KEEP_FIELDS:
                if p.get(k, "").strip():
                    r[k] = p[k]
                    kept += 1

    rows.sort(key=lambda r: r["date_of_death"])
    for i, r in enumerate(rows, 1):
        r["id"] = i
        r["year"] = r["date_of_death"][:4]

    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})

    n_c = sum(r["type"] == "custody" for r in rows)
    n_o = sum(r["type"] == "operation" for r in rows)
    print(f"wrote {len(rows)} rows ({n_c} custody, {n_o} operation) to {out}")
    print(f"causes matched: {len(rows) - len(missing)} of {len(rows)}")
    if missing:
        print("no cause found for:", missing)
    if unused:
        print("causes.csv names not in data:", unused)
    if previous:
        print(f"kept {kept} existing profile/photo values from {previous}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
