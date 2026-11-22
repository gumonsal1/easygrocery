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
#     are not here: the website shows them with its own screens;
#   - 2026-10-29 (precision + speed): Step 4 separates the product from the shopper's details
#     (e.g. "biologique"); Step 5 searches once in all chains; Step 7 takes the LATEST price of each
#     chain from épiceries.ca's product detail; AI calls run at the same time; answers are
#     remembered 24 h (see remembered()).
#   - 2026-10-30: IGA links fixed (épiceries.ca writes "3.25" where iga.ca needs "3%2E25", see
#     store_link()); screen 4 warns when a price was read more than OLD_PRICE_WARNING_DAYS ago.
#     Each best product also has "others": OTHER_CHOICES other products of the same kind in the
#     same chain, shown on screen 4 in case the best one is missing in the store.
#   - 2026-10-31: a word with MAX_RESULTS_PER_SEARCH results (e.g. "lait") was cut, and the plain
#     milk of Maxi and Metro was not in the first 600. Step 7 now searches again with the words of
#     the chosen kind (e.g. "lait 2 %"), see search_chosen_kind(). Same day, after a live test that
#     offered "Lait de vache": Step 4 also picks the épiceries.ca category of each product, and
#     Step 5 searches a cut word in that category (see search_all_items); Step 6 names the kinds
#     like the stores do ("Lait 2 %", not "Lait de vache"). Step 5 also returns the cut words, so
#     that Step 7 still searches them again (some products have no category).
#   - 2026-11-01: Walmart had no eggs and no potatoes in Gustavo's test (G6V 4Z3). Walmart's eggs
#     have no unit price on épiceries.ca: we divide the price by the number of eggs written on the
#     package (see read_unit_price), and screen 4 shows that number when the size is missing
#     ("30un", not "vendu au poids"). Step 7 also takes a kind under another store name ("Pommes de
#     terre tout usage" for "Pommes de terre blanches"), but no canned version of a fresh product;
#     a tie between 2 units no longer changes at random.
#   - 2026-11-01 (quantities): Gustavo's test "24 boîtes de conserve de tomates, 50kg de riz, 12L d'eau"
#     compared 1 kg / 1 L / 1 unit of each product and forgot "de conserve". Step 4 now also reads
#     the quantity (50 "kg") and keeps "en conserve" as a detail; Step 8 compares the quantity asked
#     and counts the packages to buy (7 bags of 8 kg), see apply_quantities(). Without a quantity,
#     nothing changes.
#   - 2026-11-02: in a list of 584 rices, the AI skipped all of IGA's ("Compliments Riz long graines
#     blanches 2 kg") and IGA looked "sans riz". Step 7 now gives a second chance to a nearby chain
#     with no product of a kind: the AI looks again at the products of this chain only. There, it
#     also took precooked rice ("précuit"): kept only if the AI picked some in the other stores.
#   - 2026-11-02 (G1V 2M2): épiceries.ca wrote the unit price of Walmart's "Pâtes spaghetti great value"
#     in cents with a broken "¢" ("49.0Â¢/100g") and the search stopped with an error. Unit prices in
#     cents are now read (49¢ → 0,49 $), a text that is not a number is ignored, and a chain's price
#     of 0 $ ("0.00/100g", the same spaghetti in the detail) is not compared.
#   - 2026-11-10 (H3Z 2Y5): Maxi's eggs had no other choice on screen 4, because Step 7 checked only
#     the cheapest product of each chain. It now checks the 3 cheapest of each chain (see products_to_check).
#   - 2026-11-10 (J4K 1N1): with "Great Value beurre de peanut, Selection fromage cheddar, Sans Nom jus
#     d'orange", the brands were removed without a word (on purpose: we compare equivalent products of
#     all brands). Step 4 now also returns the brand written in the list, and screen 2 tells the
#     shopper that brands are not taken into account.
#   - 2026-11-11 (G5B 1A1): for "2 poulets entiers", screen 2 said "Nous n'avons pas trouvé exactement
#     « poulets entiers »" although the kind "Poulet entier" was found: the detail "entiers" (plural) was
#     compared letter by letter. says_details() now ignores a final plural "s" or "x".
#   - 2026-11-11 (J3Y 5E8): "rib steak" stopped with "aucun produit « steak de côtes »": the AI wrote
#     "steak de côtes", épiceries.ca finds the exact letters only, and the stores write "Bifteck de côte".
#     Step 4 now also returns other names of each product, and Step 5 searches them when the first
#     search finds nothing (see search_all_items).
#   - 2026-11-11 (speed): épiceries.ca was most of the waiting time (24 to 32 requests on click 1, 43 to
#     81 on click 2, each followed by a pause of 0,5 s). Requests now START at least EPICERIES_PAUSE
#     (0,3 s) apart (see wait_for_turn). Checking 5 cheapest products instead of 10 in Step 7 was tried
#     and NOT kept: with the real AI, Walmart lost its rice in 1 of 3 lists (J7V 8P7).
#   - 2026-11-21: épiceries.ca has read no price since 2026-10-29 (IGA: 10-22). Counted from today, the limit
#     of MAX_PRICE_AGE_DAYS left IGA out from 11-21 and every chain from 11-28 (the site would compare nothing).
#     The 30 days are now counted from the newest price of the search (see is_old): the prices of October are
#     compared, Super C (last read in August) is still left out, and nothing changes when épiceries.ca reads again.

import html                             # to show texts from the internet safely on the map
import json                             # to read the stores file (data/stores_QC.json)
import math                             # to round up a number of packages (Step 8)
import os                               # to read the secret key (environment variable)
import re                               # to find patterns in texts, e.g. "2 %" or "biologique"
import threading                        # one open connection to épiceries.ca per thread (Step 5)
import time                             # to wait between requests (be polite with épiceries.ca)
import unicodedata                      # to compare words without accents ("écrémé" = "ecreme")
from concurrent.futures import ThreadPoolExecutor  # to ask several things at the same time
from itertools import combinations      # every group of N stores (Step 8)
from urllib.parse import unquote, urlparse  # to read the words of a store link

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
MAX_RESULTS_PER_SEARCH = 600                         # Step 5: max 6 pages of 100 per word ("tomates" = 543; "lait" ≈ 1 600: searched in its category)
EPICERIES_WORKERS = 2                                # requests to épiceries.ca at the same time (their rule: a few per second)
EPICERIES_PAUSE = 0.3                                # seconds between the starts of two requests to épiceries.ca (→ 4 per second at most)
CHECKED_PER_PRODUCT = 10                             # Step 7: we ask the latest prices of the 10 cheapest matching products
MAX_PRICE_AGE_DAYS = 30                              # Step 7: a price read 30 days before the newest one of the search is not compared (Super C: last read 2026-08-29)
OLD_PRICE_WARNING_DAYS = 7                           # screen 4: a price read longer ago gets a ⚠️ (sale ended? out of stock?)
OTHER_CHOICES = 2                                    # screen 4: other products of the same kind in the same store (if one is missing)
CACHE_HOURS = 24                                     # answers of épiceries.ca and of the AI are remembered 24 hours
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


