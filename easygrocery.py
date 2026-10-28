# easygrocery.py — the EasyGrocery functions, used by the website (app.py)
#
# What: the same functions as in the notebook EasyGrocery_MVP.ipynb (Steps 1 to 11),
#       copied here so the website can use them with:  import easygrocery as eg
# Why:  one single copy of the logic for the website. The notebook stays the
#       explained document. RULE: when a function changes, change it HERE
#       (and in the notebook if you want the explanation to stay true).
#
# Differences with the notebook (on purpose, small):
#   - the AI client is created here, only if the key exists (the website checks it);
#   - AI_PROVIDER chooses Gemini or Groq FOR EACH STEP (mixed, 2026-10-21); Steps 4, 6, 7 and 11 call ask_ai();
#   - explain_result() has a "language" option (the website is in French);
#   - get_coordinates() uses the GeoNames file by default (decision 2026-10-21, after geocoder.ca
#     blocked us; same change in the notebook);
#   - find_nearby_stores() reads the stores file data/stores_QC.json by default (2026-10-22);
#   - show_map() escapes the store address (it comes from OpenStreetMap) before putting it on the map;
#   - functions that only print or ask with input() (Steps 6 questions, 9, 10 list)
#     are not here: the website shows them with its own screens.

import html                             # to show texts from the internet safely on the map
import json                             # to read the stores file (data/stores_QC.json)
import os                               # to read the secret key (environment variable)
import time                             # to wait between requests (be polite with épiceries.ca)
from itertools import combinations      # every group of N stores (Step 8)

import requests                         # to call épiceries.ca and Overpass
import folium                           # free maps (OpenStreetMap)
from geopy.geocoders import Nominatim   # postal code → coordinates (OpenStreetMap)
from geopy.distance import geodesic     # distance in km between two points
from google import genai                # the Gemini AI library
from google.genai import types          # settings for a Gemini request
from groq import Groq                   # the Groq AI library (open models, e.g. gpt-oss-120b)
import anthropic                        # the Claude AI library (Anthropic)
from pydantic import BaseModel          # describes the exact shape of an AI answer


# =====================================================================
# Part 0 — Configuration (same values as the notebook, Part 0.2)
# =====================================================================

MAX_STORES = 3                                       # max stores in option B
LOCATION_PROVIDER = "geonames"                       # postal code → position: "geonames", "geocoder_ca" or "nominatim"
# GeoNames file (free, CC-BY 4.0): position of the first 3 characters of each Canadian postal code (e.g. "J3Y")
GEONAMES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "geonames_CA.txt")
GEOCODER_CA_URL = "https://geocoder.ca/"             # Canadian postal codes (free, max 2 requests/second)
API_BASE_URL = "https://epiceries.ca/api"            # prices
OVERPASS_URL = "https://overpass-api.de/api/interpreter"  # stores near the user
# Where the stores come from (Step 3): "file" = data/stores_QC.json (made by hand with
# update_stores.py, never busy) or "overpass" = ask OpenStreetMap at every search.
STORES_PROVIDER = "file"
STORES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "stores_QC.json")
CHAINS = ["maxi", "iga", "superc", "metro", "provigo", "walmart"]  # chains épiceries.ca knows
# Which AI answers each AI step: "claude", "gemini" or "groq" (one word to switch a step).
# Decision 2026-10-22: everything with Claude Haiku 5.5 (paid, prepaid credit):
# best Step 7 quality in our tests, no "busy" (503) errors, ≈ 0.5 cent per 2-product search.
# History: Gemini free = 20/day and often 503; Groq free = 8 000 tokens/minute (too small for Step 7).
AI_PROVIDER = {
    "understand": "claude",  # Step 4  — understand the grocery list
    "kinds": "claude",       # Step 6  — the kinds of each product
    "match": "claude",       # Step 7  — the matching products (long lists)
    "explain": "claude",     # Step 11 — the friendly explanation
}
GEMINI_MODEL = "gemini-flash-latest"                 # Gemini model (decided 2026-10-21, Q6)
GROQ_MODEL = "openai/gpt-oss-120b"                   # Groq model (largest one in our Groq account)
CLAUDE_MODEL = "claude-haiku-5-5"                    # Claude model: Haiku 5.5 = fast and cheapest (paid, prepaid credit)
CLAUDE_EFFORT = "low"                                # how much Claude "thinks": "low" = fast and cheap
MAX_RESULTS_PER_SEARCH = 300                         # Step 5: max 3 pages of 100
MAP_FILE = "easygrocery_map.html"                    # Step 10: the map is also saved here

