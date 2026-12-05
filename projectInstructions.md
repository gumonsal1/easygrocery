# EpicerIA — Project Instructions (document de départ)

> 📌 **Document de départ.** Ce fichier a servi de contexte au début du projet : écrit le 20 octobre 2026 et complété jusqu'au 11 novembre 2026, il n'est plus mis à jour. L'état actuel du projet est décrit dans `README.md` (en français). Le projet s'appelait alors EasyGrocery : les noms de fichiers et de dossiers cités ici sont ceux de l'époque (le notebook s'appelle maintenant `EpicerIA_MVP.ipynb`).
>
> *Starting document: written on 2026-10-20 and completed until 2026-11-11; no longer updated. See `README.md` for the current state of EpicerIA (first called EasyGrocery).*

---

## 1. What we are building (the idea)

EpicerIA is a small **website** that helps a person buy their **grocery list at the lowest price**, in stores **near them**.

### The 3 inputs (agreed — no more, no less)

| # | Input | Example |
|---|---|---|
| 1 | **Location** (postal code) | `H2X 1Y4` |
| 2 | **List of groceries** | `épinards, tomates` (first test: **2 products**; final goal: any size) |
| 3 | **Radius** in km | `5` |

### The output: "The 3 shopping options"

Example idea: Store A has tomatoes $1 more expensive than Store B, but spinach $3 cheaper → Store A is better overall.

| Option | Name | What it means |
|---|---|---|
| **A** | Best single store | The one store that has **the whole list** at the **lowest total price**. |
| **B** | Cheapest possible | Each product bought where it is cheapest, up to `MAX_STORES` stores. |
| **C** | Best combination | The best balance between **saving money and visiting fewer stores** (e.g. 2 stores). |

### Clarifying the items (✅ Agreed 2026-10-20)

When a product is ambiguous, the app **asks the user before calculating**.
Example: the user wrote `tomates`, but the stores have *cherry tomatoes*, *tomato pulp*, *organic tomatoes*, *Roma tomatoes*…

- The Claude API looks at the search results and **groups them into a few clear choices** per item.
- The app shows **all the questions on one screen** (not one by one), for example:

```
We need a few details:

1. "tomates" — which one?
   a) Regular tomatoes   b) Cherry tomatoes   c) Roma tomatoes
   d) Organic tomatoes   e) Canned tomato pulp
2. "épinards" — which one?
   a) Fresh spinach (bag)   b) Frozen spinach
```

- If an item is clear (only one kind found), we **do not** ask.
- This is **not a 4th input**: the 3 inputs stay the same; this is a follow-up question that the app needs to compare the same product in every store.
- Answers are used to choose **the same kind of product in each chain**, so the price comparison is fair.

The user then **selects A, B or C**, and the app shows the detailed shopping list for that option (which product in which store, price, distance) and a **map** of the stores.

- `MAX_STORES = 3` → a **variable** at the top of the code, so we can test with 2 or 4.
- ⚠️ To agree: the exact rule for option C (see section 9, open question Q3).

Example of the summary screen:

```
Your list: épinards, tomates   |   Within 5 km of H2X 1Y4

Option A – 1 store   : Maxi .................. $7.50
Option B – cheapest  : Maxi + IGA + Metro .... $5.90  (saves $1.60, 3 stores)
Option C – balanced  : Maxi + IGA ............ $6.10  (saves $1.40, 2 stores)

Choose A, B or C:
```

### Disclaimer (must be shown in the app, always visible)

> ⚠️ **EpicerIA is a student project.** Prices come from épiceries.ca and are **indicative only**: they are updated about once a week and may contain errors or delays. **Availability in stores may change or not be exact.** Parts of this app may use AI, and **AI can make mistakes**. Always check prices in the store.
> Price data: **épiceries.ca** (credit required by their terms of use). EpicerIA is not affiliated with any grocery store.

---

## 2. Project context and constraints

| Item | Detail |
|---|---|
| Type | University project — we must submit a deliverable (an **MVP**) |
| Team | 4 people |
| Coding level | Beginner (less than junior) |
| Code location (local) | `C:\Users\jurib\Desktop\HEC\Autonme 2026\01 - TECH 60711 - S01\Travail en Equipe\Project` |
| Guiding principle | **KISS** — Keep It Simple, Stupid |

### Working rules (very important)

- **Baby steps.** We build one small piece at a time.
- **Nothing is coded unless the team asks for it explicitly.** The AI assistant only does the task it was given.
- **Design first, code later.** We agree on decisions before writing code.
- **All code must be well explained**: comments on every important line, and a short explanation at the top of each file/notebook cell saying *what it does* and *why*.
- **Simple over clever.** If there are two ways to do something, choose the one a beginner can read.
- **No backup plan for errors (for now):** if something fails (API down, postal code not found…), the code **raises an exception with a clear message**. No fake data.
- **Update this file** every time we learn something new.

---

## 3. External services

### 3.1 épiceries.ca API (prices) — ✅ VERIFIED 2026-10-20

> Note: the correct address is **epiceries.ca** (with an **s**). `epicerie.ca` does not exist.
> Documentation: https://epiceries.ca/developers

| Item | Detail |
|---|---|
| Base URL | `https://epiceries.ca/api` |
| How to call | `GET https://epiceries.ca/api?endpoint=<name>&...` |
| API key | **None needed** — free, read-only |
| Answer format | JSON: `{"ok": true, "data": {...}}` or `{"ok": false, "error": {"code", "message"}}` |
| Stores (chains) | Only 6: `maxi`, `iga`, `superc`, `metro`, `provigo`, `walmart` |
| Language | Product names are in **French** |
| Price updates | About **once a week** |
| Limits | "A few requests per second" maximum, no bursts, cache results (they cache 5 min) |
| Terms | Prices are indicative; we must **credit épiceries.ca**; not affiliated with stores |

Useful endpoints:

| Endpoint | What it does | Main parameters |
|---|---|---|
| `search` | Search products | `q` (text, 2+ letters), `store`, `category`, `sort` (default `updated_desc` = last updated first, not relevance; `price_asc`…), `limit` (max 100) |
| `product` | One product with its price in each store (`prices[]`) | `id` |
| `categories` | List of 71 categories (e.g. `1` = Légumes, `2` = Fruits) | — |

Fields in each product result: `id`, `name`, `brand`, `size`, `price`, `unitPrice`, `store`, `discounted`, `category`, `link`, `updated`.

#### ⚠️ Three important surprises (found by testing the API)

1. **The API has NO store locations.** It gives prices per **chain** (e.g. "Maxi"), not per store branch. No address, no coordinates, no postal code, no radius.
   → To respect the radius, we need **another service** to find which Maxi / IGA / Metro… branches are near the user (see 3.2). **Assumption:** a chain has the same price in all its branches.
2. **Product search is "word search", not "smart search".**
   - Searching `spinach` (English) finds almost nothing → the list must be in **French**, or translated.
   - Searching `épinards` returns *baby food with spinach* first; searching `tomate` returns *tomato soup* and *sardines in tomato sauce*.
   → We need a way to pick **the right product** (see section 6 — this is where AI could really help).
3. **The search shows ONE price per product** (2026-10-29): the price of its cheapest chain (`store`), sometimes a **sale that has ended** (IGA organic Natrel milk: 6,99 $ in the search, 8,79 $ in `product` and on iga.ca). `store=X` only returns the products whose cheapest chain is X.
   → Since 2026-10-29 we search once without `store`, and take the **latest price of each chain** from `product` (`prices[]`, with the reading date).

### 3.2 Location services — ✅ Nominatim (agreed)

We need two things:

| Need | Free tool | Notes |
|---|---|---|
| Postal code → latitude/longitude | **Nominatim** (OpenStreetMap) via Python `geopy` | Free, no key, max 1 request/second, must send an app name |
| Find chain branches near the user (Maxi, IGA… within X km) | **Overpass API** (also OpenStreetMap, free) — or Nominatim search | Needed because épiceries.ca has no store locations |
| Distance between two points | `geopy.distance` (calculated in our code) | No service needed |
| **Show a map** | **Folium** (Python library, OpenStreetMap maps) | Free; works in Colab and on a website |

**Can we see the map?** Nominatim itself only returns coordinates (numbers), not a map. But with the free **Folium** library we can draw an interactive map with a pin for the user and pins for each store. Yes, we will see a map. ✅

#### Designing for an easy switch to Google Maps later

Idea: the rest of the program never talks to Nominatim directly. It only calls **our own simple functions**, for example:

```
get_coordinates(postal_code)  → (latitude, longitude)
find_nearby_stores(latitude, longitude, radius_km)  → list of branches
```

Inside those functions, one variable decides which service is used:

```
LOCATION_PROVIDER = "nominatim"   # later: "google"
```

To switch to Google Maps, we only add the Google version **inside those functions**. Nothing else in the program changes. (In programming this is called an *interface* or *adapter*; for us it is just "one small file that hides which map service we use".)

---

## 4. Technical decisions

### 4.1 Programming language — **Python** (✅ Agreed 2026-10-20)

- The easiest popular language for beginners to read.
- Works in Google Colab and can run a website (Streamlit).
- Libraries we will use: `requests` (call APIs), `geopy` (location, distance), `folium` (map), later `streamlit` (website).