# Part 0.4 — two small helpers: a memory of 24 hours, and doing several things at the same time

memory = {}  # key → (time saved, answer), filled by remembered()


def remembered(key, compute):
    """Return the answer saved for this key if it is younger than CACHE_HOURS; otherwise
    compute it (compute = a function without arguments), save it and return it.

    Why: épiceries.ca changes about once a week, and the same question gives the same AI answer.
    So the same search again (e.g. during a demo) takes a few seconds and costs no AI credit.
    The memory lives as long as the website runs (Streamlit Cloud restarts it now and then).
    """
    saved = memory.get(key)
    if saved is not None and time.time() - saved[0] < CACHE_HOURS * 3600:
        return saved[1]
    answer = compute()  # errors are not saved: the next try asks again
    if len(memory) >= 1000:
        memory.clear()  # keep the memory small (the free Streamlit server has little RAM)
    memory[key] = (time.time(), answer)
    return answer


def run_in_parallel(function, values, workers=6):
    """Return [function(value) for value in values], computed at the same time (same order).

    Why: each AI answer takes 2 to 6 seconds; asking for one product after the other
    was the slowest part of the website (2026-10-29: 18 s for 3 products in Step 7).
    """
    if not values:
        return []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(function, values))


def ask_ai(step, instructions, question, answer_shape=None):
    """Send fixed instructions + a question to the AI chosen for this step in AI_PROVIDER
    ("gemini", "groq" or "claude").

    step = "understand", "kinds", "match" or "explain".
    answer_shape = a BaseModel class (e.g. GroceryItems): the answer must have exactly
    this shape, and we get it back as that object. Without it, we get plain text.
    Why one function: Steps 4, 6, 7 and 11 do not need to know which AI answers.
    The same question asked again within CACHE_HOURS gets the saved answer (no new AI cost).
    """
    provider = AI_PROVIDER[step]
    key = ("AI", provider, instructions, question, answer_shape.__name__ if answer_shape else None)
    return remembered(key, lambda: ask_ai_now(step, provider, instructions, question, answer_shape))


def ask_ai_now(step, provider, instructions, question, answer_shape):
    """Really send the question to the AI (ask_ai first looks in the memory)."""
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

# The answer MUST have this shape:
# {"items": [{"search": "lait 2%", "details": ["biologique"], "category": 7, "quantity": 1, "unit": "l"},
#            {"search": "tomates", "details": [], "category": 1, "quantity": 0, "unit": ""}]}
class GroceryItem(BaseModel):
    search: str          # the product as stores write it, e.g. "lait 2%"
    details: list[str]   # the other wishes of the shopper, e.g. ["biologique"] (often empty)
    category: int        # the épiceries.ca category of the product, e.g. 7 (Lait); 0 = none fits
    quantity: float      # how much the shopper wants, e.g. 50 for "50kg de riz"; 0 = the list does not say
    unit: str            # the unit of that quantity: "kg", "g", "lb", "l", "ml" or "unité"; "" = not said
    brand: str           # the brand written in the list, e.g. "Great Value"; "" = none (2026-11-10)
    other_names: list[str]  # other names of the same product in stores, e.g. ["bifteck de côte"] (2026-11-11)


class GroceryItems(BaseModel):
    items: list[GroceryItem]


# The instructions we give to the AI (same for every user)
UNDERSTAND_LIST_INSTRUCTIONS = """You help a grocery price comparison app in Québec.
The user gives a grocery list, in any language, possibly as free text.
For each product, return:
- "search": the product in 1 to 3 short French words, as Québec grocery stores write it in their
  product names, in lowercase, usually plural (e.g. "tomates", "épinards", "lait 2%", "pain blanc");
- "details": the other wishes that change the product, in French as stores write them
  (e.g. ["biologique"], ["sans lactose"], ["poules en liberté"], ["en conserve"]), or an empty list;
- "category": the number of the épiceries.ca category of the product itself, from the list below
  (e.g. lait → 7 Lait, pain → 44 Pain, pommes de terre → 1 Légumes), or 0 if none fits;
- "quantity" and "unit": how much the user wants, if the list says it. "unit" is "kg", "g", "lb", "l",
  "ml", or "unité" for a number of packages, cans, bottles or pieces (e.g. "50kg de riz" → 50 and "kg",
  "12L d'eau" → 12 and "l", "24 boîtes de tomates" → 24 and "unité", "1 douzaine d'oeufs" → 12 and
  "unité"). No quantity → 0 and "".
- "brand": the brand the user wrote for this product, as written (e.g. "Great Value beurre de peanut"
  → "Great Value"), or "" if none. The app does not search brands: it only tells the user.
- "other_names": 2 or 3 OTHER names that Québec grocery stores write for the SAME product, in lowercase
  French, each 1 to 3 words, singular and plural forms included (e.g. "rib steak" → search "bifteck de côte",
  other_names ["steak de côte", "faux-filet", "biftecks de côte"]; "peanut butter" → search "beurre d'arachide",
  other_names ["beurre d'arachides", "beurre de peanut"]). Never a different product. The app searches
  them only when "search" finds nothing.
Rules:
- Only the products the user asked for. Never add a product.
- Remove quantities, sizes and brands from "search" and "details" (e.g. "2 kg of tomatoes" → "tomates",
  quantity 2, unit "kg"). But keep in "details" the words that change the product itself, such as
  "en conserve", "surgelé" or "séché" (e.g. "24 boîtes de conserve de tomates" → search "tomates",
  details ["en conserve"], quantity 24, unit "unité").
- Keep in "search" the words that name the product itself (e.g. "lait 2%", "pain tranché", "tomates cerises");
  put the other wishes in "details" (e.g. "organic 2% milk" → search "lait 2%", details ["biologique"]).
- If the text contains no grocery product, return an empty list.
Categories of épiceries.ca (number name):"""


def epiceries_categories():
    """The product categories of épiceries.ca, e.g. {7: "Lait", 44: "Pain"} (71 on 2026-10-31)."""
    return {category["id"]: category["name"] for category in ask_epiceries({"endpoint": "categories"})["categories"]}