# How each chain is written for people (épiceries.ca uses short codes)
CHAIN_NAMES = {"maxi": "Maxi", "iga": "IGA", "superc": "Super C",
               "metro": "Metro", "provigo": "Provigo", "walmart": "Walmart"}

# Part 0.3 — the AI clients. Each one is created only if its key exists;
# the website calls missing_ai_keys() before any AI step and shows a clear message.
AI_NAMES = {"gemini": "Google Gemini", "groq": "Groq (gpt-oss-120b)", "claude": "Claude (Haiku 5.5)"}
AI_KEY_NAMES = {"gemini": "GEMINI_API_KEY", "groq": "GROQ_API_KEY", "claude": "ANTHROPIC_API_KEY"}
AI_NAME = " + ".join(AI_NAMES[p] for p in sorted(set(AI_PROVIDER.values())))  # e.g. "Google Gemini + Groq (gpt-oss-120b)"
gemini_client = genai.Client() if os.environ.get("GEMINI_API_KEY") else None
groq_client = Groq() if os.environ.get("GROQ_API_KEY") else None
claude_client = anthropic.Anthropic() if os.environ.get("ANTHROPIC_API_KEY") else None


def missing_ai_keys():
    """Return the names of the keys we need but do not have, e.g. ["GROQ_API_KEY"] (empty list = all good)."""
    clients = {"gemini": gemini_client, "groq": groq_client, "claude": claude_client}
    return sorted({AI_KEY_NAMES[p] for p in AI_PROVIDER.values() if clients[p] is None})


def ask_ai(step, instructions, question, answer_shape=None):
    """Send fixed instructions + a question to the AI chosen for this step in AI_PROVIDER
    ("gemini", "groq" or "claude").

    step = "understand", "kinds", "match" or "explain".
    answer_shape = a BaseModel class (e.g. GroceryItems): the answer must have exactly
    this shape, and we get it back as that object. Without it, we get plain text.
    Why one function: Steps 4, 6, 7 and 11 do not need to know which AI answers.
    """
    provider = AI_PROVIDER[step]

    if provider == "gemini":
        config = types.GenerateContentConfig(system_instruction=instructions)
        if answer_shape is not None:
            config.response_mime_type = "application/json"  # answer in JSON...
            config.response_schema = answer_shape             # ...with exactly this shape
        response = gemini_client.models.generate_content(model=GEMINI_MODEL, contents=question, config=config)
        answer = response.parsed if answer_shape is not None else response.text

    elif provider == "groq":
        settings = {
            "model": GROQ_MODEL,
            "messages": [{"role": "system", "content": instructions},  # the fixed instructions
                         {"role": "user", "content": question}],       # the question of this search
        }
        if answer_shape is not None:
            # Ask for JSON with exactly the shape of answer_shape
            settings["response_format"] = {"type": "json_schema", "json_schema": {
                "name": answer_shape.__name__, "schema": answer_shape.model_json_schema()}}
        response = groq_client.chat.completions.create(**settings)
        text = response.choices[0].message.content
        try:
            answer = answer_shape.model_validate_json(text) if answer_shape is not None else text
        except ValueError:
            answer = None  # the JSON did not have the right shape

    elif provider == "claude":
        settings = {
            "model": CLAUDE_MODEL,
            "max_tokens": 16000,                         # max length of the answer (thinking included)
            "output_config": {"effort": CLAUDE_EFFORT},  # "low" = quick and cheap
            "system": instructions,                      # the fixed instructions
            "messages": [{"role": "user", "content": question}],  # the question of this search
        }
        if answer_shape is not None:
            # Structured outputs: the answer MUST have exactly the shape of answer_shape
            response = claude_client.messages.parse(output_format=answer_shape, **settings)
            answer = response.parsed_output
        else:
            response = claude_client.messages.create(**settings)
            answer = "".join(block.text for block in response.content if block.type == "text")
        if response.stop_reason == "refusal":
            raise RuntimeError("Claude declined to answer this question.")
        if response.stop_reason == "max_tokens":
            raise RuntimeError("Claude's answer was cut (too long).")

    else:
        raise ValueError(f"AI_PROVIDER '{provider}' (step '{step}') is not supported. Use 'gemini', 'groq' or 'claude'.")

    # No usable answer → stop with a clear message
    if not answer:
        raise RuntimeError(f"The AI ({AI_NAMES[provider]}) did not return a valid answer.")
    return answer


# =====================================================================
# Step 1 — Read the 3 inputs
# =====================================================================