### 4.2 Where we write and test the code — **Google Colab** (✅ Agreed 2026-10-20)

- Nothing to install; runs in the browser. Text explanations and code live together.
- Rule: **one person edits the notebook at a time** (say it in the team chat).

### 4.2b For now: work locally on Gustavo's computer (✅ Decided 2026-10-20)

- No Drive / Colab for the moment. The notebook runs with **Python 3.12 + Jupyter** on Gustavo's computer.
- Open it in PowerShell, in the project folder: `py -m notebook EasyGrocery_MVP.ipynb` (use `py`, not `python`).
- When Claude Code edits the notebook: in Jupyter, **File → Reload Notebook from Disk** — do not save before reloading, or the edits are lost.
- Secret keys live in Windows environment variables (e.g. `setx GEMINI_API_KEY "..."`, then reopen PowerShell), never in the files.
- Colab + Drive (4.2, 4.3) stays the plan for sharing with the team later.

### 4.3 Where we store and share — **Gustavo's Google Drive** (✅ Agreed 2026-10-20, for now)

- A Colab notebook (`.ipynb`) *is* the code. Colab saves it automatically in `My Drive/Colab Notebooks/`.
- Local copy: *File → Download → .ipynb / .py* into `C:\Gustavo\EasyGrocery\notebooks\`.
- Share: **Share** button → add the 3 teammates' emails.
- Go back in time: *File → Revision history*.
- GitHub: postponed. ⚠️ Note: putting the website online for free (section 5) will most likely need GitHub at that moment.

### 4.4 Configuration variables (top of the code)

```
MAX_STORES = 3                 # max stores in an option (test with 2 or 4)
LOCATION_PROVIDER = "nominatim"
API_BASE_URL = "https://epiceries.ca/api"
```

---

## 5. Architecture — who does what?

### Who connects to the APIs and does the calculation?

**Our application (our Python code) does everything.** Not Claude.

- **Claude Code** (the AI assistant in this project) is a **helper for the team while building**: it designs with us, writes and explains code, tests the APIs. It does **not** run inside our website.
- **Our app** (Python) is what the end user uses. It calls épiceries.ca, Nominatim, Overpass, does the math, and shows the result.
- **Optional:** our app *could* call an AI (e.g. Claude through the Anthropic API) for one small job: picking the right product / translating names (section 6). That needs an API key and costs a little money per use. Decision pending (Q1).

### How the website works (target)

```
 USER (browser)
   │  types: postal code, grocery list, radius
   ▼
 OUR WEBSITE  (Python + Streamlit)
   │
   ├─1─► Nominatim ............ postal code → lat/lon
   ├─2─► Overpass (OSM) ....... which Maxi/IGA/Metro… branches are within radius
   ├─3─► épiceries.ca API ..... price of each product in each nearby chain
   ├─4─► Claude API ........... understand the list, group product variants
   │        ▲
   │        └── USER answers the clarification questions (e.g. which tomatoes?)
   ├─5─► Claude API ........... pick the matching product in each chain
   ├─6─► OUR CALCULATION ...... options A, B, C   (plain math, no AI)
   │
   ▼
 USER sees the 3 options + disclaimer → chooses A, B or C → sees detailed list + map
```

### Path from Colab to website

1. **Colab** (now): build and test each step as a small, well-commented **function**.
2. **Website** (later): copy the same functions into a **Streamlit** app (Streamlit = turn a Python script into a web page with a few lines; text boxes, buttons, maps).
3. **Online** (deliverable): publish for free on **Streamlit Community Cloud** (needs GitHub) or **Hugging Face Spaces**.

Because each step is a separate function, nothing has to be rewritten when we move to the website.

---

## 6. The hardest problem: picking the right product

When the user types `tomates`, the API returns tomatoes, tomato soup, sardines in tomato sauce… We must choose **one product per chain** to compare prices fairly.

Options (to decide, Q1):

| Option | How | Pros | Cons |
|---|---|---|---|
| **1. Simple filter** | Search with a **category** (e.g. `1` = Légumes, `2` = Fruits) + take the cheapest match | No AI, free, easy to explain | Still imperfect (e.g. "1 tomato" vs "bag of 2 kg") |
| **2. AI picks** | Send the search results to an AI and ask "which one is plain tomatoes?" | Smart; can also translate English → French | Needs API key, costs a little, AI can make mistakes (→ disclaimer) |
| **3. Start with 1, add 2 later** | MVP with the filter; AI as an improvement | Baby steps, working MVP fast | — |

**Assistant's recommendation:** option 3.

Also: products come in different sizes. Comparing `unitPrice` (price per 100 g) may be fairer than `price`. To decide (Q2).

---

## 6b. Use the Claude API? → **Hybrid approach** (status: ✅ Agreed 2026-10-20)

A teammate proposed doing all 5 steps with only the **Claude API** (Anthropic's AI service that our program can call).

### What the Claude API is

- An AI model our Python code can **send a message to** and get an answer from.
- Needs an **API key** (account at console.anthropic.com) and is **paid per use** (per "token" ≈ ¾ of a word).
- By itself, it **cannot see the internet or our APIs**. It only knows what we send it, unless we give it **tools**:
  - *Our own tools*: we write Python functions (e.g. `get_prices()`); Claude decides when to call them, **our code runs them**.
  - *Anthropic's tools*: web search, web fetch, code execution (run on Anthropic's servers).

### Can it do each step alone?

| Step | Claude API alone? | Why |
|---|---|---|
| 1. Postal code → location | ❌ Not reliably | It does not know exact coordinates; it may guess. It needs a tool (Nominatim) that **we** code. |
| 2. Find nearby stores | ❌ Not reliably | Same: it needs real map data (Overpass) through a tool **we** code. Web search is not precise enough for "within 5 km". |
| 3. Find the items + prices | ⚠️ Only with a tool | Prices change weekly; Claude does not know them. It must call épiceries.ca through a tool. **Risk: if anything fails, it may invent prices.** |
| 4. Calculation A/B/C | ⚠️ Possible, not recommended | AI can make math mistakes. Plain Python is exact, free and easy to test. |
| 5. Give the result | ✅ Yes, very good at it | Writing a friendly, clear explanation is where AI shines. |

**Conclusion:** "Only Claude API" is not really possible — someone must still write the code that connects to Nominatim, Overpass and épiceries.ca. Claude would just be *choosing when* to call that code. So we would have the same amount of code **plus** AI cost and AI risk.

### Comparison

| | Our code does everything | Claude API does everything (with tools) | **Hybrid (recommended)** |
|---|---|---|---|
| Correct prices / math | ✅ Exact | ⚠️ Can make mistakes | ✅ Exact |
| Cost | Free | Paid per search | Small cost, only for the AI parts |
| Easy to explain/test (deliverable) | ✅ | ❌ Harder ("why did it answer that?") | ✅ |
| Understands free text / English | ❌ | ✅ | ✅ |
| Picks the right product (`tomates` ≠ tomato soup) | ⚠️ Category filter | ✅ | ✅ |

### Recommended hybrid: AI only where it adds real value

| Step | Who does it |
|---|---|
| Read the 3 inputs | Our code |
| Postal code → location | Our code (Nominatim) |
| Nearby stores (exception if none) | Our code (Overpass) |
| Understand the list ("I want spinach and tomatoes" → `épinards`, `tomates`) | **Claude API** |
| Search products in épiceries.ca | Our code |
| Group the results into clear choices and **ask the user to clarify** | **Claude API** + our code (shows the questions) |
| Pick the matching product in each chain | **Claude API** |
| Calculate options A, B, C | Our code (plain math) |
| Show the 3 options; user selects A/B/C; detailed list + map | Our code |
| Explain the result in friendly words | **Claude API** (optional) |

This is the order of the steps in the Colab notebook (`notebooks/EasyGrocery_MVP.ipynb`).
Location comes first on purpose: if there is no store in the radius, we stop early, before asking the user any questions.

### Rough cost (prices on 2026-10-20, per 1 million tokens: input / output)

| Model | Price | Cost of one search (estimate ~20,000 tokens) |
|---|---|---|
| Claude Haiku 5.5 (fast, cheapest) | $0.10 / $0.50 | well under 1 cent |
| Claude Sonnet 5.5 | $2 / $10 | ~ 5 cents |
| Claude Opus 5.5 (most capable) | $4 / $20 | ~ 10 cents |

Estimates only — to be measured when we test. For a university demo, the cost is small, but **someone must create the account and add a payment method**, and the API key must be kept **secret** (never written inside the notebook we share).

---

## 7. Proposed folder structure

```
EasyGrocery/
├── projectInstructions.md     ← this file (always up to date)
├── README.md                  ← short "what is this and how to run it" (for the professor)
├── test_gemini_epiceries.py   ← connection test épiceries.ca + Gemini (not part of the app)
└── notebooks/
    └── EasyGrocery_MVP.ipynb  ← the Colab notebook (skeleton created 2026-10-20)