def understand_list(grocery_list):
    """Return the products of the list, e.g.
    [{"label": "lait 2% biologique", "search": "lait 2%", "details": ["biologique"], "category": 7,
      "quantity": 1.0, "quantity_unit": "l", "brand": None}].

    label = what the shopper wants (shown on the screens, and the key of the results);
    search + details = what we look for. Why two parts: épiceries.ca finds the exact letters
    in that order, so "lait 2% biologique" finds nothing (test of 2026-10-29), but
    "lait 2%" and "lait bio" do (see search_words_of).
    category = the épiceries.ca category (None if the AI found none), used by Step 5 when a
    search has too many results (see search_all_items).
    quantity + quantity_unit = how much the list asks, e.g. 50.0 and "kg" (None and None if it does
    not say), used by Step 8 (see apply_quantities).
    brand = the brand written in the list, e.g. "Great Value" (None if none). Not searched (we compare
    equivalent products of all brands): screen 2 only says that brands are not taken into account.
    other_names = other names of the product in stores, e.g. ["bifteck de côte"], searched by Step 5
    only when "search" finds nothing (not in the example above).
    """
    categories = epiceries_categories()
    instructions = UNDERSTAND_LIST_INSTRUCTIONS + "\n" + "\n".join(
        f"{number} {name}" for number, name in sorted(categories.items()))

    # The answer comes back as a GroceryItems object (ask_ai stops if it is not valid)
    answer = ask_ai("understand", instructions, grocery_list, GroceryItems)

    items = {}  # label → item (a dictionary keeps the same product only once)
    for item in answer.items:
        search = item.search.strip()
        details = [detail.strip() for detail in item.details if detail.strip()]
        if search:
            label = " ".join([search] + details)  # e.g. "lait 2% biologique"
            category = item.category if item.category in categories else None  # 0 or unknown → None
            # A quantity we can read, e.g. 50 "kg" (0, a negative number or an unknown unit → none)
            unit = item.unit.strip().lower()
            asked = item.quantity > 0 and read_size(f"{item.quantity:g}{unit}") is not None
            items[label] = {"label": label, "search": search, "details": details, "category": category,
                            "quantity": item.quantity if asked else None, "quantity_unit": unit if asked else None,
                            "brand": item.brand.strip() or None,
                            "other_names": [name.strip().lower() for name in item.other_names
                                            if name.strip() and name.strip().lower() != search.lower()]}
    if not items:
        raise ValueError(f"No grocery product found in: '{grocery_list}'")
    return list(items.values())


# =====================================================================
# Step 5 — Search products in épiceries.ca
# =====================================================================

def plain(text):
    """Small letters without accents, to compare words: "Écrémé 2 %" → "ecreme 2%"."""
    text = (text or "").lower().replace("œ", "oe")
    text = re.sub(r"\s+%", "%", text)  # "2 %" → "2%"
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def is_organic(text):
    """True if a text says organic, e.g. "Lait 2% m.g. biologique", "Oeufs bio", brand "Organic Meadow"."""
    return re.search(r"\b(bio|biologiques?|organic)\b", plain(text)) is not None


def is_precooked(text):
    """True if a text says precooked or instant, e.g. "Riz précuit blanc", "Riz instantané", "Riz instant"."""
    return re.search(r"\b(pre-?cuit|instantane|instant)e?s?\b", plain(text)) is not None


def link_words(link):
    """The words of a store link, e.g. ".../produits/natrel-lait-2---partiellement-écrémé-biologique-2-l"
    → "natrel lait 2 partiellement écrémé biologique 2 l".

    Why: some names hide details that the link shows (2026-10-29: an organic Natrel milk is
    called only "Lait 2% m.g.", but the links of all 6 chains say "biologique").
    """
    parts = [unquote(part) for part in urlparse(link or "").path.split("/")]
    # The product part is the last one with words joined by "-" (the others are codes like "20138158_EA")
    words = [part for part in parts if "-" in part and any(c.isalpha() for c in part)]
    return " ".join(words[-1].replace("-", " ").lower().split()) if words else ""


def product_text(product):
    """Name + brand + link words of a product: everything that can say what it really is."""
    return f"{product['name']} {product['brand'] or ''} {link_words(product['link'])}"


def spelling_variants(search_word):
    """Return the different spellings stores use, e.g. "œufs" → {"œufs", "oeufs"},
    "lait 2%" → {"lait 2%", "lait 2 %"}."""
    # épiceries.ca searches the exact letters: Maxi writes "œufs", IGA writes "oeufs";
    # some stores write "2%", others "2 %" (2026-10-29: "lait 2%" = 9 products, with "lait 2 %" = 31).
    variants = set()
    for word in {search_word, search_word.replace("œ", "oe"), search_word.replace("oe", "œ")}:
        variants.add(re.sub(r"(\d)\s*%", r"\1%", word))   # "2 %" → "2%"
        variants.add(re.sub(r"(\d)\s*%", r"\1 %", word))  # "2%" → "2 %"
    return variants


def search_words_of(item):
    """All the words to search for one product, e.g. {"search": "lait 2%", "details": ["biologique"]}
    → ["lait 2 %", "lait 2%", "lait bio"].

    Why "lait bio": épiceries.ca finds the exact letters in that order, so "lait 2% biologique"
    finds nothing; the products are called "Lait biologique 2%"… (test of 2026-10-29).
    "lait bio" also finds "lait biologique".
    """
    words = spelling_variants(item["search"])
    noun = item["search"].split()[0]  # "lait 2%" → "lait"
    for detail in item["details"]:
        short = "bio" if is_organic(detail) else detail.lower()
        words |= spelling_variants(f"{noun} {short}")
    return sorted(words)


connections = threading.local()  # one open connection to épiceries.ca per thread
request_turn = threading.Lock()  # one thread at a time looks at the clock below
last_request = [0.0]             # when the last request to épiceries.ca started


def wait_for_turn():
    """Wait until EPICERIES_PAUSE seconds have passed since the last request to épiceries.ca started.

    Why (2026-11-11): we used to sleep 0,5 s AFTER each request. That was slow (the pause was more than
    half of the waiting time) and still let 6 requests go in the same second when épiceries.ca answered
    fast. Now the starts are spaced, whatever the speed of the answers.
    """
    with request_turn:
        wait = last_request[0] + EPICERIES_PAUSE - time.time()
        if wait > 0:
            time.sleep(wait)
        last_request[0] = time.time()


def ask_epiceries(params):
    """Send one request to épiceries.ca and return its "data" (remembered CACHE_HOURS).

    Why a Session: opening a new connection took about 1 second on our Windows computer
    (measured 2026-10-29); the Session keeps it open for the next requests.
    """
    def request():
        if not hasattr(connections, "session"):
            connections.session = requests.Session()
            connections.session.headers["User-Agent"] = "EasyGrocery-student-project"  # say who we are
        wait_for_turn()  # épiceries.ca rule: only a few requests per second
        response = connections.session.get(API_BASE_URL, params=params, timeout=20)
        response.raise_for_status()  # exception if the server answers with an error (e.g. 500)
        answer = response.json()
        if not answer["ok"]:
            # The API said "ok": false → stop with its own message
            raise RuntimeError(f"épiceries.ca error ({params}): {answer['error']['message']}")
        return answer["data"]

    return remembered(("épiceries.ca", tuple(sorted(params.items()))), request)


def search_one_page(word, offset, category=None):
    """Ask épiceries.ca for one page (max 100 products) of results, in all the chains
    (only in one category if given, e.g. 7 = Lait)."""
    # No "store" filter: with it, each product only comes back in its cheapest chain, so the
    # 6 searches (one per chain) gave the same products as this single one (tests of 2026-10-29).
    params = {"endpoint": "search", "q": word, "limit": 100, "offset": offset}
    if category:
        params["category"] = category
    return ask_epiceries(params)