def read_inputs(postal_code, grocery_list, radius_km):
    """Return (clean_postal_code, clean_grocery_list, radius_as_number)."""

    # --- 1. Postal code, e.g. "h2x1y4" or " H2X 1Y4 " -> "H2X 1Y4" ---
    code = postal_code.upper().replace(" ", "")  # capital letters, no spaces
    # A Canadian postal code has 6 characters: letter, digit, letter, digit, letter, digit
    is_valid = (
        len(code) == 6
        and code[0].isalpha() and code[1].isdigit()
        and code[2].isalpha() and code[3].isdigit()
        and code[4].isalpha() and code[5].isdigit()
    )
    if not is_valid:
        raise ValueError(f"Invalid postal code: '{postal_code}'. Example of a valid one: H2X 1Y4")
    clean_postal_code = code[:3] + " " + code[3:]  # put the space back: "H2X 1Y4"

    # --- 2. Grocery list, e.g. "  épinards, tomates " -> "épinards, tomates" ---
    # We keep it as text: Step 4 (AI) will split it into products.
    clean_grocery_list = grocery_list.strip()  # remove spaces at the start and end
    if clean_grocery_list == "":
        raise ValueError("The grocery list is empty. Example: épinards, tomates")

    # --- 3. Radius in km, e.g. "5" or "2,5" -> 5.0 or 2.5 ---
    text = str(radius_km).replace(",", ".")  # in Québec we often write 2,5 instead of 2.5
    try:
        radius = float(text)  # convert the text to a number
    except ValueError:
        raise ValueError(f"The radius must be a number of km, not '{radius_km}'. Example: 5")
    if radius <= 0:
        raise ValueError(f"The radius must be more than 0 km (you gave {radius}).")

    return clean_postal_code, clean_grocery_list, radius


# =====================================================================
# Step 2 — Postal code → coordinates
# =====================================================================

def get_coordinates(postal_code):
    """Return (latitude, longitude) of a clean postal code, e.g. "H2X 1Y4"."""

    if LOCATION_PROVIDER == "geonames":
        # Approximate position: the center of the zone of the first 3 characters ("J3Y 5E8" → "J3Y").
        # The file is on our computer: no internet, no limit, never "busy".
        zone = postal_code[:3]
        with open(GEONAMES_FILE, encoding="utf-8") as file:
            for line in file:
                # One zone per line, separated by tabs: CA, J3Y, place, ..., latitude (10th), longitude (11th)
                columns = line.rstrip("\n").split("\t")
                if columns[1] == zone:
                    return float(columns[9]), float(columns[10])
        raise ValueError(f"Postal code '{postal_code}' was not found on the map.")

    elif LOCATION_PROVIDER == "geocoder_ca":
        # geocoder.ca knows Canadian postal codes (OpenStreetMap/Nominatim misses many, e.g. J3Y 5E8)
        response = requests.get(
            GEOCODER_CA_URL,
            params={"postal": postal_code.replace(" ", ""), "json": 1},  # "J3Y 5E8" → "J3Y5E8"
            headers={"User-Agent": "EasyGrocery-student-project"},       # say who we are
            timeout=20,
        )
        if response.status_code == 429:
            raise RuntimeError("The postal code service (geocoder.ca) is busy. Wait a few seconds and try again.")
        response.raise_for_status()  # exception if the server answers with another error
        answer = response.json()
        if "error" in answer or not answer.get("latt"):
            raise ValueError(f"Postal code '{postal_code}' was not found on the map.")
        return float(answer["latt"]), float(answer["longt"])  # geocoder.ca writes latitude "latt", longitude "longt"

    elif LOCATION_PROVIDER == "nominatim":
        # Nominatim asks every app to say its name (their rules). Max 1 request per second.
        geolocator = Nominatim(user_agent="EasyGrocery-student-project")
        # country_codes="ca" → only search in Canada; timeout → stop waiting after 20 seconds
        location = geolocator.geocode(postal_code, country_codes="ca", timeout=20)

    else:
        # Any other value in LOCATION_PROVIDER is not built yet
        raise ValueError(f"LOCATION_PROVIDER '{LOCATION_PROVIDER}' is not supported yet. Use 'geonames', 'geocoder_ca' or 'nominatim'.")

    # If the service found nothing, it gives back None → stop with a clear message
    if location is None:
        raise ValueError(f"Postal code '{postal_code}' was not found on the map.")

    return location.latitude, location.longitude


# =====================================================================
# Step 3 — Find nearby stores
# =====================================================================

# How to recognize each chain in OpenStreetMap: word to look for → chain name used by épiceries.ca
CHAIN_KEYWORDS = {
    "maxi": "maxi",
    "iga": "iga",
    "super c": "superc",
    "metro": "metro",
    "provigo": "provigo",
    "walmart": "walmart",
}


