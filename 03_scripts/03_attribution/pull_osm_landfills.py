"""
pull_osm_landfills.py
=====================
Purpose:
    Extracts all OpenStreetMap features tagged with `landuse=landfill` across
    the geographic territory of India using the Overpass API, transforming
    the query response into a standardized GeoJSON FeatureCollection.

Output:
    01_raw_data/auxiliary/landfills/osm_landfill_extract.geojson
"""

import json
import logging
import os
import sys
import urllib.request
import urllib.parse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

OVERPASS_ENDPOINT = "https://overpass-api.de/api/interpreter"
OUTPUT_GEOJSON = os.path.normpath(
    "01_raw_data/auxiliary/landfills/osm_landfill_extract.geojson"
)

OVERPASS_QUERY = """[out:json][timeout:90];
area["ISO3166-1"="IN"][admin_level=2]->.searchArea;
(
  node["landuse"="landfill"](area.searchArea);
  way["landuse"="landfill"](area.searchArea);
  relation["landuse"="landfill"](area.searchArea);
);
out center tags;
"""

def fetch_osm_landfills():
    logging.info("Querying Overpass API for landuse=landfill across India...")
    headers = {
        "User-Agent": "MethaneIndiaResearch/1.0 (Contact: research@methaneindia.org)"
    }
    data = OVERPASS_QUERY.encode("utf-8")
    req = urllib.request.Request(OVERPASS_ENDPOINT, data=data, headers=headers)

    with urllib.request.urlopen(req, timeout=120) as resp:
        if resp.status != 200:
            raise RuntimeError(f"Overpass API returned HTTP status {resp.status}")
        payload = json.loads(resp.read().decode("utf-8"))

    elements = payload.get("elements", [])
    logging.info(f"Retrieved {len(elements)} raw elements from Overpass.")

    features = []
    for elem in elements:
        elem_type = elem.get("type")
        elem_id = elem.get("id")
        tags = elem.get("tags", {})

        lon = None
        lat = None
        if elem_type == "node":
            lat = elem.get("lat")
            lon = elem.get("lon")
        elif "center" in elem:
            lat = elem["center"].get("lat")
            lon = elem["center"].get("lon")

        if lat is None or lon is None:
            continue

        feature = {
            "type": "Feature",
            "id": f"{elem_type}/{elem_id}",
            "properties": {
                "osm_id": elem_id,
                "osm_type": elem_type,
                "name": tags.get("name", "Unnamed Landfill"),
                "name_en": tags.get("name:en", ""),
                "operator": tags.get("operator", ""),
                "landuse": tags.get("landuse", "landfill"),
                "waste": tags.get("waste", ""),
                "all_tags": tags
            },
            "geometry": {
                "type": "Point",
                "coordinates": [round(lon, 6), round(lat, 6)]
            }
        }
        features.append(feature)

    geojson = {
        "type": "FeatureCollection",
        "name": "osm_india_landfills",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
        },
        "features": features
    }

    os.makedirs(os.path.dirname(OUTPUT_GEOJSON), exist_ok=True)
    with open(OUTPUT_GEOJSON, "w", encoding="utf-8") as f:
        json.dump(geojson, f, indent=2, ensure_ascii=False)

    logging.info(
        f"Successfully written {len(features)} landfill features to {OUTPUT_GEOJSON}"
    )
    return len(features)

if __name__ == "__main__":
    try:
        count = fetch_osm_landfills()
        print(f"COMPLETE: Extracted {count} landfill features.")
    except Exception as e:
        logging.error(f"Failed to fetch OSM landfills: {e}")
        sys.exit(1)