def search_word(word, category=None):
    """Return all the products found for one word (list of dictionaries), only in one category if given."""
    products = []
    offset = 0  # where the page starts: 0, then 100, then 200…
    while offset < MAX_RESULTS_PER_SEARCH:
        page = search_one_page(word, offset, category)  # contains "results" (the products) and "hasMore" (more pages?)
        products += page["results"]
        if not page["hasMore"]:
            break      # no more pages
        offset += 100  # go to the next page
    return products


def search_all_items(items):
    """Step 5 for the whole list. Return ({label: products found}, [labels whose search was cut]).
    2 words are searched at a time.

    A word with MAX_RESULTS_PER_SEARCH results was cut. épiceries.ca sorts by date of update, not
    by relevance, so the first 600 of "lait" (1 607) were soaps, chocolates and coconut milk, and
    Step 6 offered "Lait de vache, Lait de poule…" (live test of 2026-10-31). Such a word is searched
    again in the product's category (Step 4): "lait" in "Lait" = 261 results, with 64 of the 77
    regular milks. We keep those + the products without a category (e.g. some Walmart milks).
    The products without a category after the first 600 are still missing (e.g. IGA's "Lait 2 %"
    4 L at 8,16 $, also sold by Metro): Step 7 searches the cut labels again with the chosen kind.

    A product with NO result is searched again with its other names (Step 4), because épiceries.ca
    finds the exact letters only: "steak de côtes" = 0 result, "bifteck de côte" = 11 (2026-11-11).
    """
    pairs = [(item, word) for item in items for word in search_words_of(item)]
    found = run_in_parallel(lambda pair: search_word(pair[1]), pairs, EPICERIES_WORKERS)
    cut = [n for n, products in enumerate(found) if len(products) >= MAX_RESULTS_PER_SEARCH]
    cut_labels = sorted({pairs[n][0]["label"] for n in cut})

    with_category = [n for n in cut if pairs[n][0].get("category")]
    if with_category:
        in_category = run_in_parallel(lambda n: search_word(pairs[n][1], pairs[n][0]["category"]), with_category,
                                      EPICERIES_WORKERS)
        categories = epiceries_categories()
        for n, products in zip(with_category, in_category):
            if products:  # nothing in this category (wrong category?) → keep the normal search
                found[n] = products + [p for p in found[n] if p.get("category") not in categories]

    results = {item["label"]: {} for item in items}  # label → {product id → product} (each product once)
    for (item, word), products in zip(pairs, found):
        for product in products:
            results[item["label"]][product["id"]] = product

    # Nothing found for a product → its other names (all at the same time)
    other_pairs = [(item, name) for item in items if not results[item["label"]]
                   for name in item.get("other_names") or []]
    for (item, name), products in zip(other_pairs, run_in_parallel(lambda pair: search_word(pair[1]), other_pairs,
                                                                   EPICERIES_WORKERS)):
        for product in products:
            results[item["label"]][product["id"]] = product
    return {label: list(products.values()) for label, products in results.items()}, cut_labels


# =====================================================================
# Step 6 — Clarify the items (the AI part: list the kinds of each product)
# =====================================================================

# The AI answer MUST have this shape: {"kinds": ["Tomates rouges", "Tomates Roma", ...]}
class ProductKinds(BaseModel):
    kinds: list[str]


GROUP_VARIANTS_INSTRUCTIONS = """You help a grocery price comparison app in Québec.
You receive a search word, the details the shopper asked for (or "none"), and the products that
a search returned in several stores (name | brand | size | words of the store link).
Many results are NOT the product itself (e.g. for "tomates": soups, sauces, juices,
dishes that contain tomatoes). Ignore them.
List the different KINDS of the product itself that a shopper could mean,
as short French labels (e.g. for "tomates": "Tomates rouges", "Tomates Roma",
"Tomates cerises", "Tomates en conserve").
Rules:
- Only kinds that really appear in the product list.
- Between 1 and 6 kinds.
- Details "none": put the plain, regular kind first (e.g. "Tomates rouges", "Gros œufs blancs", "Lait 2 %"),
  never a special version (organic, lactose-free…) first.
- Details given (e.g. "biologique"): if such products appear, include that kind with these words
  in its label (e.g. "Lait 2 % biologique") and put it first.
- Sizes and brands do NOT make a new kind. Merge kinds that are almost the same.
- Name each kind the way stores name the product, with the words that make it different
  (fat %, colour, cut…), e.g. "Lait 2 %", "Lait 3,25 %", "Lait écrémé", "Pain blanc tranché";
  never only by its origin or family (not "Lait de vache"). The most common kinds first.
- If the product itself does not appear at all, return an empty list."""


def without_plural(text):
    """The text without accents and without the final "s" or "x" of its words (3 letters or more),
    e.g. "Poulets entiers" → "poulet entier", "Gâteaux" → "gateau"."""
    return re.sub(r"(\w{2,})[sx]\b", r"\1", plain(text))


def says_details(kind, details):
    """True if a kind says every detail the shopper asked for,
    e.g. "Lait 2 % m.g. biologique" says ["biologique"] (and ["bio"]).

    Singular or plural is the same detail (2026-11-11: "Poulet entier" says ["entiers"])."""
    for detail in details:
        if is_organic(detail):
            if not is_organic(kind):
                return False
        elif without_plural(detail) not in without_plural(kind):
            return False
    return True


def group_variants(item, products):
    """Ask the AI for the different kinds of one product, e.g. ["Tomates Roma", "Tomates cerises"].

    Return (kinds, wanted kind). The wanted kind is the one screen 2 selects first: the kind with
    the shopper's details (e.g. "Lait 2 % biologique"), or the first kind if there are no details.
    None = the shopper asked for details that no kind has (screen 2 says it).
    """
    # One line per different product (the AI does not need prices). The link words show details
    # that some names hide (2026-10-29: an organic milk called only "Lait 2% m.g.").
    product_lines = sorted({f"{p['name']} | {p['brand'] or ''} | {p['size']} | {link_words(p['link'])}"
                            for p in products})
    question = (f"Search word: {item['search']}\nDetails asked by the shopper: {', '.join(item['details']) or 'none'}\n"
                "Products (name | brand | size | words of the store link):\n" + "\n".join(product_lines))

    answer = ask_ai("kinds", GROUP_VARIANTS_INSTRUCTIONS, question, ProductKinds)
    kinds = answer.kinds[:6]  # keep max 6 kinds (we have 6 letters: a to f)
    if not kinds:
        return kinds, None
    if not item["details"]:
        # The first kind, but never an organic one if the shopper did not ask for organic
        # (real test 2026-10-29: for "lait 2%" the AI once put "Lait 2 % biologique" first)
        organic_wanted = is_organic(item["search"])
        return kinds, next((kind for kind in kinds if is_organic(kind) == organic_wanted), kinds[0])
    wanted = next((kind for kind in kinds if says_details(kind, item["details"])), None)
    return kinds, wanted