def detect_chain(tags):
    """Return the chain of a store (e.g. "metro"), or None if it is not one of our 6 chains."""
    # OpenStreetMap often has a "brand" tag (e.g. "Super C"). If not, we use the "name".
    text = tags.get("brand") or tags.get("name") or ""
    # Small letters, and spaces around, so " metro " only matches the whole word
    # (e.g. "Supermarché Metro Mont-Royal" → yes, "Metropolitain" → no)
    text = " " + text.lower().replace("-", " ") + " "
    for keyword, chain in CHAIN_KEYWORDS.items():
        if " " + keyword + " " in text:
            return chain
    return None


def address_from_position(latitude, longitude):
    """Return the nearest street address of a position, e.g. "7900 Boulevard Cousineau, Longueuil".

    Why: many stores in OpenStreetMap have a position but no address. Nominatim
    (OpenStreetMap, free, max 1 request per second) finds the closest address.
    It is approximate (the nearest address to the store's point). None if nothing found.
    """
    geolocator = Nominatim(user_agent="EasyGrocery-student-project")
    location = geolocator.reverse((latitude, longitude), language="fr", zoom=18, timeout=20)
    if location is None:
        return None
    parts = location.raw.get("address", {})
    street = f"{parts.get('house_number', '')} {parts.get('road', '')}".strip()
    city = parts.get("city") or parts.get("town") or parts.get("village") or ""
    return ", ".join(text for text in [street, city] if text) or None


def stores_file_date():
    """Return the date of the stores file, e.g. "2026-10-22" (or None if there is no file)."""
    if not os.path.exists(STORES_FILE):
        return None
    with open(STORES_FILE, encoding="utf-8") as file:
        return json.load(file)["updated"]


def find_nearby_stores(latitude, longitude, radius_km):
    """Return the closest store of each chain within radius_km, sorted by distance."""

    if STORES_PROVIDER == "file":
        # The stores come from our file data/stores_QC.json (made by update_stores.py):
        # no internet, never "busy". We only measure the distance to each store.
        if not os.path.exists(STORES_FILE):
            raise RuntimeError(f"The stores file {STORES_FILE} is missing. Run:  py update_stores.py")
        with open(STORES_FILE, encoding="utf-8") as file:
            all_stores = json.load(file)["stores"]

        closest = {}  # chain → store (dictionary)
        for store in all_stores:
            distance_km = geodesic((latitude, longitude), (store["latitude"], store["longitude"])).km
            if distance_km > radius_km:
                continue  # too far
            # Keep this store only if it is the first one of its chain, or closer than the one we have
            if store["chain"] not in closest or distance_km < closest[store["chain"]]["distance_km"]:
                closest[store["chain"]] = {**store, "distance_km": round(distance_km, 2)}

        if not closest:
            raise ValueError(f"No Maxi, IGA, Super C, Metro, Provigo or Walmart within {radius_km} km.")
        return sorted(closest.values(), key=lambda store: store["distance_km"])

    # Otherwise (STORES_PROVIDER = "overpass"): ask OpenStreetMap on the internet, as before
    if LOCATION_PROVIDER not in ("geonames", "geocoder_ca", "nominatim"):
        raise ValueError(f"LOCATION_PROVIDER '{LOCATION_PROVIDER}' is not supported yet. Use 'geonames', 'geocoder_ca' or 'nominatim'.")

    # 1. Ask Overpass for all supermarkets / big stores within the radius (in meters)
    radius_m = int(radius_km * 1000)
    query = f"""
    [out:json][timeout:30];
    nwr(around:{radius_m},{latitude},{longitude})["shop"~"^(supermarket|department_store)$"];
    out center tags;
    """
    response = requests.post(
        OVERPASS_URL,
        data={"data": query},
        headers={"User-Agent": "EasyGrocery-student-project"},  # say who we are
        timeout=60,  # Overpass can be slow: wait up to 60 seconds
    )
    # Overpass is a free, shared server: sometimes it is busy (errors 429, 502, 504…)
    if response.status_code != 200:
        raise RuntimeError(
            f"The Overpass map service did not answer (error {response.status_code}). "
            "It is a free shared server: wait 1 minute and run the cell again."
        )
    places = response.json()["elements"]

    # 2. Keep only our 6 chains, and only the closest store of each chain
    closest = {}  # chain → store (dictionary)
    for place in places:
        tags = place.get("tags", {})
        chain = detect_chain(tags)
        if chain is None:
            continue  # not one of our chains (e.g. "Marché Adonis") → skip it

        # A store can be a point ("node", has lat/lon) or a building ("way", has a "center")
        if "lat" in place:
            store_lat, store_lon = place["lat"], place["lon"]
        else:
            store_lat, store_lon = place["center"]["lat"], place["center"]["lon"]

        distance_km = geodesic((latitude, longitude), (store_lat, store_lon)).km

        # Address, if OpenStreetMap has it (some stores have none)
        number = tags.get("addr:housenumber", "")
        street = tags.get("addr:street", "")
        address = f"{number} {street}".strip() or "address not available"

        store = {
            "chain": chain,
            "name": tags.get("name", chain),
            "address": address,
            "latitude": store_lat,
            "longitude": store_lon,
            "distance_km": round(distance_km, 2),
        }

        # Keep this store only if it is the first one of its chain, or closer than the one we have
        if chain not in closest or distance_km < closest[chain]["distance_km"]:
            closest[chain] = store

    # 3. No store of our chains in the radius → stop here (before asking the user anything)
    if not closest:
        raise ValueError(f"No Maxi, IGA, Super C, Metro, Provigo or Walmart within {radius_km} km.")

    # Sort the stores from the closest to the farthest
    return sorted(closest.values(), key=lambda store: store["distance_km"])


