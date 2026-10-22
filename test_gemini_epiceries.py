# test_gemini_epiceries.py
# What: a small connection test (NOT part of the app yet).
#   1. Our code searches "tomates" at Maxi in the épiceries.ca API.
#   2. We send the results to Gemini and ask: "which one is plain fresh tomatoes?"
#   3. Gemini answers only with a product id; our code shows that product's price.
# Why: to check that épiceries.ca + Gemini can work together before we
#      build Steps 5-7 of the notebook. The price always comes from
#      épiceries.ca, never from the AI.
#
# How to run (PowerShell, in the project folder):
#   py test_gemini_epiceries.py
# The Gemini key must be in the environment variable GEMINI_API_KEY
# (never write the key inside this file).

import os        # to read the secret key from the environment
import requests  # to call the épiceries.ca API
from google import genai  # the official Gemini library

API_BASE_URL = "https://epiceries.ca/api"   # épiceries.ca address
GEMINI_MODEL = "gemini-flash-latest"         # model name shown in Google AI Studio
SEARCH_WORD = "tomates"                      # what the user wants
STORE = "maxi"                               # one chain is enough for this test


# ---------- Part 1: search products in épiceries.ca (our code) ----------

def search_products(search_word, store):
    """Return the list of products found for one word in one chain."""
    response = requests.get(
        API_BASE_URL,
        params={"endpoint": "search", "q": search_word, "store": store, "limit": 20},
        headers={"User-Agent": "EasyGrocery-student-project"},  # be polite: say who we are
        timeout=20,  # stop waiting after 20 seconds
    )
    response.raise_for_status()  # exception if the server answers with an error (e.g. 500)
    answer = response.json()
    if not answer["ok"]:
        # The API said "ok": false → stop with its own error message
        raise RuntimeError(f"épiceries.ca error: {answer['error']['message']}")
    return answer["data"]["results"]


products = search_products(SEARCH_WORD, STORE)
if not products:
    raise RuntimeError(f"No product found for '{SEARCH_WORD}' at {STORE}.")

print(f"épiceries.ca found {len(products)} products for '{SEARCH_WORD}' at {STORE}:")
for p in products:
    print(f"  {p['id']}  |  {p['name']}  |  {p['size']}  |  ${p['price']}")


# ---------- Part 2: ask Gemini to pick the right product (AI) ----------

# Read the secret key. Stop with a clear message if it is missing.
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. In PowerShell run:  setx GEMINI_API_KEY \"your-key\"  "
        "then close and reopen PowerShell."
    )

# One line per product: "id | name | size". We do NOT send prices: the AI does not need them.
product_lines = "\n".join(f"{p['id']} | {p['name']} | {p['size']}" for p in products)

question = (
    f"A shopper wants to buy '{SEARCH_WORD}' (plain fresh tomatoes, the vegetable).\n"
    f"Here are products from a grocery store, one per line: id | name | size\n\n"
    f"{product_lines}\n\n"
    "Answer with ONLY the id of the best matching product. "
    "If none is plain fresh tomatoes, answer NONE."
)

client = genai.Client(api_key=api_key)  # connect to Gemini with our key
response = client.models.generate_content(model=GEMINI_MODEL, contents=question)
chosen_id = response.text.strip()  # remove spaces / new lines around the answer
print(f"\nGemini chose: {chosen_id}")


# ---------- Part 3: check the AI answer and show the real price (our code) ----------

if chosen_id == "NONE":
    raise RuntimeError("Gemini says no product is plain fresh tomatoes.")

# Find the chosen product in OUR list. If the AI invented an id, we stop.
chosen = [p for p in products if p["id"] == chosen_id]
if not chosen:
    raise RuntimeError(f"Gemini answered '{chosen_id}', which is not in the list.")

product = chosen[0]
print(f"✅ Result: {product['name']} ({product['size']}) at {STORE}: ${product['price']}")
print(f"   Link: {product['link']}")
print("   Price data: épiceries.ca")