def group_all_variants(items, search_results):
    """Step 6 for the whole list, all products at the same time.
    Return ({label: kinds}, {label: wanted kind})."""
    answers = run_in_parallel(lambda item: group_variants(item, search_results[item["label"]]), items)
    kinds_per_label = {item["label"]: kinds for item, (kinds, wanted) in zip(items, answers)}
    wanted_per_label = {item["label"]: wanted for item, (kinds, wanted) in zip(items, answers)}
    return kinds_per_label, wanted_per_label


# =====================================================================
# Step 7 — Pick the matching product in each chain
# =====================================================================

# The AI answer MUST have this shape: {"ids": ["YqVcdturk61T", ...]}
class MatchingIds(BaseModel):
    ids: list[str]


MATCH_PRODUCTS_INSTRUCTIONS = """You help a grocery price comparison app in Québec.
You receive the kind of product a shopper wants and a list of products from several stores
(id | name | brand | size | words of the store link).
Return the ids of ALL the products that are exactly this kind, in any chain, any brand, any size.
Stores do not all name a kind the same way: also return the products that are this kind under
another name (e.g. for "Pommes de terre blanches": "Pommes de terre tout usage", "à chair blanche").
Do NOT include:
- other kinds (e.g. for "Épinards frais": not frozen, not baby spinach);
- canned, frozen or dried versions of a fresh product (e.g. canned potatoes for "Pommes de terre
  blanches"), unless the wanted kind says so;
- special versions (organic / biologique, lactose-free, UHT, ultra-filtered, flavoured, free-run eggs
  "poules en liberté", omega-3…), unless the wanted kind says so;
- dishes, sauces, soups, juices or snacks that only contain the product.
The words of the store link often say more than the name (e.g. "biologique"): use them.
Only use ids from the list."""


def find_matching_products(chosen_kind, products, other_kinds=()):
    """Ask the AI which products are the chosen kind. Return those products (list).

    other_kinds = the other kinds proposed in Step 6 (e.g. "Jeunes épinards"): we tell
    the AI they are NOT wanted. Tests on 2026-10-21 showed small models mixed them up.
    """
    product_lines = "\n".join(f"{p['id']} | {p['name']} | {p['brand'] or ''} | {p['size']} | {link_words(p['link'])}"
                              for p in products)
    question = f"Wanted kind: {chosen_kind}\n"
    not_wanted = [kind for kind in other_kinds if kind != chosen_kind]
    if not_wanted:
        question += f"NOT these other kinds: {', '.join(not_wanted)}\n"
    question += f"Products (id | name | brand | size | words of the store link):\n{product_lines}"

    answer = ask_ai("match", MATCH_PRODUCTS_INSTRUCTIONS, question, MatchingIds)

    # Keep only ids that really exist in our list (the AI could invent one)
    products_by_id = {p["id"]: p for p in products}
    return [products_by_id[i] for i in answer.ids if i in products_by_id]


# A number of units written on a package, e.g. "12un", "12 ea", "30 compte", "12 oeufs". Walmart's
# links write "œufs" without the "œ": ".../great-value-calibre-gros-12-ufs/..."
UNITS_IN_PACKAGE = re.compile(r"\b(\d{1,3}) ?(?:un|unites?|ea|ct|compte|oeufs|ufs)\b")


def units_in_package(line, product=None):
    """The number of units written on a package: in the size or link of a chain line, or in the name,
    size or link of its product, e.g. 12 for "Oeufs great value calibre gros" (link "...-12-ufs").
    None if no number of units is written."""
    for part in (line, product or {}):
        text = plain(f"{part.get('name') or ''} {part.get('size') or ''} {link_words(part.get('link'))}")
        found = UNITS_IN_PACKAGE.search(text)
        if found:
            return int(found.group(1))
    return None


def read_price_text(text):
    """A unit price written by épiceries.ca → dollars, or None if it is not a number:
    "0.44" → 0.44, "49.0¢" → 0.49 (cents), "abc" → None.

    Why (2026-11-02, G1V 2M2): Walmart's "Pâtes spaghetti great value" had "49.0Â¢/100g" in the search
    ("¢" with a broken letter), and the whole search stopped with an error.
    """
    text = text.strip()
    cents = text.endswith("¢")
    try:
        value = float(text.rstrip("¢").rstrip("Â").strip())  # "Â¢" = "¢" read with the wrong encoding
    except ValueError:
        return None
    return round(value / 100, 4) if cents else value


def read_unit_price(line, product=None):
    """Return (unit price, unit), e.g. (0.44, "100g"), or (None, None) if missing.
    Works for a product of the search and for a chain line of the product detail
    (product = the product of that line: its name can say how many units the package has).

    The unit price comes from épiceries.ca. When épiceries.ca has none (or a wrong one, see
    read_price_text), but the package says how many units it has, we divide: price ÷ units,
    e.g. 4,08 $ for 12 eggs → 0,34 $ per egg.
    Why (test of 2026-11-01, G6V 4Z3): none of the 8 fresh Walmart eggs had a unit price on
    épiceries.ca, so screen 3 said that Walmart had no eggs.
    """
    # "raw" looks like "0.44/100g" or "2.49/unité" and uses the CURRENT price (sales included)
    unit_price = line.get("unitPrice") or {}
    raw = unit_price.get("raw") or ""
    if "/" in raw:
        value_text, unit = raw.split("/", 1)  # "0.44/100g" → "0.44" and "100g"
        # 0 $ is kept here: many search lines have "0.00" (56 of 600 rices on 2026-11-02) while the
        # product detail has the real price. They sort first in products_to_check, so they are checked;
        # add_offers skips a 0 $ price.
        value = read_price_text(value_text)
        if value is not None:
            return value, unit
    units = units_in_package(line, product)
    if units and line.get("price"):
        return round(float(line["price"]) / units, 2), "unité"
    return None, None


def products_to_check(matching, comparison_unit, chains):
    """The matching products whose latest prices we ask épiceries.ca: the CHECKED_PER_PRODUCT
    cheapest (search price), plus the 1 + OTHER_CHOICES cheapest that the search shows in each
    nearby chain (e.g. store brands like Compliments, sold in one chain only).

    Why 1 + OTHER_CHOICES (2026-11-10, H3Z 2Y5): with only the cheapest of each chain, Maxi's eggs
    had no other choice on screen 4, although the list had 7 Maxi eggs of that kind.
    Cost: +5 to +10 product details, about +2 to +4 s on click 2 (3 lists measured)."""
    same_unit = [p for p in matching if read_unit_price(p)[1] == comparison_unit]
    by_price = sorted(same_unit, key=lambda p: read_unit_price(p)[0])
    chosen = by_price[:CHECKED_PER_PRODUCT]
    for chain in chains:
        in_chain = [p for p in by_price if p["store"] == chain]
        chosen += [p for p in in_chain[:1 + OTHER_CHOICES] if p not in chosen]
    return chosen