# =====================================================================
# Step 4 — Understand the grocery list (Gemini)
# =====================================================================

# The answer MUST have this shape: {"items": ["épinards", "tomates"]}
class GroceryItems(BaseModel):
    items: list[str]


# The instructions we give to the AI (same for every user)
UNDERSTAND_LIST_INSTRUCTIONS = """You help a grocery price comparison app in Québec.
The user gives a grocery list, in any language, possibly as free text.
Return one short French search word (or 2-3 words) for each product, as used by
Québec grocery stores, in lowercase, usually plural (e.g. "tomates", "épinards", "lait").
Rules:
- Only the products the user asked for. Never add a product.
- Remove quantities, sizes and brands (e.g. "2 kg of tomatoes" → "tomates").
- Keep useful details that change the product (e.g. "lait 2%", "pain tranché").
- If the text contains no grocery product, return an empty list."""


def understand_list(grocery_list):
    """Return a list of French search words, e.g. ["épinards", "tomates"]."""

    # The answer comes back as a GroceryItems object (ask_ai stops if it is not valid)
    answer = ask_ai("understand", UNDERSTAND_LIST_INSTRUCTIONS, grocery_list, GroceryItems)

    items = answer.items
    if not items:
        raise ValueError(f"No grocery product found in: '{grocery_list}'")
    return items


# =====================================================================
# Step 5 — Search products in épiceries.ca
# =====================================================================

def spelling_variants(search_word):
    """Return the different spellings stores use, e.g. "œufs" → {"œufs", "oeufs"}."""
    # épiceries.ca searches the exact letters: Maxi writes "œufs", IGA writes "oeufs".
    return {search_word, search_word.replace("œ", "oe"), search_word.replace("oe", "œ")}


def search_one_page(word, chain, offset):
    """Ask épiceries.ca for one page (max 100 products) of results."""
    response = requests.get(
        API_BASE_URL,
        params={"endpoint": "search", "q": word, "store": chain, "limit": 100, "offset": offset},
        headers={"User-Agent": "EasyGrocery-student-project"},  # say who we are
        timeout=20,  # stop waiting after 20 seconds
    )
    response.raise_for_status()  # exception if the server answers with an error (e.g. 500)
    answer = response.json()
    if not answer["ok"]:
        # The API said "ok": false → stop with its own message
        raise RuntimeError(f"épiceries.ca error for '{word}' at {chain}: {answer['error']['message']}")
    time.sleep(0.5)  # épiceries.ca rule: only a few requests per second
    return answer["data"]  # contains "results" (the products) and "hasMore" (more pages?)


def search_products(search_word, chains):
    """Return all the products found for one word in the given chains (list of dictionaries)."""
    products = {}  # product id → product (a dictionary avoids keeping the same product twice)

    for chain in chains:
        for word in spelling_variants(search_word):
            offset = 0  # where the page starts: 0, then 100, then 200
            while offset < MAX_RESULTS_PER_SEARCH:
                page = search_one_page(word, chain, offset)
                for product in page["results"]:
                    products[product["id"]] = product
                if not page["hasMore"]:
                    break      # no more pages → next spelling / next chain
                offset += 100  # go to the next page

    return list(products.values())


# =====================================================================
# Step 6 — Clarify the items (the AI part: list the kinds of each product)
# =====================================================================

# The AI answer MUST have this shape: {"kinds": ["Tomates rouges", "Tomates Roma", ...]}
class ProductKinds(BaseModel):
    kinds: list[str]


