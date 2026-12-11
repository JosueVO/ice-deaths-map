"""Build cities.json for the "How close is this?" search.

Input: cities.json from the npm package "cities.json" (GeoNames, CC BY 4.0).
Output: a compact list of [name, state_or_territory, lat, lng] for the U.S.
and its territories, sorted by name.

Usage: python3 -I make_cities.py <geonames_cities.json> <out.json>
"""
import json, sys

TERRITORIES = {"PR", "GU", "VI", "AS", "MP"}

def main(src, out):
    with open(src, encoding="utf-8") as f:
        cities = json.load(f)
    seen, rows = set(), []
    for c in cities:
        country = c["country"]
        if country == "US":
            st = c["admin1"]
        elif country in TERRITORIES:
            st = country
        else:
            continue
        key = (c["name"].lower(), st)
        if key in seen:
            continue
        seen.add(key)
        rows.append([c["name"], st, round(float(c["lat"]), 3), round(float(c["lng"]), 3)])
    rows.sort(key=lambda r: (r[0].lower(), r[1]))
    # One place per line, so the file stays readable in a text editor.
    with open(out, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]\n")
    print(len(rows), "places written to", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