def product_details(product_id):
    """Return the latest price of one product in each chain: the "prices" of épiceries.ca's
    product detail, e.g. [{"store": "iga", "price": 8.79, "unitPrice": {...}, "date": ...}, ...]."""
    return ask_epiceries({"endpoint": "product", "id": product_id})["prices"]


def is_old(line, newest):
    """True if épiceries.ca read this price more than MAX_PRICE_AGE_DAYS before newest, the time of the newest
    price of the search (see pick_matching_products).

    Why not before today (2026-11-21): épiceries.ca has read no price since 2026-10-29 (IGA: 10-22). Counted
    from today, IGA's prices were too old from 11-21 and all the others from 11-28: the site would have compared
    nothing. Counted from the newest price, the prices of October are compared, and Super C (last read in August)
    is still left out. When épiceries.ca reads prices again, the newest price is from today, as before.
    """
    return newest - line["timestamp"] > MAX_PRICE_AGE_DAYS * 24 * 3600


def store_link(link):
    """The link to the product page in its chain, written so that the page opens.

    Why (test of 2026-10-30): épiceries.ca writes IGA links with a plain dot, e.g.
    ".../béatrice-3.25--de-matières-grasses-lait-1-l", and iga.ca answers "Page not found".
    iga.ca opens the page when the dot is written "%2E" (".../béatrice-3%2E25--de-…").
    About 7% of IGA links have a dot; the links of the other chains had none.
    """
    if not link or not urlparse(link).netloc.endswith("iga.ca"):
        return link
    start, product_part = link.rsplit("/", 1)  # the product part is the last one
    return f"{start}/{product_part.replace('.', '%2E')}"


def kind_search_words(label, kind):
    """The words to search again for a chosen kind: each beginning of the kind that is longer than
    the label, e.g. label "lait", kind "Lait 2 % m.g." → ["lait 2%", "lait 2% m.g."]."""
    words = re.sub(r"(\d)\s*%", r"\1%", kind.lower()).split()  # "2 %" stays one word: "2%"
    return [" ".join(words[:n]) for n in range(len(label.split()) + 1, len(words) + 1)]


def search_chosen_kind(label, kind):
    """Search épiceries.ca again with the words of the chosen kind, e.g. "Lait 2 %" → "lait 2%" and
    "lait 2 %". Return the products found (list).

    Why (test of 2026-10-31, G6V 4Z3): "lait" has about 1 800 results and Step 5 keeps the first
    MAX_RESULTS_PER_SEARCH (600), in épiceries.ca's order (Walmart soaps and chocolates first).
    No "Lait 2 %" of Maxi or Metro was in them, so screen 3 said "Il manque ici : lait".
    "lait 2 %" finds them (22 results); "pain blanc" finds Metro's sliced white bread (48 results).
    """
    products = {}
    for words in kind_search_words(label, kind):  # from the shortest to the longest
        complete = True
        for variant in sorted(spelling_variants(words)):
            found = search_word(variant)
            complete = complete and len(found) < MAX_RESULTS_PER_SEARCH
            for product in found:
                products[product["id"]] = product
        if complete:
            break  # épiceries.ca finds the letters in order: longer words only find products we have
    return list(products.values())


def add_offers(offers, products, lines_per_id, kind, comparison_unit, recent_chains, old_chains, newest):
    """Add to offers ({chain: list of offers}) the recent price of each product in each of these chains.
    lines_per_id = the product details (see product_details). recent_chains / old_chains get the
    chains seen with a recent / an old price (see is_old; newest = the time of the newest price of the search)."""
    checked_ids = set()  # each product once (the AI could give the same id twice)
    for product in products:
        if product["id"] in checked_ids:
            continue
        checked_ids.add(product["id"])
        for line in lines_per_id[product["id"]]:
            chain = line["store"]
            value, unit = read_unit_price(line, product)
            if chain not in offers or unit != comparison_unit or not value:
                continue  # a chain that is not near, or a price we cannot compare (0 $: see read_unit_price)
            if is_old(line, newest):
                old_chains.add(chain)
                continue
            recent_chains.add(chain)
            package_units = units_in_package(line, product)  # e.g. 30 for Walmart's eggs, which have no size
            offers[chain].append({
                "kind": kind,
                "name": product["name"],
                "brand": product["brand"],
                "size": product["size"] or line["size"] or (f"{package_units}un" if package_units else None),
                "price": line["price"],                   # what you pay for the package
                "unit_price": value,                      # what we compare, e.g. 0.44
                "unit": unit,                             # e.g. "100g"
                "link": store_link(line["link"] or product["link"]),  # the product page in THIS chain
                "date": line["date"][:10],                # when épiceries.ca read this price
                "discounted": line["discounted"],         # True = on sale
            })