GROUP_VARIANTS_INSTRUCTIONS = """You help a grocery price comparison app in Québec.
You receive a search word and the names of the products that a search returned in several stores.
Many results are NOT the product itself (e.g. for "tomates": soups, sauces, juices,
dishes that contain tomatoes). Ignore them.
List the different KINDS of the product itself that a shopper could mean,
as short French labels (e.g. for "tomates": "Tomates rouges", "Tomates Roma",
"Tomates cerises", "Tomates en conserve").
Rules:
- Only kinds that really appear in the product list.
- Between 1 and 6 kinds. If a plain, regular kind exists (e.g. "Tomates rouges", "Gros œufs blancs"), put it first.
- Sizes and brands do NOT make a new kind. Merge kinds that are almost the same.
- If the product itself does not appear at all, return an empty list."""


def group_variants(search_word, products):
    """Ask the AI for the different kinds of one product, e.g. ["Tomates Roma", "Tomates cerises"]."""
    # One line per different product: "name | size" (the AI does not need prices)
    product_lines = sorted({f"{p['name']} | {p['size']}" for p in products})
    question = f"Search word: {search_word}\nProducts:\n" + "\n".join(product_lines)

    answer = ask_ai("kinds", GROUP_VARIANTS_INSTRUCTIONS, question, ProductKinds)
    return answer.kinds[:6]  # keep max 6 kinds (we have 6 letters: a to f)


# =====================================================================
# Step 7 — Pick the matching product in each chain
# =====================================================================

# The AI answer MUST have this shape: {"ids": ["YqVcdturk61T", ...]}
class MatchingIds(BaseModel):
    ids: list[str]


MATCH_PRODUCTS_INSTRUCTIONS = """You help a grocery price comparison app in Québec.
You receive the kind of product a shopper wants and a list of products from several stores
(id | name | size | chain).
Return the ids of ALL the products that are exactly this kind, in any chain, any brand, any size.
Do NOT include:
- other kinds (e.g. for "Épinards frais": not frozen, not baby spinach, not organic, unless the wanted kind says so);
- dishes, sauces, soups, juices or snacks that only contain the product.
Only use ids from the list."""


def find_matching_products(chosen_kind, products, other_kinds=()):
    """Ask the AI which products are the chosen kind. Return those products (list).

    other_kinds = the other kinds proposed in Step 6 (e.g. "Jeunes épinards"): we tell
    the AI they are NOT wanted. Tests on 2026-10-21 showed small models mixed them up.
    """
    product_lines = "\n".join(f"{p['id']} | {p['name']} | {p['size']} | {p['store']}" for p in products)
    question = f"Wanted kind: {chosen_kind}\n"
    not_wanted = [kind for kind in other_kinds if kind != chosen_kind]
    if not_wanted:
        question += f"NOT these other kinds: {', '.join(not_wanted)}\n"
    question += f"Products (id | name | size | chain):\n{product_lines}"

    answer = ask_ai("match", MATCH_PRODUCTS_INSTRUCTIONS, question, MatchingIds)

    # Keep only ids that really exist in our list (the AI could invent one)
    products_by_id = {p["id"]: p for p in products}
    return [products_by_id[i] for i in answer.ids if i in products_by_id]


def read_unit_price(product):
    """Return (unit price, unit) from épiceries.ca, e.g. (0.44, "100g"), or (None, None) if missing."""
    # "raw" looks like "0.44/100g" or "2.49/unité" and uses the CURRENT price (sales included)
    unit_price = product.get("unitPrice") or {}
    raw = unit_price.get("raw") or ""
    if "/" not in raw:
        return None, None
    value_text, unit = raw.split("/", 1)  # "0.44/100g" → "0.44" and "100g"
    return float(value_text), unit


def pick_matching_products(user_choices, search_results, chains, kinds_per_word=None):
    """Return the price table: {search word: {chain: best product or None}}.

    kinds_per_word = the kinds proposed in Step 6, to tell the AI which ones are NOT wanted.
    """
    price_table = {}

    for search_word, chosen_kind in user_choices.items():
        other_kinds = (kinds_per_word or {}).get(search_word, [])
        matching = find_matching_products(chosen_kind, search_results[search_word], other_kinds)
        if not matching:
            raise ValueError(f"No product '{chosen_kind}' found in the nearby stores.")

        # We can only compare prices in the SAME unit (100 g with 100 g, not 100 g with "unité").
        # We use the unit that most matching products have.
        units = [read_unit_price(p)[1] for p in matching if read_unit_price(p)[1] is not None]
        if not units:
            raise ValueError(f"No unit price available for '{chosen_kind}'.")
        comparison_unit = max(set(units), key=units.count)  # the most frequent unit, e.g. "100g"

        price_table[search_word] = {}
        for chain in chains:
            # Products of this chain, in the comparison unit
            candidates = [p for p in matching if p["store"] == chain and read_unit_price(p)[1] == comparison_unit]
            if not candidates:
                price_table[search_word][chain] = None  # missing in this chain
                continue
            # Best value = lowest unit price
            best = min(candidates, key=lambda p: read_unit_price(p)[0])
            value, unit = read_unit_price(best)
            price_table[search_word][chain] = {
                "kind": chosen_kind,
                "name": best["name"],
                "size": best["size"],
                "price": best["price"],    # what you pay for the package
                "unit_price": value,       # what we compare, e.g. 0.44
                "unit": unit,              # e.g. "100g"
                "link": best["link"],
            }

    return price_table