```

How to open the notebook in Colab: go to https://colab.research.google.com → *File → Upload notebook* → choose `notebooks/EasyGrocery_MVP.ipynb`. Colab then saves it in `My Drive/Colab Notebooks/`. From then on, **the Drive copy is the main one**; download it back here from time to time.

(Later, for the website: `app.py` for Streamlit.)

---

## 8. Roadmap (baby steps)

| # | Step | Status |
|---|---|---|
| 0 | Write the project context (this file) | ✅ Done |
| 1 | Agree on language, tools, storage | ✅ Python + Colab + Drive |
| 2 | Find the real épiceries.ca API details | ✅ Done (section 3.1) |
| 3 | Agree on the architecture: hybrid approach (section 6b) | ✅ Done |
| 4 | Create the Colab notebook skeleton (no code) | ✅ Done — `notebooks/EasyGrocery_MVP.ipynb` |
| 5 | Upload the notebook to Drive, open it in Colab, share it with the team | ⏸️ Later (working locally for now, see 4.2b) |
| 5b | Local setup: Python 3.12 + Jupyter + libraries | ✅ Done |
| 5c | Notebook Part 0.2: configuration variables | ✅ Done |
| 5d | Connection test épiceries.ca + Gemini (`test_gemini_epiceries.py`) | ✅ Done — works |
| 6 | Decide open questions (section 9) | ⏳ Open |
| 7 | Notebook Step 1: read the 3 inputs | ✅ Done |
| 8 | Notebook Step 2: postal code → lat/lon (Nominatim) | ✅ Done |
| 9 | Notebook Step 3: nearby chain branches (Overpass) + distance | ✅ Done (tested by Claude Code) |
| 10 | Notebook Step 4: understand the list (Gemini) | ✅ Done |
| 11 | Notebook Step 5: search products in épiceries.ca | ✅ Done |
| 12 | Notebook Step 6: clarify items with the user (Gemini) | ✅ Done |
| 13 | Notebook Step 7: pick the matching product per chain (Gemini) | ✅ Done |
| 14 | Notebook Step 8: calculate options A, B, C (`MAX_STORES`) | ✅ Done (checked against paper) |
| 15 | Notebook Step 9: show the 3 options + user selects A/B/C | ✅ Done (tested by Claude Code) |
| 16 | Notebook Step 10: detailed list + map (Folium, saved as `easygrocery_map.html`) | ✅ Done (tested by Claude Code) |
| 17 | Notebook Step 11: friendly explanation (Gemini, English) | ✅ Done (tested by Claude Code) |
| 17b | Notebook Part 2: `run_easygrocery()` end to end | 🛠️ Written; full run blocked by the Gemini daily quota (see section 11) |
| 17c | Notebook Part 3: 6 automatic tests (no AI) | ✅ All pass |
| 18a | README.md in French (for the professor) | ✅ Done (team names to fill) |
| 18b | Website screen mockup (design first) | ✅ Approved ("modern" version, 2026-10-21) |
| 18c | Website: `easygrocery.py` + `app.py` + `.streamlit/config.toml` (Streamlit 1.66, French) | ✅ Written; 4 screens tested with Streamlit AppTest (AI replaced by fixed answers); screen 1 checked in the browser (desktop + mobile) |
| 18d | Full website test with AI (~6 Gemini requests) | ⏳ When quota / paid API |
| 19 | Publish online: GitHub repo `gumonsal1/easygrocery` (**private**) + Streamlit Community Cloud → **https://easygrocery.streamlit.app** (private: "Make this app public" OFF, viewers invited by email; key `easygrocery-web` in Streamlit Secrets) | ✅ Done 2026-10-22 — first online search worked (IGA, approximate address shown) |
| 20 | Name shown to users = **EpicerIA**; back buttons between screens; Git set up in the folder (Claude pushes only with Gustavo's OK) | ✅ Done 2026-10-24 (commit `575c0c1`) |
| 20b | **Trip type** on screen 1: *Trajet multiple* (options A/B/C, as before) or *Trajet unique* → screen 3 "Vos magasins" = every nearby store with the cost of the list, best first (`eg.rank_single_stores`, plain math, same AI cost); the chosen store is option `"U"` on screen 4 | ✅ Done 2026-10-27 |
| 21 | **Pending:** J8E 2X5 (Mont-Tremblant) — better "no store" message suggesting a bigger radius, and/or GeoNames full postal codes (`CA_full`, needs Gustavo's OK to download) | ⏳ To decide |
| 22 | **Pending (optional):** security — max list size, max searches per session, escape product names from épiceries.ca on screen 4, check AI explanation numbers | ⏳ To decide |
| 23 | **Pending (optional):** `*.docx` in `.gitignore`; update README / Word doc / notebook to the name EpicerIA; refresh stores file by hand (`py update_stores.py`) when asked | ⏳ To decide |

---

## 9. Open questions (team must decide)

| # | Question | Assistant's suggestion |
|---|---|---|
| Q1 | How do we pick the right product from search results? | **Partly decided:** Claude API groups results, user clarifies, Claude picks the matching product per chain. Category filter: used since 2026-10-31 for words cut at 600 results (Step 5, category chosen by the AI in Step 4) |
| Q2 | ~~Compare by `price` or `unitPrice`?~~ ✅ **Step 7 (2026-10-21): compare by unit price** (`unitPrice.raw`, includes sales), only in the same unit (the most common one; since 2026-11-01 a tie → the first in alphabetical order, and price ÷ the units written on the package when épiceries.ca has no unit price); in each chain keep the lowest unit price; keep the package price to show. **Step 8 (2026-10-21): options are ranked by the cost of the same quantity** (1 kg / 1 L / 1 unit of each product, from unit prices) **and also show the package total** ("what you pay at the register"). Since 2026-11-01, the quantity written in the list replaces 1 kg / 1 L / 1 unit (50 kg = 500 × 100 g; "24 boîtes" × the usual size of the products found, e.g. 796 ml), and the package total counts the packages to buy (7 bags of 8 kg) when the size agrees with the unit price. | — |
| Q3 | ~~Exact rule for option C?~~ ✅ (2026-10-21) **C = best total with up to 2 stores**; B = up to `MAX_STORES` (3); A = 1 store. Ties: fewer stores, then closer. | — |
| Q4 | Must the user type the list in French? | Yes for the MVP (the API is in French); translation later with AI |
| Q5 | What if a chain has no branch within the radius, or a product is missing? | That chain is excluded; show "missing products" clearly; raise an exception if no store at all |
| Q6 | ~~Which AI?~~ ✅ Website: **Claude Haiku 5.5**, paid with prepaid credit (decided 2026-10-22). Notebook: still Google Gemini (`gemini-flash-latest`) | Website ≈ 0,5 ¢ per 2-product search |

---

## 10. Decision log

| Date | Decision | Why |
|---|---|---|
| 2026-10-20 | Project folder is `C:\Gustavo\EasyGrocery` | Chosen by Gustavo |
| 2026-10-20 | `projectInstructions.md` is the single source of project context | Whole team (and AI) shares the same information |
| 2026-10-20 | Language **Python**; tool **Google Colab** | Easiest for beginners; nothing to install |
| 2026-10-20 | Storage: **Gustavo's Google Drive** for now (GitHub postponed) | Simplest; Colab saves to Drive automatically |
| 2026-10-20 | Only **3 inputs**: location, grocery list, radius | Project restriction; keep it simple |
| 2026-10-20 | Output: **3 shopping options A/B/C**, user selects one | Answers "is a second store worth it?" |
| 2026-10-20 | `MAX_STORES = 3` as a variable | Easy to test with 2 or 4 |
| 2026-10-20 | Location service: **Nominatim**, behind our own functions so Google Maps can be added later | Free now, easy switch later |
| 2026-10-20 | **No backup plan:** errors raise a clear exception | KISS |
| 2026-10-20 | Disclaimer always visible (AI mistakes, prices/availability not exact, credit épiceries.ca) | Honesty + required by épiceries.ca terms |
| 2026-10-20 | Final product is a **website**; our app (not Claude) calls the APIs and calculates | Claude Code is the team's building assistant |
| 2026-10-20 | **Hybrid approach**: our code for location, stores, prices, math; Claude API for language tasks | Exact math and prices + smart understanding of products |
| 2026-10-20 | **Clarify ambiguous items** with the user (all questions on one screen) before calculating | "tomates" can mean cherry, Roma, organic, canned… — compare the same product everywhere |
| 2026-10-20 | Colab notebook skeleton created (titles + explanations, no code yet) | Baby steps; the team sees the whole plan |
| 2026-10-22 | **Stores from a local file** (Step 3): `update_stores.py` downloads ONCE all Maxi/IGA/Super C/Metro/Provigo/Walmart of Québec from Overpass into `data/stores_QC.json` (replaces the file only if the download worked and has > 500 stores). `STORES_PROVIDER = "file"` then reads it (no internet, never busy); the site shows the file date. **Updated by hand** when Gustavo asks (no scheduled task, his choice). ⚠️ First download failed 3× (Overpass 502) → `STORES_PROVIDER` stays `"overpass"` until the file exists | Overpass busy again during Gustavo's test ("Le service de carte… est occupé") |
| 2026-10-27 | New input on screen 1: **Type de trajet** (*unique* / *multiple*, default multiple). *Trajet unique* shows a **ranking of all nearby stores** (complete stores first, then cheapest, then closest; stores missing a product are shown last with "Il manque ici"), not only option A | Many shoppers want one stop; the ranking lets them pick a closer or preferred store, and shows how much more it costs than the cheapest |
| 2026-10-27 | Fix after review: a store **missing a product** looked cheaper (lower total = fewer products) and the AI summary was told "Saving: $X". Now its price is shown small as "X $ pour 1 produit sur 2" under "Ces épiceries n'ont pas toute votre liste", sorted by fewest missing then distance; the AI is told not to compare it; screen 4 says "Pas dans ce magasin" (sold elsewhere) apart from "Introuvable" (nowhere). Ties show "même prix que le moins cher". The chosen store is kept apart from options A/B/C (`chosen_store`) | A price comparison must never compare totals of different product lists |
| 2026-10-28 | Professor guide `EpicerIA_guide_presentation_professeur.docx` (French, 6 pages: what it does, 4 screens, process diagram, technologies, AI role, cost/security, limits, likely questions, glossary) and diagram `EpicerIA_schema_processus.png` (first made 2026-10-27) **updated**: 4 inputs (trip type), step 9 split into *Trajet multiple* / *Trajet unique*, store ranking and incomplete-store rule, stores file of 2026-10-27, 2 new Q&As. Kept local, not in git | Gustavo presents the project's progress to the professor |
| 2026-10-29 | **Precision + speed** (after the IGA milk shown 6,99 $ while iga.ca says 8,79 $). Step 4 separates the product (`search`, e.g. `lait 2%`) from the shopper's `details` (e.g. `biologique`). Step 5 = 1 search per word in all chains (no `store`), plus the spellings `2%`/`2 %` and "noun + detail" (`lait bio`). Steps 6–7 see brand + words of the store link and run in parallel. Step 7 keeps organic products only for an organic kind (Python rule), then takes the **latest price of each chain** from `product` for the 10 cheapest matches + the cheapest per nearby chain; prices older than 30 days are not compared (Super C, with a note). Screen 2 pre-selects the kind with the shopper's details; screen 4 shows brand, reading date and "en rabais". Answers of épiceries.ca and of the AI are remembered 24 h | Every price shown = that chain's latest reading. Real test H3Z 2Y5 (Haiku 5.5): click 1 ≈ 8 s (was ≈ 49 s), click 2 ≈ 15–18 s (was ≈ 18 s), same list again ≈ 0 s; ≈ 0,6 ¢ of AI for 3 products |
| 2026-10-30 | **IGA links + price age** (after Gustavo's test G6V 4Z3, 10 km, trajet unique: 2 IGA links gave "Page not found", 2 IGA products "en rupture de stock"). `store_link()` writes the dots of IGA product links as `%2E` (`béatrice-3.25--…` → `béatrice-3%2E25--…`). Screen 4: a price read more than `OLD_PRICE_WARNING_DAYS` = 7 days ago shows "⚠️ prix relevé le … (il y a N jours) : vérifiez le prix et la disponibilité"; a note under "À payer" says that each store website shows the price and stock of the store chosen on that site. Later options (not done): email to épiceries.ca (B), "search on the store site" link (C); F done the same day (next row) | The broken link comes from épiceries.ca, and fixing it in Python costs nothing. épiceries.ca has no stock data, so we warn instead of hiding products: 19 of 30 sampled IGA readings were more than 7 days old, so a hiding rule would remove most of IGA. Tested with the fake AI (no credit) |
| 2026-10-30 | **Other choices in the same store** (option F, after the "en rupture de stock" of Gustavo's test). Step 7 now keeps, for each product and chain, the next `OTHER_CHOICES` = 2 cheapest products of the same kind (`"others"` in the price table; each product once, even if the AI gives the same id twice). Screen 4 shows them under each product, each with its link: "↳ Si ce produit manque : Lait 2% m.g. (Natrel · 4l, 9,19 $, ⚠️ prix du 22 oct.) ou Lait 2 % (Natrel · 2l, 4,99 $)". The best product and the totals do not change | A shopper who finds a product out of stock gets a replacement of the same kind in the same store. Uses data we already have: no new AI question, no new request to épiceries.ca. Checked with the fake AI on real data (lait 2%, oeufs, pain blanc × 6 chains): same best product in every chain as before |
| 2026-10-31 | **Search the chosen kind when a word is cut at 600** (after Gustavo's test G6V 4Z3, 10 km, trajet unique, "lait, pain, oeufs, pommes de terre, boeuf haché": "Il manque ici : lait" at Maxi and "lait, pain" at Metro, although both sell them). Before Step 7, a word with `MAX_RESULTS_PER_SEARCH` (600) results or more is searched again with the words of the chosen kind (`search_chosen_kind()`): the shortest beginning of the kind that is longer than the label, in both spellings ("Lait 2 %" → `lait 2%` + `lait 2 %`; "Pain blanc tranché" → `pain blanc`); a longer beginning only if that search was cut too. These products come first in the Step 7 list. Words under 600 results do not change | "lait" has ≈ 1 800 results and "pain" > 1 000, and épiceries.ca's order is not by relevance (Walmart soaps and chocolates first): no plain "Lait 2 %" of Maxi or Metro and no sliced white bread of Metro were in the first 600, so the AI never saw them. Raising the cap to 2 000 = ≈ 3× the Step 7 AI cost and more missed ids. Fake AI on real data ("lait, pain, oeufs", G6V 4Z3): Metro 8,23 $, Maxi 8,75 $ and IGA 9,69 $ now complete (same as with the precise words "lait 2%, pain blanc"); oeufs unchanged; the new searches take ≈ 2,7 s the first time, then are remembered 24 h |
| 2026-10-31 | **Search a cut word in its category** (after the live test of the row above with the real AI: screen 2 offered "Lait de vache, Lait de poule, Lait de coco…" and no store had milk). Step 4: the AI also gives the épiceries.ca `category` of each product (the 71 categories of `categories` are added to its instructions; 0 or unknown → `None`). Step 5: a search cut at 600 is done again with `category` (`lait` in 7 Lait = 261 results); we keep those + the products without a category from the first 600 (`category=0` is refused: error 400); if the category has nothing, the normal search stays. Step 5 also returns the cut words (`cut_words`, kept in `st.session_state`), and Step 7 searches them again with the chosen kind even when the category search has fewer than 600 results. Step 6: a new rule asks to name the kinds like stores do ("Lait 2 %", "Lait écrémé", "Pain blanc tranché"), never by origin ("Lait de vache") | épiceries.ca sorts by `updated_desc`, so the first 600 of "lait" (1 607) had only 48 milks named with a fat % or "écrémé", and Step 6 named the kinds from that sample; the precise search of "Lait de vache" (`lait de`, 195) only found coconut milk, eggnog and cheese. Some products have no category: IGA's "Lait 2 %" 4 L carries the 8,16 $ line of IGA, Metro and Walmart; without the Step 7 search, Metro's best milk became 10,29 $. Fake AI on real data (G6V 4Z3, "lait, pain, oeufs, pommes de terre, boeuf haché"): lait 600 → 262 products, milks named with a fat % or "écrémé" 48 → 191; pain 600 → 453 products, white / wheat / multigrain breads 96 → 179; oeufs, pommes de terre and boeuf haché unchanged; the best product of every chain = the same as before (milk 8,16 $ at Maxi, Metro, IGA and Walmart). The category searches add ≈ 4 s the first time (then remembered 24 h). Browser test with the fake AI: IGA 21,49 $ and Metro 29,63 $ complete. Real AI (Haiku 5.5, same list and place): Step 4 categories 7, 44, 9, 1, 17; screen 2 offered "Lait 2 %, Lait 1 %, Lait 3,25 %, Lait écrémé, Lait au chocolat 1 %, Lait évaporé" ("Lait 2 %" pre-selected); screen 3: Metro 19,45 $, Maxi 26,59 $ and IGA 26,99 $ complete (before: no complete store), Walmart 23,00 $ for 3 of 5 (no oeufs, no pommes de terre); milk 8,16 $ in the 4 chains. With nothing remembered: click 1 ≈ 20 s, click 2 ≈ 30 s. AI: 158 k input + 8 k output tokens ≈ 2 ¢ (Haiku 5.5: $0.10 / $0.50 per million tokens) |
| 2026-11-01 | **Walmart eggs and potatoes** (after Gustavo's live test of 79bf469, same list and place: "esta casi bien, pero aun wallmart hay elementos que faltan"). `read_unit_price(line, product)`: when épiceries.ca has no unit price, price ÷ the number of units written in the name, size or link (`units_in_package()`: "12un", "12 ea", "30 compte", "12 oeufs", and "12 ufs" because Walmart's links drop the "œ"), unit `unité`; nothing written → still no unit price. When épiceries.ca has no size, screen 4 shows that number ("30un") instead of "vendu au poids". Step 7 instructions: also the products that are the kind under another store name (e.g. "Pommes de terre tout usage" for "Pommes de terre blanches"), but no canned, frozen or dried version of a fresh product unless the kind says so. A tie between 2 units → the first in alphabetical order (`max(sorted(set(units)), key=units.count)`) | None of the 8 fresh Walmart eggs read 10-29 had a unit price (e.g. "Oeufs great value calibre gros" 4,08 $, link "…-12-ufs"), so Walmart "had no eggs". Walmart sells its common potatoes as "Pommes de terre tout usage Mon marché fraîcheur" (10 lb, 3,94 $), and the real AI only picked its 540 ml cans. The real AI answer of 10-31 for "Pommes de terre blanches" had 10 products in 100 g and 10 cans in 100 ml: `max(set(units), key=units.count)` chose the unit at random (8 processes: 100 g or 100 ml), and with 100 ml Walmart's can ("0.00/100ml" on épiceries.ca) cost 0 $. Fake AI on real data (G6V 4Z3, the 5 products): Walmart eggs found (Great Value 30 at 9,78 $, 0,33 $ per egg), every other best product unchanged; with the 10-31 answer the new version always compares 100 g (8 processes). Browser test with the fake AI: screen 3 Walmart 18,13 $ for 4 of 5 (before: 3 of 5; the fake AI does not know "tout usage"), IGA 21,49 $ and Metro 29,63 $ complete; screen 4 "Oeufs great value gros oeufs blancs 30… · 30un — 9,78 $ · 0,33 $/unité", other choice "calibre gros (12un, 4,08 $)". Real AI (Haiku 5.5, Step 7 only, with the kinds of 10-31): Walmart's "Pommes de terre tout usage" (10 lb, 3,94 $) picked and no can picked; Walmart eggs Great Value 30 at 9,78 $; screen 3: Metro 19,43 $, Walmart 24,23 $ (before: 3 of 5), Maxi 26,55 $, IGA 26,99 $, all 5 of 5; milk 8,16 $ in the 4 chains; Step 7 ≈ 29 s; 87,5 k input + 8,2 k output tokens ≈ 1,3 ¢. Cost measured before building it: product details for eggs 5 → 7, ≈ +0,8 s on click 2 the first time; reading the units takes 3,8 ms for 473 products; the Step 7 instructions grow by ≈ 60 tokens per call (≈ +0,003 ¢ per search) |
| 2026-11-01 | **Quantities of the list** (option B, which includes A; after Gustavo's test J7V 8P7, 2 km, trajet multiple, "24 boîtes de conserve de tomates, 50kg de riz, 12L d'eau": screen 2 mixed fresh and canned tomatoes, and every total was for 1 kg / 1 L / 1 unit). Step 4: the AI also returns `quantity` + `unit` ("kg", "g", "lb", "l", "ml", or "unité" for a number of packages) and keeps "en conserve", "surgelé", "séché" as details; `understand_list()` keeps a quantity only if `read_size()` can read it (else `None`). Step 8: `apply_quantities(price_table, items)` (app.py calls it after Step 7) gives each product of a word with a quantity `"quantity": {"asked", "usual_size", "amount", "packages"}`; `reference_cost()` = unit price × amount (50 kg = 500 × 100 g; "24 boîtes" × the size most products have, e.g. 796 ml); `to_pay()` = packages × price, else max(price, unit price × amount); `package_size()` trusts a size only if price ÷ size ≈ unit price (10 % + 0,5 ¢). Screens: the quantity on screen 2 ("Quel type de « riz » (50 kg) ?"), a new note on screen 3, "🧮 Pour 50 kg : 7 × 12,99 $ = 90,93 $" on screen 4. Step 11 facts give the quantity (same text as before without quantities). Retail prices only (no bulk discount). No new request, except the search of the new detail ("tomates en conserve") | Gustavo: "haz la b" + regression tests. Tests (fake AI, real épiceries.ca data, old 6016bc4 vs new): without quantities, 3 lists (G6V 4Z3 10 km "lait, pain, oeufs, pommes de terre, boeuf haché"; H3Z 2Y5 5 km "lait 2% biologique, oeufs bio"; J7V 8P7 2 km "tomates, riz, eau") give exactly the same Steps 4 to 8, options, ranking and Step 11 facts, and the 4 screens show the same texts (Streamlit AppTest, both trip types); the Walmart and store-link tests still pass. Hand-computed checks of the new functions pass. H3Z 2Y5 "1L lait 2%, 1 douzaine d'oeufs, pain blanc": same products, milk = as before, eggs × 12 (Walmart 7,03 → 10,66 $). Gustavo's list (fake AI): Maxi 119,90 $ (to pay 130,53 $: 24 × 796 ml tomatoes 36,00 $, 7 × 8 kg rice 90,93 $, water ≈ 3,60 $ because Maxi's 24-bottle pack has the size "500ml"), Metro 185,69 $, IGA 242,82 $. The first test showed "1L lait 2%" at Walmart (no size) as 2,00 $ to pay instead of one container at 8,16 $: hence the max(). Browser test with the fake AI: screen 2 "Quel type de « tomates en conserve » (24 unités) ?", « riz » (50 kg), « eau » (12 L); screen 3 Maxi 119,90 $ in A, B and C with the new note; screen 4 "🧮 Pour 24 × 796 ml : 24 × 1,50 $ = 36,00 $", "Pour 50 kg : 7 × 12,99 $ = 90,93 $", water "≈ 3,60 $ (nombre d'emballages inconnu…)", to pay 130,53 $. G6V 4Z3 trajet unique without quantities: IGA 21,49 $, Metro 29,63 $, Walmart 18,13 $ and Maxi 24,15 $ (4 of 5) with the old note, as before. **Real-AI test** (Haiku 5.5, 11 calls, ≈ 2,3 ¢): Step 4 ✅ for 4 lists: Gustavo's → "tomates en conserve" (24 unité, category 29), riz (50 kg), eau (12 l); "1L lait 2%, 1 douzaine d'oeufs, pain blanc" → 1 l, 12 unité, none; no quantity for "lait 2% biologique, oeufs bio" and for "lait, pain, oeufs, pommes de terre, boeuf haché" (same search, details and categories as the real answer of 2026-10-31). Gustavo's list: screen 2 offers only canned tomatoes ("Tomates en dés en conserve" selected first), "Riz blanc", "Eau de source naturelle"; Maxi 119,90 $ (to pay 130,53 $) in A, B and C, as with the fake AI; Metro 185,69 $; IGA "sans riz" (62,82 $): among 584 rice lines, Step 7 did not pick IGA's "Compliments Riz long graines blanches 2 kg" (6,29 $, 0,31 $/100 g), whose name does not say "riz blanc" (not caused by B: same Step 7 question as before; Maxi stays the cheapest). Step 11: "Pour les quantités de votre liste, le total est de 119,90 $, mais il faudra payer 130,53 $ pour les emballages à acheter." |
| 2026-11-02 | **Second chance for an empty store** (option 1, after the real-AI test of the quantities showed IGA "sans riz" at J7V 8P7). `pick_matching_products()` step 5: a nearby chain (not old-only) that got no product of the kind, but has lines in the list, gets one more AI call with only its lines, in parallel (the same `find_matching_products()` question as the first pass, with fewer lines). Same organic rule + a **precooked rule**: `is_precooked()` products ("précuit", "instantané", "instant") are kept only if the first pass picked some for this word. Then `products_to_check(…, [chain])`, product details for the new ids; `add_offers()` (the old step 4 loop, now a helper) adds offers for that chain only. The first pass is unchanged (same questions, same cache) | Gustavo: "SI hazla", then "sube opcion B y haz la opcion 1 tambien". Investigation (saved real picks of 2026-11-01 replayed on 2026-11-02 data, no AI): 1 false missing in 29 store/product pairs (IGA rice: all 79 IGA lines skipped among 584, e.g. "Compliments Riz long graines blanches 2 kg" 0,31 $/100 g), 1 tiny quiet miss (a Walmart white bread 0,42 vs 0,43 $/100 g). Rejected: instructions only (the "another name" rule was already there), a Python word rule (would take "Farine de riz blanc"), always splitting Step 7 per store (more calls, rate-limit risk). Fake-AI tests (`test_second_chance.py`, baseline 3583572): 5 lists give identical results and identical first-pass questions; second chances only for the fake rule's empty chains (G6V Walmart and Maxi potatoes, H3Z Maxi organic eggs), which find nothing more; with the real first-pass picks of 2026-11-01, IGA rice is found (fake: Kim Phat 2 kg, 0,36 $/100 g) and nothing else changes; the Walmart and store-link tests still pass. Real AI, second chance only (1 call, 79 lines, 5 580 + 989 tokens ≈ 0,1 ¢, 5,2 s): it found "Compliments Riz long graines blanches", "Kim Phat Riz Grains longs", "Riz à grain long", but also 7 precooked and instant rices that the first pass had left out everywhere, so IGA's best was "RIz blanc precuit" 400 g at 1 $ (125 bags for 50 kg). 2nd real test with the names picked in the first pass in the question ("Already chosen as this kind in other stores…", 5 810 + 903 tokens ≈ 0,1 ¢): exactly the same 11 picks → hint removed, precooked rule instead (plain Python: free, always the same answer). Tests without AI credit, with the saved real answers of both passes: IGA rice = "Compliments Riz long graines blanches 2 kg" (6,29 $, 0,31 $/100 g, 25 bags = 157,25 $), others Kim Phat and Dainty; IGA trajet unique 217,82 $ instead of 62,82 $ "sans riz"; Maxi 119,90 $ is still the cheapest. If the first pass also picked a precooked rice, precooked rice stays allowed at IGA. The 5 fake-AI lists, the Walmart and store-link tests: unchanged |
| 2026-11-02 | **Unit prices in cents / 0 $**. `read_price_text()` reads épiceries.ca's unit price text: cents become dollars ("49.0Â¢" → 0.49; "Â¢" is "¢" read with the wrong encoding), a text that is not a number → None (then the price ÷ units of the package, or no unit price). `read_unit_price()` keeps 0 $; `add_offers()` skips a chain line of 0 $ | Gustavo's live test (lait 2%, chicken breast, oeufs, apples 2kg, café moulu, bread, yogourt, bananes, bacon, orange juice, saumon, pâtes; G1V 2M2, 5 km) stopped on "Comparer les prix": "could not convert string to float: '49.0Â¢'". Cause: Walmart's "Pâtes spaghetti great value" (1,97 $) has "49.0Â¢/100g" in the search and "0.00/100g" in its detail (a 0 $ winner once the crash is fixed). Also seen: a dog food "1¢/1g". First version also ignored 0 $ in the search, but "0.00" is common there (56 of 600 rices, 17 tomatoes, 35 waters on 2026-11-02) while the detail has the real price; those products were no longer checked (fake-AI regression: J7V 8P7 lists changed) → 0 $ is only skipped in the chain lines. Tests (`test_cent_price.py`, fake AI, baseline 1a4b893): the old code stops with the same error on "lait 2%, oeufs, pain, pâtes" at G1V 2M2, the new one finishes with no unit price ≤ 0; the 5 regression lists give exactly the same results; Walmart and store-link tests pass |
| 2026-11-05 | **Temporary: "🔍 Comment ce prix est calculé" on screen 3** (`app.py` only): an expander under each option card and each store card, with, for each product, unit price × the quantity compared = its cost (`eg.reference_cost`), what is paid in whole packages (`eg.to_pay`), then the total and "à payer". One switch: `SHOW_CALCULATION = True` at the top of `app.py` (False → hidden, nothing else changes) | Gustavo: show how the price is calculated on the screen before the last one, temporarily. The cards of the 3 options are narrow: the quantity and the cost are kept on one line (`white-space: nowrap`). Checked in the browser with the fake AI (no credit): J7V 8P7 multiple and unique (Maxi 36,30 + 80,00 + 3,60 = 119,90 $; Metro 185,69 $), H3Z 2Y5 "1L lait 2%, 1 douzaine d'oeufs, pain blanc" (B = IGA + Walmart, 2,00 + 3,48 + 4,70 = 10,18 $, bread "× 10 (1 kg)") |
| 2026-11-10 | **3 products checked per chain** in `products_to_check()`: the CHECKED_PER_PRODUCT cheapest + the 1 + OTHER_CHOICES cheapest of each nearby chain (was: the cheapest of each chain) | Gustavo (H3Z 2Y5, 2 km, trajet unique): Maxi's "Gros œufs blancs" had no "Si ce produit manque". Cause: our code, only 1 of the 7 Maxi eggs of that kind was checked, and "others" come only from checked products. Measured (fake AI): +5 to +10 product details, +1,6 to +4,2 s on click 2. Fake-AI comparison with 88620da on 6 lists: Maxi eggs (H3Z, G6V) and IGA water (J7V) now have other choices; totals A/B/C unchanged; one best product cheaper (Metro water 0,06 → 0,03 $/100 ml, found among the newly checked); no best product more expensive |
| 2026-11-10 | **Brands: not searched, but said on screen 2.** Step 4 returns the brand written in the list (`brand`); screen 2 shows « ℹ️ Marques non prises en compte : … EpicerIA compare les produits équivalents de toutes les marques » | Gustavo's test (J4K 1N1, 10 km, trajet unique) « Great Value beurre de peanut, Selection fromage cheddar, Sans Nom jus d'orange »: real AI removed the brands (Step 4 rule) and proposed Metro 19,40 $ with other brands, without a word. Decision with Gustavo: the goal is the cheapest equivalent product, so brands stay out of the search; only the notice is added (same AI call, 0 s). Fake-AI tested: brands read, lists without brands unchanged and without notice |
| 2026-11-11 | **Plural details** in `says_details()` (new `without_plural()`): a detail in the plural matches a kind in the singular. Screen 2: with only one kind and no exact match, the notice says « voici le type le plus proche » (not « choisissez ») | Gustavo's live test (G5B 1A1, 5 km): « poulets entiers (2 unités) : Poulet entier ✓ » followed by « Nous n'avons pas trouvé exactement « poulets entiers » : choisissez le type le plus proche », with nothing to choose. Cause: Step 4 gave search "poulets" + detail "entiers", compared letter by letter with "Poulet entier". Result unchanged, only the false notice. Fake-AI + browser tested (0 s, no AI) |
| 2026-11-11 | **New look of the website** (Gustavo: "podrías mejorar la apariencia"). The rules moved from `app.py` to a new file `style.css` (read by `app.py`, sent first). Every screen: logo + name + the **4 steps** (✓ done, green = current) instead of the progress bar; page 56rem wide. Screen 1: "how it works" in 3 steps + the 6 chains. Screen 2: nearby stores as labels. Screen 3: 3 cards of the same height, big price, green frame + "🏆 Meilleur prix" on the cheapest. Screen 4: one block per product (name left, price right, notes under), old-price warning in yellow, total in a green band, map fills its frame. No text of a result and no number changed | Found by looking at the 4 screens: the big prices of the mockup were never big (Streamlit's own rule for `p`, `font-size: inherit`, is stronger than `.eg-price`; our rules now start with `.stMarkdown`); Streamlit pulls the next element 1rem up after a text block (our HTML blocks get the class `eg-block`); a raw `<h1>` gets Streamlit's link icon (we use `<p role="heading">`); `st.html` with a `<style>` is applied late (flash of a screen without style) → `st.markdown`; folium's `_repr_html_()` draws a map 60 % as high as wide → `get_root().render()`. Product names, links and addresses are now escaped (`product_link`). Tested: AppTest old vs new (same prices on 24 screens), browser with the fake AI (desktop + phone) |
| 2026-11-11 | **Other names of a product**: Step 4 also returns `other_names` (2 or 3 other store names of the same product); Step 5 (`search_all_items`) searches them only for a product with no result | Live test (J3Y 5E8): "rib steak" → the AI wrote "steak de côtes" → 0 result on épiceries.ca (exact letters only; "rib steak" 0, "steak de côte" 1, "bifteck de côte" 11) → "aucun produit". Not caused by the new look |
| 2026-11-11 | **Speed**: requests to épiceries.ca now START at least `EPICERIES_PAUSE` (0,3 s) apart (`wait_for_turn`), instead of a 0,5 s sleep after each one. `CHECKED_PER_PRODUCT` stays 10 | Measured (fake AI, J4K 1N1): Step 5 14,7 → 8,7 s and 15,8 → 11,8 s; Step 7 17,6 → 15,0 s and 34,0 → 28,6 s; at most 4 requests in one second (the old sleep let 6 pass when answers were fast). Checking 5 products instead of 10 was tried with the real AI on 3 lists (≈ 5,4 ¢): options A/B/C identical, but Walmart lost its rice at J7V 8P7 → not kept. The API ignores `limit` above 100 |
| 2026-10-22 | Team test failed with **J8E 2X5** (Mont-Tremblant): GeoNames puts the center of zone J8E in the old village (next to a Bonichoix), but the chain stores (Metro 8,8 km, Super C 9,5, IGA Extra 9,6, Maxi 9,6) are in Saint-Jovite → nothing within 2 or 5 km, all 4 found within 10 km. Cause = approximate position (FSA center) in a large rural zone. Options: suggest a bigger radius in the error message; GeoNames `CA_full.csv.zip` (full postal codes, free) for exact positions. |
| 2026-10-22 | ✅ **Stores file downloaded** (5th try): `data/stores_QC.json`, **858 stores** (IGA 286, Metro 184, Maxi 173, Super C 107, Walmart 74, Provigo 34), 405 without address. `STORES_PROVIDER = "file"` is now active. Step 3 takes ~0,25 s (was up to 48 s with Overpass) and finds the same chains as before (H2X 1Y4, J3Y 5E8, H3T 1J4, G1R 4P5 checked). Next update: by hand, `py update_stores.py`, when Gustavo asks |
| 2026-10-22 | **Missing store addresses**: on screen 4, for the stores to visit that have no address in OpenStreetMap, the site asks Nominatim "reverse" (position → nearest address, free, 1 request per store, remembered) and shows "≈ … (adresse approximative)". If Nominatim fails, it still shows "adresse non disponible" (extra info only). Also: 4th download attempt of the stores file failed — overpass-api.de and overpass.private.coffee both timed out while épiceries.ca, Nominatim and Google answered (Overpass servers down, not our connection) | Gustavo's test: Metro showed "address non disponible" |
| 2026-10-22 | Team presentation: `EasyGrocery_presentation_equipe.docx` (French, simple words, 4 pages: problem, 4 screens, 11-step flow, technologies, cost, decisions, lessons, limits, what we ask the team) | Gustavo needs the team's approval |
| 2026-10-22 | **Website AI = Claude Haiku 5.5 for all 4 AI steps** (`AI_PROVIDER` all `"claude"`, `CLAUDE_MODEL = "claude-haiku-5-5"`, effort `low`). Paid with **prepaid credit, no auto-reload** (cannot overspend). Gemini and Groq stay in the code as options. Step 7 now also tells the AI which kinds are NOT wanted (from Step 6) | Best Step 7 quality in our tests, no 503, ≈ 0,5 ¢ per 2-product search (≈ 1 000 searches for 5 $) |
| 2026-10-21 | ~~Mixed AI in the website~~ (replaced 2026-10-22, see above) — (`easygrocery.py`): `AI_PROVIDER` is a dictionary per step → **Groq (gpt-oss-120b) for Steps 4, 6, 11; Gemini for Step 7**. All AI steps go through `ask_ai(step, ...)`; `missing_ai_keys()` checks both keys. Notebook still Gemini only | Groq: fast, no 20/day limit, but 8 000 tokens/minute (too small for Step 7). Gemini only for Step 7 → 2 Gemini requests per search with 2 products (≈10 searches/day) instead of 6, and fewer 503 |
| 2026-10-21 | **Postal code → GeoNames file** (`LOCATION_PROVIDER = "geonames"`, `data/geonames_CA.txt`, CC-BY 4.0, credit shown in the site and README). Approximate: center of the first 3 characters (FSA). geocoder.ca and Nominatim stay available | geocoder.ca's free version blocked us the same day ("74 requests"). The file has no limit, no internet, never "busy". Error vs exact position: J3Y 5E8 ≈ 1.6 km, H2X 1Y4 ≈ 0.3 km. GeoNames also offers `CA_full.csv.zip` (full postal codes) — not downloaded (not asked) |
| 2026-10-21 | ~~Postal code service = geocoder.ca~~ (replaced the same day, see above) (`LOCATION_PROVIDER = "geocoder_ca"`, in the notebook and `easygrocery.py`). Nominatim stays available as an option. Stores still come from Overpass | Nominatim did not find `J3Y 5E8` (nor `J3Y`); OpenStreetMap only has part of Canada's postal codes. geocoder.ca found it (Saint-Hubert). Used as the main service, not as a backup (no-backup rule) |
| 2026-10-21 | **Website in French**; **README in French** (team names left blank for the team to fill) | Users are in Québec; product names are already French; course deliverable in French |
| 2026-10-21 | Website code = 2 new files: **`easygrocery.py`** (the functions, copied unchanged from the notebook) + **`app.py`** (the Streamlit screens). The notebook stays as the explained document. Rule: when a function changes, change it in `easygrocery.py` | One copy of the logic for the website; the notebook keeps its teaching value |
| 2026-10-21 | Keep the AI design as it is (**Gemini Flash, one request per product** in Steps 6–7) — no Flash-Lite, no grouping. To save the 20 requests/day: test with **Part 2 only**; Claude Code does not spend quota on tests without asking first. Gustavo is considering a **paid API** for more tests | Quality first: grouping Step 7 or a smaller model would probably lower the quality of the product matching |
| 2026-10-21 | AI = **Google Gemini, free tier** (`gemini-flash-latest`), key in Windows variable `GEMINI_API_KEY`. Replaces the Claude API in the plan (sections 5, 6b: read "Claude API" as "the AI") | Free, no credit card, Gustavo already has a working key. (Claude Opus 5.5 was considered first, but it needs a paid account) |
| 2026-10-20 | Work **locally** for now (Python 3.12 + Jupyter on Gustavo's computer); Drive/Colab later | Simpler to start; Claude Code edits the files directly |

---

## 11. Things we learned (log)

| Date | What we learned |
|---|---|
| 2026-10-20 | The real API is **epiceries.ca** (with an s). Free, no key. Docs: https://epiceries.ca/developers |
| 2026-10-20 | épiceries.ca gives prices per **chain** (6 chains), **no store locations** → need OpenStreetMap to find nearby branches. |
| 2026-10-20 | Search is word-based and **in French**: `spinach` finds ~nothing; `tomate` also returns soup and sardines. |
| 2026-10-20 | API has 71 categories (e.g. 1 = Légumes, 2 = Fruits) that can filter search results. |
| 2026-10-20 | Prices are updated about weekly; we must credit épiceries.ca. |
| 2026-10-20 | Nominatim gives coordinates only; **Folium** can draw the map for free. |
| 2026-10-20 | A Colab notebook stores the code itself; auto-saved in Drive, downloadable as `.ipynb` / `.py`. |
| 2026-10-20 | The price comparison (options A/B/C) is plain math — no AI needed. |
| 2026-10-20 | The Claude API alone cannot find locations, stores or prices; it needs tools that we code. Best used for language tasks (understand the list, pick products, explain results). Paid per use; needs a secret API key. |
| 2026-10-20 | Gustavo's Anaconda install is broken → installed Python 3.12 with `winget`. Run it with `py` (typing `python` opens the Microsoft Store). |
| 2026-10-20 | Searching `tomates` at Maxi returns 20 products: soups, tortillas, juice, tuna… and real tomatoes (Roma, en grappes). Confirms we need the AI to pick. |
| 2026-10-22 | **Claude Haiku 5.5 test** (paid, prepaid credit, key `ANTHROPIC_API_KEY`, effort `low`), with the new Step 7 question ("NOT these other kinds: …", kinds from Step 6). **Step 7 ✅**: épinards frais Provigo 0,47 / Metro 1,75 / IGA 1,40 = reference; tomates rouges: Metro "en vigne" 0,61, IGA "en grappe" 0,44, Maxi "sur vigne rouge" 0,44 → all real red tomatoes (3.8 Flash had missed them); no Roma, no canned, no baby spinach. Only doubtful pick: Maxi "Épinards à feuilles entières (300 g)" (fresh or frozen?). Steps 4, 6, 11 ✅ (Step 4: `lait 2%` and `œufs` kept; Step 6: "Tomates rouges" first). **Real cost for a 2-product search: ≈ 0,5 cent** (Step 7 = 0,32 ¢; Steps 4+6+11 = 0,16 ¢); ~2 s per small call, ~6 s per Step 7 call. |
| 2026-10-22 | Same moment: **Gemini 3.6 Flash and 3.5 Flash also 503**. So all free Flash models were saturated together (only Flash Lite answered the day before) → a fallback list between Flash models would not have helped. |
| 2026-10-22 | Gustavo's website test (new Gemini key in a new project): Groq part OK, Step 7 on Gemini 3.8 Flash → **503 high demand**. Quality test of **Gemini 3.7 Flash** for Step 7 → also **503** at the same moment (no result). A second key does not help against 503 (the model is saturated for everyone); rotating keys across projects to add free quota may break Google's terms → not recommended. |
| 2026-10-21 | ✅ **First full website run** (Claude Code, browser): J3Y 5E8, 5 km, `épinards, tomates`; Step 7 temporarily on Gemini 3.5 Flash Lite (3.8 Flash quota used up), then set back to `gemini-flash-latest`. All 4 screens work: 5 stores (IGA 0,6 km, Super C, Maxi, Walmart, Metro), Groq kinds, options A 10,10 $ / B = C 8,90 $ (IGA + Maxi), list, map, French AI explanation. Found and fixed: prices lost their "$" on screen 4 (Streamlit reads text between two "$" as math) → `money()` writes `&#36;`. As expected, Flash Lite picked wrong products (baby spinach for "Épinards frais", canned 796 ml tomatoes for "Tomates fraîches entières"). |
| 2026-10-21 | Google AI Studio quotas (free): **Gemini 3.8 Flash = 5 RPM, 250K TPM, 20 RPD** (22/20 used today → exhausted until tomorrow); **Gemini 3.5 Flash Lite = 15 RPM, 250K TPM, 500 RPD**. Step 7 quality test with 3.5 Flash Lite (2 requests), choices "Épinards frais" / "Tomates rouges": **❌ worse** — it took "Jeunes épinards" (baby spinach, a different kind) at IGA and Maxi, and "Tomates Roma" as "Tomates rouges" at Maxi; missed Metro's "Sac d'épinards". It did include some valid red tomatoes on the vine that 3.8 Flash had missed. Conclusion: do not use Flash Lite for Step 7. |
| 2026-10-21 | Mixed test: Groq Steps 4 and 6 ✅ (0.9 s, 1.4 s, 15.8 s); Step 7 on Gemini ❌ 503 "high demand" again → full mixed run not verified yet. Groq's first tomato kind is "Tomates entières" (ambiguous: fresh or canned whole?) where Gemini said "Tomates rouges". Gemini Flash models available with our key: 2.5-flash, 3.5-flash, 3.6-flash, 3.7-flash, 3.8-flash (= flash-latest), + lite versions; each model has its own free quota. |
| 2026-10-21 | **Groq test (gpt-oss-120b, free tier)**: Step 4 ✅ (`épinards`, `tomates`, ~2 s); Step 6 ✅ but different labels (épinards: "frais", "hachés surgelés"; tomates: "entières", cerises, Roma, en dés, séchées, en conserve — no "Tomates rouges"); **Step 7 ❌ blocked**: free tier = **8 000 tokens per minute**, and Groq counts prompt + max answer: the épinards request asked 12 491 tokens (error 413 `rate_limit_exceeded`). "tomates" (446 products) would be ~3× bigger. Groq models in our account: gpt-oss-120b, gpt-oss-20b, qwen3.8-27b (+ voice/safety models). |
| 2026-10-21 | geocoder.ca: free, no key, JSON with `latt`/`longt`; unknown code → `"error"` (code 008); throttles quickly (429 even at 1 request / 1.5 s during tests; "max 2 per sec", daily limit, see geocoder.ca/pricing). 1 request per search is fine. Near `J3Y 5E8` (5 km): Maxi, IGA, Super C, Metro, **Walmart**. |
| 2026-10-21 | Website: Streamlit re-runs the whole script after every click → every result and AI answer is saved in `st.session_state` (no repeated API calls). Map shown with `st.iframe` (`st.components.v1.html` is deprecated). Theme in `.streamlit/config.toml`. On Streamlit Cloud the key will come from `st.secrets`. Overpass was busy (502/504) several times today and once took 48 s. |
| 2026-10-21 | ⚠️ **Gemini free tier: only 20 requests per day** for `gemini-flash-latest` (= `gemini-3.8-flash`); error `429 RESOURCE_EXHAUSTED`. One EpicerIA run uses 2 × (number of products) + 2 requests (Steps 4, 6, 7, 11) → about 3 runs/day with 2 products. Quota is per model: `gemini-flash-lite-latest` (`gemini-3.5-flash-lite`) still answered. To decide: switch model and/or group the requests of Steps 6–7 (1 request per step instead of 1 per product). |
| 2026-10-21 | `unitPrice.value` and `unitPrice.raw` can differ: `raw` uses the current (sale) price, e.g. 142 g for $1 → raw `0.70/100g`, value 2.11 → we use `raw`. Some products are priced per `unité` (e.g. spinach bunch) and cannot be compared with per-100 g ones. Gemini's matching varies a bit between runs (e.g. "Tomates rouges en grappe" sometimes included, sometimes not) → known limit, AI disclaimer. |
| 2026-10-21 | épiceries.ca search details: exact letters (Maxi `œufs` vs IGA `oeufs` → search both spellings); max 100 results per call, more pages with `offset` (we read up to 300). **Super C returns 0 products for everything** (`lait`, `pain`, `tomates`…) → in practice Super C is never compared. Step 5 for 2 words × 5 chains ≈ 20 s. |
| 2026-10-21 | Overpass test (5 km around H2X 1Y4): 161 shops; our 5 chains found (Provigo 0.19 km … Maxi 1.69 km), **no Walmart**. Many stores have **no address** in OpenStreetMap (coordinates only). Overpass sometimes answers **502 (busy)** → wait 1 minute and retry. |
| 2026-10-21 | Same kind of product comes in very different sizes between chains (e.g. `340g` box, `3l` basket, sold by weight with size `None`). épiceries.ca gives `unitPrice` = `{"value": 0.99, "unit": "100 g"}` → a ready-made way to compare quantities (see Q2). |
| 2026-10-20 | **Gemini free API works** with épiceries.ca: it picked plain tomatoes from the 20 results (`test_gemini_epiceries.py`, model `gemini-flash-latest`, key in `GEMINI_API_KEY`). |
| 2026-10-29 | épiceries.ca search finds the exact letters **in that order**: `lait 2% biologique` → 0 products, `lait biologique` → 11, `lait 2%` → 9 but with `lait 2 %` → 31. `store=X` only returns products whose cheapest chain is X, so 1 plain search = the 6 chain searches. The search price can be an ended sale (7 of 18 products in one test); `product` gives each chain's latest reading with its date. Super C's latest readings are from 2026-08-29. Walmart's egg lines are broken (size "18g", unit price per 100 g, dates of 2025). `count` = size of the page, not a total; the catalogue is ≈ 100 000 products (estimate). With brand + link words, the AI questions of Steps 6–7 are ≈ 2× longer (35 k → 69 k characters for milk, eggs, bread). |
| 2026-10-29 | **Real AI test of the new version** (Haiku 5.5, H3Z 2Y5, `1L lait 2%, 1 douzaine d'oeufs, pain blanc` + `lait 2% biologique`): Step 4 ✅ (`lait 2%` + details `["biologique"]`); organic list ✅ (6 organic milks only, Natrel bio found through its link); regular milk ✅ 23 products, 0 organic, 8,16 $ / 4 L in every chain. **Bug found and fixed:** for `lait 2%` (no details) the AI once put "Lait 2 % biologique" first → it was pre-selected. Fix: the question now says `Details asked by the shopper: none` + a Python rule (never pre-select an organic kind that was not asked). Known limit: Step 7 choices still vary between runs (bread: 7 products kept, then 3 → IGA 4,99 $ then 7,99 $; eggs "Gros œufs blancs" once left out Sans Nom "Gros œufs de catégorie A"). Cost ≈ 0,6 ¢ per 3-product search (Step 6 ≈ 18 k tokens, Step 7 ≈ 22 k in + 3–4 k out). |
| 2026-10-30 | **IGA links and stock** (Gustavo's test G6V 4Z3). iga.ca answers "Page not found" when the product part of the link has a plain dot (`béatrice-3.25--de-matières-grasses-lait-1-l`) and opens the page with `%2E` (checked on 6 products). 19 of 282 IGA links (7 %) in épiceries.ca have a dot; Maxi, Metro, Provigo and Walmart had 0. Python `requests` turns `%2E` back into a dot and iga.ca answers 403 to scripts → test such links in a browser (Streamlit keeps `%2E` in the link). iga.ca shows the price and stock of the store chosen on its site (default: IGA Atwater, Montréal), not of the shopper's store; switching to a Lévis store did not work with only the necessary cookies. IGA readings seem weekly (Thursdays 10-22 and 10-29). His 3 products "en rupture" had their last IGA reading on 10-22; small sample at IGA Atwater: 5 of 6 products read on 10-22 were out of stock, 0 of 3 read on 10-29. The eggs' 3,49 $ sale (read 10-22) had ended (iga.ca: 4,19 $). Potatoes: épiceries.ca 1,88 $ (sale, read 10-29) vs 4,99 $ at IGA Atwater (regional sale? not checked) |
| 2026-10-30 | épiceries.ca product detail: each chain appears at most once per product (28 products checked: 8 milks 2 %, 20 large eggs). For one kind, a chain usually has several products with a recent price (lait 2 %: IGA 5, Metro 5, Provigo 6; gros œufs: IGA 10, Maxi 3), so screen 4 can show other choices. Markdown links work inside our small grey note (`<span class='eg-note'>[name](link)</span>`) |
| 2026-10-31 | épiceries.ca search results are **not sorted by relevance**: for "lait", the first ones are Walmart soaps "lait et miel", milk chocolate and "laitue". General words have many results ("lait" ≈ 1 800, "pain" ≈ 1 100–1 500; "oeufs" 123, "pommes de terre" 350); a more precise word finds the plain products ("lait 2 %" 22, "lait 2%" 9, "pain blanc" 48). Freshness the same day (24 product lines per chain): Maxi, Provigo, Walmart and Metro mostly read 10-29; IGA mostly 10-22 or 10-17 (1 of 24 from 10-29); a search with `store=superc` returns 0 products (last Super C lines Jul–Aug 2026). Many Walmart eggs have no unit price (`unitPrice` empty), so they cannot be compared |
| 2026-10-31 | Why: the API docs say `search` sorts by **`updated_desc`** by default (last updated first; also `price_asc`, `price_desc`). The **`category`** filter cuts general words well: `lait` 1 607 → 261 in 7 Lait (64 of the 77 regular milks; 9 others have no category, Walmart 5 and IGA 4, and 4 are in 15 lactose-free); `pain` 1 154 → 452 in 44 Pain (69 of 79 breads). Products without a category have `category` 0, and `category=0` gives error 400. One product line can carry the best price of several chains (IGA's uncategorized "Lait 2 %" 4 L: 8,16 $ at IGA, Metro and Walmart). Live test with the real AI (66b9d9d): from the first 600 of "lait", Step 6 offered "Lait de vache, Lait de poule, Lait de coco, Lait au chocolat, Lait de chèvre, Lait de soja" |
| 2026-11-01 | Walmart on épiceries.ca: the 8 fresh Walmart eggs read 10-29 have no `unitPrice` and almost no `size` (one "3l", read from "omega 3"); the number of eggs is often only in the link ("great-value-calibre-gros-12-ufs": Walmart's links drop the "œ"). Walmart names its common potatoes "Pommes de terre tout usage" (Mon marché fraîcheur, 10 lb). Some Walmart lines have a unit price of 0,00 (canned "Pommes de terre blanches entières" Great Value "0.00/100ml", several snacks "0.00/100g"). With a tie, `max(set(...), key=...)` depends on Python's hash seed, which changes at every start (`PYTHONHASHSEED`) |
| 2026-11-01 | épiceries.ca sizes (≈ 1 900 search results for 8 words): "Ng", "Nml", "N.Nkg", "Nl", "Nlb", "NxNml" (e.g. "12x500ml"), "Nun", "Nea", "N oeufs"; 304 had no size. Unit-price units: 100g, 100ml, unité (and 2 × "1g"). The unit price is rounded to the cent (8 kg at 12,99 $ → 0,16 $/100 g, really 0,162). The size can be the size of ONE item of a pack: Maxi's 24 bottles of water at 3,29 $ have the size "500ml" (unit price 0,03 $/100 ml, so 12 L) |