def pick_matching_products(user_choices, search_results, chains, kinds_per_word=None, cut_words=()):
    """Return (price table, chains with old prices).

    price table = {search word: {chain: best product or None}}, with the LATEST price of each chain.
    Each best product has "others": the next cheapest products of the same kind in the same chain
    (max OTHER_CHOICES), shown on screen 4 in case the best one is missing in the store.
    chains with old prices = nearby chains whose prices épiceries.ca read MAX_PRICE_AGE_DAYS before its newest
    price of the search (e.g. ["superc"]): their prices are not compared.
    kinds_per_word = the kinds proposed in Step 6, to tell the AI which ones are NOT wanted.
    cut_words = the words whose Step 5 search was cut at MAX_RESULTS_PER_SEARCH (see search_all_items).

    Why the product detail (2026-10-29): the search shows ONE price per product (its cheapest
    chain), sometimes a sale that has ended (IGA milk shown 6,99 $, real price 8,79 $).
    The detail has the latest price of the product in EACH chain.
    A word whose search was cut is searched again with the words of the chosen kind
    (2026-10-31, see search_chosen_kind). A nearby chain with no product of a kind gets a second
    chance: the AI looks again at the products of this chain only (2026-11-02, see step 5).
    """
    words = list(user_choices)
    other_kinds = kinds_per_word or {}

    # 0. A word whose Step 5 search was cut (e.g. "lait") misses products, even after its search in
    #    the category (some have no category): search again with the chosen kind, e.g. "lait 2 %".
    #    Those products come first (almost all the kind).
    cut = [word for word in words if word in cut_words]
    extra = dict(zip(cut, run_in_parallel(lambda word: search_chosen_kind(word, user_choices[word]),
                                          cut, EPICERIES_WORKERS)))
    products_per_word = {}
    for word in words:
        products = {p["id"]: p for p in extra.get(word, []) + search_results[word]}  # each product once
        products_per_word[word] = list(products.values())

    # 1. The AI picks the products of the chosen kind (all the words at the same time)
    matching_per_word = run_in_parallel(
        lambda word: find_matching_products(user_choices[word], products_per_word[word], other_kinds.get(word, [])),
        words)

    to_check = {}  # word → (comparison unit, products to check)
    precooked_ok = {}  # word → True if the AI picked precooked products (for the second chance, see 5.)
    for word, matching in zip(words, matching_per_word):
        chosen_kind = user_choices[word]
        # 2. Organic rule (plain Python, in case the AI misses it): organic products only
        #    for an organic kind, and the other way round
        wants_organic = is_organic(chosen_kind)
        matching = [p for p in matching if is_organic(product_text(p)) == wants_organic]
        if not matching:
            raise ValueError(f"No product '{chosen_kind}' found in the nearby stores.")
        precooked_ok[word] = any(is_precooked(product_text(p)) for p in matching)

        # We can only compare prices in the SAME unit (100 g with 100 g, not 100 g with "unité").
        # We use the unit that most matching products have. A tie → the first in alphabetical order
        # ("100g" before "100ml"), so the unit does not change at random from one run to the next
        # (2026-11-01: "Pommes de terre blanches" had 10 products in 100 g and 10 cans in 100 ml).
        units = [read_unit_price(p)[1] for p in matching if read_unit_price(p)[1] is not None]
        if not units:
            raise ValueError(f"No unit price available for '{chosen_kind}'.")
        comparison_unit = max(sorted(set(units)), key=units.count)  # the most frequent unit, e.g. "100g"
        to_check[word] = (comparison_unit, products_to_check(matching, comparison_unit, chains))

    # 3. The latest price of each product in each chain (2 requests at a time)
    ids = sorted({p["id"] for unit, products in to_check.values() for p in products})
    lines_per_id = dict(zip(ids, run_in_parallel(product_details, ids, EPICERIES_WORKERS)))
    # When épiceries.ca read its newest price of these products (in any chain): a price read MAX_PRICE_AGE_DAYS
    # before it is old (see is_old). Since 2026-10-29 it is not today (épiceries.ca stopped reading prices).
    newest = max((line["timestamp"] for lines in lines_per_id.values() for line in lines), default=time.time())

    # 4. In each nearby chain, the products of this kind with a recent price there
    offers_per_word = {}  # word → {chain → offers}
    recent_chains, old_chains = set(), set()
    for word, (comparison_unit, products) in to_check.items():
        offers_per_word[word] = {chain: [] for chain in chains}
        add_offers(offers_per_word[word], products, lines_per_id, user_choices[word], comparison_unit,
                   recent_chains, old_chains, newest)

    # 5. Second chance: a nearby chain got NO product of a kind, but the list has products of this
    #    chain → the AI looks again at the products of this chain only (a much shorter list).
    #    Why (2026-11-01, J7V 8P7): in a list of 584 rices, the AI skipped all of IGA's, named
    #    differently ("Compliments Riz long graines blanches 2 kg"), and IGA looked "sans riz".
    #    Most searches have no empty chain, so no extra AI call.
    only_old = old_chains - recent_chains  # e.g. Super C: its prices are not compared
    empty = [(word, chain) for word in to_check for chain in chains
             if not offers_per_word[word][chain] and chain not in only_old
             and any(p["store"] == chain for p in products_per_word[word])]
    found_again = run_in_parallel(
        lambda pair: find_matching_products(user_choices[pair[0]],
                                            [p for p in products_per_word[pair[0]] if p["store"] == pair[1]],
                                            other_kinds.get(pair[0], [])),
        empty)
    to_check_again = {}  # (word, chain) → products to check
    for (word, chain), matching in zip(empty, found_again):
        # Same organic rule as in 2. + precooked rule: with IGA's rices only, the AI also took
        # precooked and instant rice (real test of 2026-11-02), left out in all the other stores.
        # Giving it the names picked in 1. did not help, so plain Python: precooked products only
        # if 1. picked some too (e.g. for the kind "Riz précuit").
        wants_organic = is_organic(user_choices[word])
        matching = [p for p in matching if is_organic(product_text(p)) == wants_organic
                    and (precooked_ok[word] or not is_precooked(product_text(p)))]
        to_check_again[(word, chain)] = products_to_check(matching, to_check[word][0], [chain])
    new_ids = sorted({p["id"] for products in to_check_again.values() for p in products} - set(lines_per_id))
    lines_per_id.update(zip(new_ids, run_in_parallel(product_details, new_ids, EPICERIES_WORKERS)))
    for (word, chain), products in to_check_again.items():
        # {chain: …} = only this chain gets offers (the list is the same object as in offers_per_word)
        add_offers({chain: offers_per_word[word][chain]}, products, lines_per_id, user_choices[word],
                   to_check[word][0], recent_chains, old_chains, newest)

    # 6. In each nearby chain, the product with the lowest unit price (+ the next ones: "others")
    price_table = {}
    for word, offers in offers_per_word.items():
        price_table[word] = {}
        for chain, chain_offers in offers.items():
            if not chain_offers:
                price_table[word][chain] = None  # None = missing in this chain
                continue
            chain_offers.sort(key=lambda offer: offer["unit_price"])  # cheapest first (same price: first found)
            best = chain_offers[0]
            best["others"] = chain_offers[1:OTHER_CHOICES + 1]  # to buy instead if the best one is missing
            price_table[word][chain] = best

    return price_table, sorted(old_chains - recent_chains)


def newest_price_date(price_table):
    """The date of the newest price of épiceries.ca in a price table (best products and their "others"),
    e.g. "2026-10-29", or None. Screen 3 says it when it is old (épiceries.ca stopped reading prices on 2026-10-29)."""
    dates = [product["date"] for row in price_table.values() for best in row.values() if best
             for product in [best] + best.get("others", []) if product.get("date")]
    return max(dates, default=None)


# =====================================================================
# Step 8 — Calculate the 3 shopping options (plain math, no AI)
# =====================================================================

# To compare fairly, each product counts as the SAME quantity in every store:
# price per 100 g × 10 = price for 1 kg ; per 100 ml × 10 = 1 L ; otherwise 1 unit.
# If the list says how much (e.g. "50kg de riz"), we compare that quantity instead (see apply_quantities).
REFERENCE_QUANTITY = {"100g": (10, "1 kg"), "100ml": (10, "1 L")}

# Each unit as an amount of grams, millilitres or units, e.g. "kg" = 1000 g, "lb" = 453.592 g
UNIT_AMOUNTS = {"kg": (1000, "g"), "g": (1, "g"), "lb": (453.592, "g"), "l": (1000, "ml"), "ml": (1, "ml"),
                "un": (1, "unité"), "ea": (1, "unité"), "unite": (1, "unité"), "unites": (1, "unité"),
                "oeufs": (1, "unité")}
# A size as épiceries.ca writes it (2026-11-01), e.g. "8kg", "1.89l", "796 ml", "12x500ml", "30un", "6 oeufs"
SIZE_PATTERN = re.compile(r"(?:(\d+) ?x ?)?(\d+(?:[.,]\d+)?) ?(kg|g|lb|l|ml|un|ea|unites?|oeufs)")