# =====================================================================
# Step 8 — Calculate the 3 shopping options (plain math, no AI)
# =====================================================================

# To compare fairly, each product counts as the SAME quantity in every store:
# price per 100 g × 10 = price for 1 kg ; per 100 ml × 10 = 1 L ; otherwise 1 unit.
REFERENCE_QUANTITY = {"100g": (10, "1 kg"), "100ml": (10, "1 L")}


def reference_cost(product):
    """Cost of the reference quantity of a product, e.g. $0.55/100g → $5.50 for 1 kg."""
    multiplier, label = REFERENCE_QUANTITY.get(product["unit"], (1, "1 " + product["unit"]))
    return product["unit_price"] * multiplier


def best_option(price_table, max_stores, store_distances):
    """Return the cheapest way to buy the list with at most max_stores stores (or None)."""

    # Products found in at least one store (the others are "missing" everywhere)
    available = [word for word, row in price_table.items() if any(p is not None for p in row.values())]
    missing = [word for word in price_table if word not in available]
    chains = list(store_distances)  # the nearby chains

    best = None
    for number_of_stores in range(1, max_stores + 1):
        for group in combinations(chains, number_of_stores):
            # In this group of stores, buy each product where it is cheapest
            items = {}  # word → (chain, product)
            for word in available:
                offers = [(chain, price_table[word][chain]) for chain in group if price_table[word][chain] is not None]
                if not offers:
                    break  # this group cannot buy this product → try another group
                items[word] = min(offers, key=lambda offer: reference_cost(offer[1]))
            else:
                # ("else" of a for loop = we did NOT break → the group can buy every available product)
                stores = sorted({chain for chain, product in items.values()})  # stores really used
                option = {
                    "stores": stores,
                    "items": items,
                    "total": round(sum(reference_cost(p) for chain, p in items.values()), 2),
                    "package_total": round(sum(p["price"] for chain, p in items.values()), 2),
                    "distance_km": round(sum(store_distances[chain] for chain in stores), 2),
                    "missing": missing,
                }
                # Keep it if it is cheaper; if same price → fewer stores; then → closer
                key = (option["total"], len(option["stores"]), option["distance_km"])
                if best is None or key < (best["total"], len(best["stores"]), best["distance_km"]):
                    best = option
    return best


def calculate_options(price_table, store_distances):
    """Return the 3 options A, B, C (an option is None if it is not possible)."""
    if all(all(p is None for p in row.values()) for row in price_table.values()):
        raise ValueError("None of the products was found in the nearby stores.")
    return {
        "A": best_option(price_table, 1, store_distances),           # best single store
        "B": best_option(price_table, MAX_STORES, store_distances),  # cheapest possible
        "C": best_option(price_table, 2, store_distances),           # balanced: up to 2 stores (Q3)
    }


def rank_single_stores(price_table, store_distances):
    """Trajet unique: what the list costs in each nearby store, best store first.

    Each store is returned in the same shape as an option (so the list and the map work the same).
    "missing_here" = products sold elsewhere but not in this store; those stores come last.
    """
    available = [word for word, row in price_table.items() if any(p is not None for p in row.values())]
    ranking = []
    for chain in store_distances:
        items = {word: (chain, price_table[word][chain]) for word in available
                 if price_table[word].get(chain) is not None}
        if not items:
            continue  # this store has none of the products
        ranking.append({
            "stores": [chain],
            "items": items,
            "total": round(sum(reference_cost(p) for c, p in items.values()), 2),
            "package_total": round(sum(p["price"] for c, p in items.values()), 2),
            "distance_km": store_distances[chain],
            "missing": [word for word in price_table if word not in items],
            "missing_here": [word for word in available if word not in items],
        })
    # Complete stores first: cheaper, then closer. Stores with missing products come last:
    # their total is for fewer products (not comparable), so → fewest missing, then closer.
    ranking.sort(key=lambda option: (len(option["missing_here"]),
                                     0 if option["missing_here"] else option["total"],
                                     option["distance_km"]))
    return ranking


