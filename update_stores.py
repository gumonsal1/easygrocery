# update_stores.py — download the list of grocery stores of Québec (run it by hand)
#
# What: asks OpenStreetMap (Overpass) ONCE for every Maxi, IGA, Super C, Metro,
#       Provigo and Walmart store in Québec, and saves them in data/stores_QC.json.
# Why:  the website then finds nearby stores in this file (Step 3), without asking
#       Overpass at every search (Overpass is a free shared server, often busy).
# When: by hand, from time to time (e.g. every week or two):
#           py update_stores.py
# Safety: the old file is replaced ONLY if the download worked and looks complete.
#
# Data: © OpenStreetMap contributors, license ODbL (credit shown in the site and README).

import json
from datetime import date

import requests

from easygrocery import OVERPASS_URL, STORES_FILE, detect_chain  # same settings and chain detection as Step 3

MIN_STORES = 500  # fewer than this → something went wrong, keep the old file

# All supermarkets and big stores inside the province of Québec (ISO code CA-QC)
QUERY = """
[out:json][timeout:300];
area["ISO3166-2"="CA-QC"][admin_level=4]->.quebec;
nwr(area.quebec)["shop"~"^(supermarket|department_store)$"];
out center tags;
"""

print("Asking OpenStreetMap (Overpass) for the stores of Québec… (can take 1-3 minutes)")
response = requests.post(
    OVERPASS_URL,
    data={"data": QUERY},
    headers={"User-Agent": "EasyGrocery-student-project"},  # say who we are
    timeout=400,
)
if response.status_code != 200:
    raise RuntimeError(f"Overpass did not answer (error {response.status_code}). "
                       "Nothing was changed. Try again in a few minutes.")

stores = []
for place in response.json()["elements"]:
    tags = place.get("tags", {})
    chain = detect_chain(tags)
    if chain is None:
        continue  # not one of our 6 chains
    # A store can be a point ("node", has lat/lon) or a building ("way", has a "center")
    position = place if "lat" in place else place.get("center")
    if not position:
        continue
    number = tags.get("addr:housenumber", "")
    street = tags.get("addr:street", "")
    stores.append({
        "chain": chain,
        "name": tags.get("name", chain),
        "address": f"{number} {street}".strip() or "address not available",
        "latitude": position["lat"],
        "longitude": position["lon"],
    })

if len(stores) < MIN_STORES:
    raise RuntimeError(f"Only {len(stores)} stores received (expected more than {MIN_STORES}). "
                       "Nothing was changed. Try again later.")

with open(STORES_FILE, "w", encoding="utf-8") as file:
    json.dump({"updated": date.today().isoformat(), "source": "© OpenStreetMap contributors (ODbL)",
               "stores": stores}, file, ensure_ascii=False, indent=1)

# Show a small summary
count = {}
for store in stores:
    count[store["chain"]] = count.get(store["chain"], 0) + 1
print(f"✅ {len(stores)} stores saved in {STORES_FILE} ({date.today().isoformat()}):", count)