def read_size(size):
    """A size, a quantity or a unit as (amount, base unit): "8kg" → (8000.0, "g"), "12x500ml" →
    (6000.0, "ml"), "30un" → (30.0, "unité"), "100g" → (100.0, "g"), "unité" → (1.0, "unité").
    None if we cannot read it (e.g. None, "Paquet de 4", "12oz")."""
    text = plain(size).strip()
    if text and not text[0].isdigit():
        text = "1" + text  # a unit without a number, e.g. "unité" = 1 unit
    found = SIZE_PATTERN.fullmatch(text)
    if not found:
        return None
    count, number, unit = found.groups()
    factor, base = UNIT_AMOUNTS[unit]
    return int(count or 1) * float(number.replace(",", ".")) * factor, base


def package_size(product):
    """The size of a product's package in its base unit, e.g. 8000 (g) for a bag of 8 kg;
    None if épiceries.ca has no size we can trust.

    We trust a size only if it agrees with the unit price: price ÷ size ≈ unit price (10 % + half a cent).
    Why (2026-11-01, J7V 8P7): the size is sometimes the size of ONE bottle of a pack. Maxi's 24 bottles
    of water at 3,29 $ have the size "500ml" (and 0,03 $/100 ml): 12 L would have looked like 24 packs.
    """
    size, compared = read_size(product["size"]), read_size(product["unit"])
    if not size or not compared or size[1] != compared[1]:
        return None
    price_per_unit = product["price"] / (size[0] / compared[0])  # e.g. 12,99 $ / (8000 g / 100 g)
    if abs(price_per_unit - product["unit_price"]) > 0.005 + 0.10 * product["unit_price"]:
        return None
    return size[0]


def apply_quantities(price_table, items):
    """Return a copy of the price table where the products of a word with a quantity know it, e.g. for
    "50kg de riz" and a bag of 8 kg: product["quantity"] = {"asked": (50.0, "kg"), "usual_size": None,
    "amount": 500.0, "packages": 7}. The words without a quantity do not change.

    amount = the asked quantity in the unit we compare (50 kg = 500 × 100 g), the SAME in every store.
    None if we cannot convert it (e.g. "2 L" of a product sold per 100 g): then we compare
    1 kg / 1 L / 1 unit, as without a quantity.
    A number of packages ("24 boîtes" of tomatoes, compared per 100 ml) is multiplied by the size most
    of the products found have (usual_size = (796.0, "ml")): 24 × 796 ml in every store.
    packages = how many packages of THIS product make that quantity (rounded up: 50 kg = 7 bags of 8 kg),
    None if its size is unknown or cannot be trusted (see package_size).
    """
    asked_per_word = {item["label"]: (item["quantity"], item["quantity_unit"])
                      for item in items if item.get("quantity")}
    table = {}
    for word, row in price_table.items():
        found = [product for product in row.values() if product is not None]
        if word not in asked_per_word or not found:
            table[word] = row  # no quantity: nothing changes
            continue
        number, unit = asked_per_word[word]
        asked = read_size(f"{number:g}{unit}")   # e.g. (50000.0, "g")
        compared = read_size(found[0]["unit"])   # e.g. (100.0, "g"): the same unit in every chain
        usual_size = None
        if compared is None:
            asked_amount = None                   # a unit price unit we cannot read
        elif asked[1] == compared[1]:
            asked_amount = asked[0]               # e.g. 50 000 g
        elif asked[1] == "unité":
            # A number of packages: × the size most products have (a tie → the smallest), e.g. 796 ml
            sizes = [package_size(p) for p in found + [other for p in found for other in p.get("others", [])]]
            sizes = [size for size in sizes if size]
            usual_size = (max(sorted(set(sizes)), key=sizes.count), compared[1]) if sizes else None
            asked_amount = number * usual_size[0] if usual_size else None
        else:
            asked_amount = None                   # e.g. "2 L" of a product compared per 100 g
        table[word] = {}
        for chain, product in row.items():
            if product is None:
                table[word][chain] = None
                continue
            size = package_size(product)
            packages = math.ceil(asked_amount / size - 1e-9) if asked_amount and size else None
            table[word][chain] = {**product, "quantity": {
                "asked": (number, unit),
                "usual_size": usual_size,
                "amount": asked_amount / compared[0] if asked_amount else None,  # e.g. 500 (× 100 g)
                "packages": packages,
            }}
    return table


def reference_cost(product):
    """Cost of the quantity we compare: the quantity asked in the list (e.g. 50 kg of rice:
    $0.16/100g × 500 = $80.00), else the reference quantity (e.g. $0.55/100g → $5.50 for 1 kg)."""
    amount = (product.get("quantity") or {}).get("amount")
    if amount:
        return product["unit_price"] * amount
    multiplier, label = REFERENCE_QUANTITY.get(product["unit"], (1, "1 " + product["unit"]))
    return product["unit_price"] * multiplier


def to_pay(product):
    """What the shopper pays for a product: its packages (e.g. 7 bags × $12.99 = $90.93); if we cannot count
    the packages, the unit price × the asked quantity, but at least ONE package (2026-11-01: for 1 L of milk
    at Walmart, a jug of about 4 L without size: $8.16, not $2.00); ONE package if the list asks no quantity."""
    quantity = product.get("quantity") or {}
    if quantity.get("packages"):
        return product["price"] * quantity["packages"]
    if quantity.get("amount"):
        return max(product["price"], product["unit_price"] * quantity["amount"])
    return product["price"]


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
                    "package_total": round(sum(to_pay(p) for chain, p in items.values()), 2),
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
            "package_total": round(sum(to_pay(p) for c, p in items.values()), 2),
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
    with_quantity = False  # True if the list asked a quantity of a product (e.g. 50 kg of rice)
    for search_word, (chain, product) in option["items"].items():
        fact = (f"- {product['kind']} at {CHAIN_NAMES[chain]}: {product['name']}, "
                f"${product['price']:.2f} (${product['unit_price']:.2f}/{product['unit']})")
        quantity = product.get("quantity")
        if quantity and quantity["amount"]:
            with_quantity = True
            number, unit = quantity["asked"]
            if quantity["usual_size"]:  # e.g. "24 packages of 796 ml"
                size, base = quantity["usual_size"]
                fact += f"; quantity asked: {number:g} packages of {size:g} {base}"
            else:                       # e.g. "50 kg", "12 units"
                fact += f"; quantity asked: {number:g} {'units' if unit == 'unité' else unit}"
            fact += f" = ${reference_cost(product):.2f}"
            if quantity["packages"]:
                fact += f", {quantity['packages']} packages to buy = ${to_pay(product):.2f}"
        facts.append(fact)
    if with_quantity:
        facts.append(f"Total for the quantities of the list (1 kg / 1 L / 1 unit of the other products): "
                     f"${option['total']:.2f}. To pay for the packages: ${option['package_total']:.2f}.")
    else:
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