def store_names(option):
    """Return the stores of an option as text, e.g. "IGA + Provigo"."""
    return " + ".join(CHAIN_NAMES[chain] for chain in option["stores"])


# =====================================================================
# Step 10 — Map
# =====================================================================

def show_map(latitude, longitude, option, nearby_stores):
    """Return an interactive map with the user (red) and the stores to visit (green)."""
    stores_by_chain = {store["chain"]: store for store in nearby_stores}

    # Map centered on the user
    shopping_map = folium.Map(location=[latitude, longitude], zoom_start=14)

    # Red pin = the user
    folium.Marker(
        [latitude, longitude],
        popup="You are here",
        icon=folium.Icon(color="red", icon="home"),
    ).add_to(shopping_map)

    # Green pin = each store of the chosen option (click it to see name, address, distance)
    for chain in option["stores"]:
        store = stores_by_chain[chain]
        folium.Marker(
            [store["latitude"], store["longitude"]],
            # html.escape: the address comes from OpenStreetMap, we show it as plain text (safety)
            popup=f"{CHAIN_NAMES[chain]}<br>{html.escape(store['address'])}<br>{store['distance_km']} km",
            tooltip=CHAIN_NAMES[chain],
            icon=folium.Icon(color="green", icon="shopping-cart"),
        ).add_to(shopping_map)

    # Zoom so that every pin is visible
    points = [[latitude, longitude]] + [[stores_by_chain[c]["latitude"], stores_by_chain[c]["longitude"]] for c in option["stores"]]
    shopping_map.fit_bounds(points, padding=(30, 30))

    shopping_map.save(MAP_FILE)  # also save it as a web page
    return shopping_map


# =====================================================================
# Step 11 — Friendly explanation (Gemini)
# =====================================================================

EXPLAIN_INSTRUCTIONS = """You write for a grocery price comparison app in Québec.
You receive the option the shopper chose and the numbers already calculated by the app.
Write 2 or 3 short, friendly sentences in English explaining the choice
(which stores, what to buy where, how much it saves compared to one store, distance).
Rules:
- Use ONLY the numbers given. Do not calculate, round differently or invent any number.
- Plain text, no lists, no markdown."""


def explain_result(chosen_letter, options, language="English"):
    """Return a short friendly text about the chosen option (language: "English" or "French")."""
    option = options[chosen_letter]

    # Everything the AI needs, as simple text (all numbers come from Step 8)
    # "U" = "trajet unique": the shopper chose one store from the ranking (not an option A/B/C)
    chosen_name = "one single store, chosen by the shopper" if chosen_letter == "U" else chosen_letter
    facts = [f"Chosen option: {chosen_name}, stores: {store_names(option)}, "
             f"total distance {option['distance_km']} km."]
    for search_word, (chain, product) in option["items"].items():
        facts.append(f"- {product['kind']} at {CHAIN_NAMES[chain]}: {product['name']}, "
                     f"${product['price']:.2f} (${product['unit_price']:.2f}/{product['unit']})")
    facts.append(f"Same-quantity total: ${option['total']:.2f}. Packages total: ${option['package_total']:.2f}.")
    missing_here = option.get("missing_here", [])  # only "U": products this store does not sell
    if missing_here:
        # Its total is for fewer products: a "saving" compared with a complete store would be false
        facts.append(f"This store does not sell: {', '.join(missing_here)} (other nearby stores do). "
                     "Its total is for fewer products, so do not compare its price with other stores.")
    elif options["A"] is not None and option["stores"] == options["A"]["stores"]:
        facts.append("This is the best single store.")  # same stores as option A: nothing to compare
    elif options["A"] is not None and chosen_letter != "A":
        saving = options["A"]["total"] - option["total"]
        facts.append(f"Best single store ({store_names(options['A'])}) same-quantity total: "
                     f"${options['A']['total']:.2f}.")
        if saving > 0:
            facts.append(f"Saving: ${saving:.2f}.")
        elif saving < 0:  # possible with "U": the shopper may prefer a store that is not the cheapest
            facts.append(f"This store costs ${-saving:.2f} more than the best single store.")
        else:
            facts.append("Same total as the best single store.")
    not_found = [word for word in option["missing"] if word not in missing_here]
    if not_found:
        facts.append(f"Not found in any nearby store: {', '.join(not_found)}.")

    # Same instructions, in the language asked (the website uses French); plain text answer
    text = ask_ai("explain", EXPLAIN_INSTRUCTIONS.replace("English", language), "\n".join(facts))
    return text.strip()
