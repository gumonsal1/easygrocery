# app.py — the EpicerIA website (Streamlit), in French (project first called "EasyGrocery")
#
# What: the 4 screens of the approved mockup:
#   1. "Accueil"      — the inputs (postal code zone, radius, trip type, grocery list)
#   2. "Précisions"   — which kind of each product (all questions on one screen)
#   3. "Vos 3 options" — options A, B, C as cards ("trajet multiple")
#      or "Vos magasins" — every nearby store, best first ("trajet unique")
#      (temporary: "Comment ce prix est calculé" under each total, see SHOW_CALCULATION)
#   4. "Votre liste"  — shopping list per store + map + AI explanation
# How:  all the logic comes from easygrocery.py (import easygrocery as eg).
#       This file only shows screens and remembers the results.
#       The look (sizes, cards, the 4 steps) is in style.css; the colors in .streamlit/config.toml.
# Run:  py -m streamlit run app.py
#
# Important Streamlit idea: the WHOLE script runs again after every click.
# So every result (and every AI answer!) is saved in st.session_state,
# otherwise we would call épiceries.ca and Gemini again at each click.

import html
import math
import os
import re
from datetime import date
from pathlib import Path

import streamlit as st

# On Streamlit Community Cloud the keys are in "Secrets" (not in Windows).
# Copy them to the environment BEFORE importing easygrocery (which reads them).
try:
    for key_name in ["ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY"]:
        if key_name in st.secrets:
            os.environ[key_name] = st.secrets[key_name]
except FileNotFoundError:
    pass  # on our computer there is no secrets file: the key comes from Windows (setx)

import ads  # noqa: E402  (the fake ads, see SHOW_ADS)
import easygrocery as eg  # noqa: E402  (must come after the key is ready)


# =====================================================================
# Page setup, texts and small helpers
# =====================================================================

APP_NAME = "EpicerIA"  # name shown to users (renamed from "EasyGrocery" on 2026-10-22)

st.set_page_config(page_title=APP_NAME, page_icon="🛒", layout="centered")

# Must always be visible (project rule + épiceries.ca terms)
DISCLAIMER = (
    "Projet étudiant · prix indicatifs d'épiceries.ca et des circulaires de la semaine (Economilk), "
    "erreurs ou retards possibles · disponibilité en magasin non garantie · "
    "cette application utilise l'IA, et l'IA peut se tromper · vérifiez toujours en magasin. "
    f"{APP_NAME} n'est affilié à aucune épicerie."
)

# Screen 1, under the search button: what we do with the data (text of the team, 2026-11-23). The details are in
# the privacy policy, opened by the link « Politique de confidentialité » (the team can edit that file).
PRIVACY_NOTICE = (
    "Nous utilisons la zone de votre code postal (ex. « H2X ») pour repérer les magasins près de vous. "
    "Aucun compte ni nom n'est demandé. Vos données sont conservées temporairement, puis supprimées. "
    "Le texte de votre liste est analysé par l'IA Claude (Anthropic, hors Québec), qui peut le conserver "
    "jusqu'à 30 jours."
)
PRIVACY_POLICY_FILE = Path(__file__).with_name("politique_confidentialite.md")

OPTION_TITLES = {"A": "Un seul magasin", "B": "Le moins cher", "C": "Équilibré (2 magasins max)",
                 "U": "Trajet unique"}  # "U" = the store chosen on the "Vos magasins" screen
SHORT_TITLES = {"A": "Un seul magasin", "B": "Le moins cher", "C": "Équilibré"}  # « ✓ L'option C · Équilibré donne… »
TRIP_TYPES = {"multiple": "🗺️ Trajet multiple (jusqu'à 3 magasins)", "unique": "🏪 Trajet unique (1 magasin)"}
STEPS = ["Accueil", "Précisions", "Comparaison", "Votre liste"]  # the 4 steps drawn at the top of every screen
STEP_NUMBERS = {"form": 1, "clarify": 2, "options": 3, "stores": 3, "result": 4}  # the step of each screen

# Temporary (2026-11-05, asked by Gustavo): screen 3 shows how each total is calculated, product
# by product (see show_calculation). False → hidden again, nothing else changes.
SHOW_CALCULATION = True

# Demo (2026-11-23, asked by Gustavo): FICTIONAL ads, to show where ads could go on the site (ads.py, ads.css):
# one tall ad on each side of the page on every screen (wide screens only, see SIDE_ADS), and one ad in the
# page: under the form of screen 1 (small screens only), above the questions of screen 2, under the options of
# screen 3, under the map of screen 4. False → no ads at all, nothing else changes.
SHOW_ADS = True
# The ads on the sides (left, right) of each screen: never the ad that is already in the page of that screen
SIDE_ADS = {"form": ("pasta", "cereal"), "clarify": ("pasta", "cereal"), "options": ("pasta", "milk"),
            "stores": ("pasta", "milk"), "result": ("milk", "cereal")}

# The "modern" look of the mockup (big prices, cards, the 4 steps): the rules are in style.css,
# the file next to this one. They are sent first, so that the screen is never drawn without them.
css = Path(__file__).with_name("style.css").read_text(encoding="utf-8")
if SHOW_ADS:
    css += Path(__file__).with_name("ads.css").read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def money(amount):
    """French money format: 19.5 → "19,50 $"."""
    # "&#36;" is the "$" sign written as HTML: Streamlit reads text between two "$"
    # as a math formula, so a plain "$" would make prices disappear.
    return f"{amount:,.2f}".replace(",", " ").replace(".", ",") + " &#36;"


def no_math(text):
    """Same as above for any text (e.g. the AI explanation): show "$" as a normal sign."""
    return text.replace("$", "&#36;")


def km(distance):
    """French km format: 0.52 → "0,5 km"."""
    return f"{distance:.1f}".replace(".", ",") + " km"


def french_address(store):
    """OpenStreetMap sometimes has no address; then we show the nearest one (marked "≈")."""
    if store["address"] == "address not available":
        return "adresse non disponible"
    if store.get("approximate_address"):
        return f"≈ {store['address']} (adresse approximative)"
    return store["address"]


MONTHS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def french_date(iso_date):
    """French short date: "2026-10-22" → "22 oct."."""
    year, month, day = iso_date.split("-")
    return f"{int(day)} {MONTHS[int(month) - 1]}"


def days_ago(iso_date):
    """How many days ago a date was: "2026-10-22" → 8 (on 2026-10-30)."""
    return (date.today() - date.fromisoformat(iso_date)).days


def product_link(product):
    """The name of a product as a link to its page on the store's website (opens in a new tab).
    html.escape: the name and the link come from épiceries.ca, we show them as plain text (safety)."""
    name = no_math(html.escape(product["name"]))
    if not product.get("link"):
        return f"<b>{name}</b>"
    return f'<a href="{html.escape(product["link"])}" target="_blank" rel="noopener noreferrer">{name}</a>'


# The flyer of the week on each chain's website (2026-12-03, asked by Gustavo): Economilk gives the chain of a
# flyer deal but no product page, so screen 4 links « circulaire Maxi » to the chain's flyer. Each address was taken
# from the menu of the chain's own site and opened on 2026-12-03. Walmart is not here: its site answered our browser
# with an identity check (anti-robot), so its page could not be opened; its flyer products keep « circulaire »
# without a link.
FLYER_PAGES = {"maxi": "https://www.maxi.ca/fr/print-flyer", "provigo": "https://www.provigo.ca/fr/print-flyer",
               "metro": "https://www.metro.ca/circulaire", "superc": "https://www.superc.ca/circulaire",
               "iga": "https://www.iga.ca/fr/circulaire"}


def flyer_link(chain):
    """« circulaire Maxi » as a link to the chain's flyer of the week (new tab), or « circulaire » without a link."""
    if chain not in FLYER_PAGES:
        return "circulaire"
    return (f'<a href="{html.escape(FLYER_PAGES[chain])}" target="_blank" rel="noopener noreferrer">'
            f'circulaire {eg.CHAIN_NAMES[chain]}</a>')


def price_text(product):
    """The price of a product: "4,99 $", or "5,44 $/lb" when a flyer price is for a weight (meat, cheese…)."""
    return money(product["price"]) + (f"/{product['per']}" if product.get("per") else "")


def flyer_notes(product):
    """The notes of a flyer deal (Economilk, 2026-11-21): « prix membre » (a price with the card Scène+, metro&moi
    or PC Optimum, kept by Gustavo's decision) and "2 pour 5,00 $" (the price shown is the price of one)."""
    notes = ""
    if product.get("member"):
        notes += ' · <span class="eg-badge eg-grey">prix membre</span>'
    if product.get("multi"):
        count, total = product["multi"]
        notes += f" · {count} pour {money(total)}" if total else f" · rabais à l'achat de {count}"
    return notes


def brand_and_size(product):
    """The brand (only if the name does not say it already) and the size, e.g. "Natrel · 2l"."""
    size = product["size"] or "vendu au poids"
    brand = product.get("brand") or ""
    if brand and brand.lower() not in product["name"].lower():
        return f"{html.escape(brand)} · {size}"
    return size


UNIT_TEXTS = {"l": "L", "unité": "unités"}  # how the screens write the unit of a quantity (kg, g, lb, ml stay)


def number_text(number):
    """French number: 1.5 → "1,5", 24.0 → "24"."""
    return f"{number:g}".replace(".", ",")


def asked_text(number, unit):
    """A quantity of the list, in French: (50.0, "kg") → "50 kg", (1.5, "l") → "1,5 L", (24.0, "unité") → "24 unités"."""
    if unit == "unité" and number == 1:
        return "1 unité"
    return f"{number_text(number)} {UNIT_TEXTS.get(unit, unit)}"


def compared_text(quantity):
    """The quantity compared for a product (see eg.apply_quantities): "50 kg", or "24 × 796 ml" for
    24 cans of the size most stores sell."""
    number, unit = quantity["asked"]
    if quantity["usual_size"]:
        size, base = quantity["usual_size"]  # e.g. (796.0, "ml"), (1890.0, "ml") → "1,89 L"
        if size >= 1000:
            size, base = size / 1000, "kg" if base == "g" else "l"
        return f"{number_text(number)} × {asked_text(round(size, 3), base)}"
    return asked_text(number, unit)


def size_text(amount, base):
    """A size in French: (2400.0, "g") → "2,4 kg", (156.0, "g") → "156 g", (1500.0, "ml") → "1,5 L",
    (500.0, "ml") → "500 ml", (30, "unité") → "30 unités"."""
    if base != "unité" and amount >= 1000:
        return asked_text(round(amount / 1000, 3), "kg" if base == "g" else "l")
    return asked_text(round(amount, 1), base)


def taken_home(product):
    """What the shopper takes home for a product of screen 3: (number of units, size of one unit, base unit) for
    ALL its packages (see eg.package_content and eg.to_pay), e.g. 2 packs of 12 × 200 g → (24, 200.0, "g").
    None if we do not know it (see eg.package_content), or for a quantity whose packages we cannot count."""
    content = eg.package_content(product)
    quantity = product.get("quantity") or {}
    if content is None or (quantity.get("amount") and not quantity.get("packages")):
        return None
    count, size, base = content
    return count * (quantity.get("packages") or 1), size, base


def sold_in_units(word):
    """True if a nearby store sells this product in a pack of several units (e.g. 12 × 200 g): screen 3 then counts
    the units in every store (« 12 unités de 200 g » / « 1 unité de 156 g »); otherwise it gives the size (« 8 kg »)."""
    contents = (eg.package_content(p) for p in st.session_state.price_table[word].values() if p is not None)
    return any(content and content[2] != "unité" and content[0] > 1 for content in contents)


def content_text(content, in_units):
    """(12, 200.0, "g") → "12 unités de 200 g"; (1, 156.0, "g") → "1 unité de 156 g" if in_units, else "156 g";
    (30, 1.0, "unité") → "30 unités" (e.g. eggs)."""
    count, size, base = content
    if base == "unité":
        return size_text(count, "unité")
    if count == 1 and not in_units:
        return size_text(size, base)
    return f"{count} unité{'s' if count > 1 else ''} de {size_text(size, base)}"


def format_line(option):
    """Screen 3, under the amount to pay of a list of ONE product: what you take home, « pour 12 unités de 200 g »,
    « pour 1 unité de 156 g », « pour 8 kg ». "" when we do not know it (see eg.package_content: we never guess a
    number of units) and for several products (screen 4 gives each one).
    Why (asked by the team, 2026-11-27): « on peut dire 9.97 pour 12 unités vs 1.49 pour une unité ? À l'étape 4
    on voit 12x200g, mais on devrait voir ça un peu plus tôt »: next to the 🏆, 9,97 $ looked dearer than 1,49 $."""
    if len(option["items"]) != 1:
        return ""
    word, (chain, product) = next(iter(option["items"].items()))
    content = taken_home(product)
    if content is None:
        return ""
    return f'<p class="eg-units">pour {content_text(content, sold_in_units(word) or content[0] > 1)}</p>'


# The small amount of screen 3 for a list of ONE product without quantity: what it really is (eg.REFERENCE_QUANTITY)
COMPARISON_NAMES = {"100g": "Prix au kilo", "100ml": "Prix au litre", "unité": "Prix à l'unité"}


def comparison_label(option):
    """The name of the small amount of screen 3, the one that ranks the stores (asked by the team, 2026-11-27:
    « Comparaison » said nothing to a shopper): « Prix au kilo » / « Prix au litre » / « Prix à l'unité » for a
    list of ONE product without quantity, « À quantité égale (2 kg) » for one product with a quantity, else
    « À quantité égale » (the note under the cards says for which quantities, see compared_note)."""
    if len(option["items"]) == 1:
        (chain, product), = option["items"].values()
        quantity = product.get("quantity") or {}
        if quantity.get("amount"):
            return f"À quantité égale ({compared_text(quantity)})"
        if product["unit"] in COMPARISON_NAMES:
            return COMPARISON_NAMES[product["unit"]]
    return "À quantité égale"


def price_lines(option):
    """Screen 3, option 2 chosen by the team (2026-11-23): the amount to pay BIG (the same as « À payer » on
    screen 4), the fair comparison small (the options are still ranked by it). Since 2026-11-27: under the big
    amount, what you take home for a list of one product (see format_line); the small amount has a plain name
    (see comparison_label)."""
    return (f'<p class="eg-price">≈ {money(option["package_total"])} <small>à payer</small></p>{format_line(option)}',
            f'<p class="eg-compare">{comparison_label(option)} : {money(option["total"])}</p>')


def best_costs_more_note(best, cheap):
    """Screen 3 (trajet unique), on the 🏆 store when another store with the whole list costs LESS at the cash
    register (asked by the team, 2026-11-27): why, in money, e.g. « 💡 Plus cher aujourd'hui, mais pour 12 unités :
    chez Metro, 12 unités coûteraient 17,88 $ (12 × 1,49 $). » For a list of several products, about the product
    that makes most of the difference at the cash register without being dearer here for the same quantity
    (« mais « kraft dinner » est pour 12 unités : … »).
    The same number of units only when the other store sells single units that are not bigger (6 cans of 355 ml
    are not 1 bottle of 2 L); otherwise the same amount, in whole packages there (« mais pour 8 kg : chez Metro,
    8 kg coûteraient 19,96 $ (4 × 4,99 $) »). No number when we do not know the packages (see eg.package_content)
    or when that number would not cost more there. HTML (the product name is escaped here)."""
    one = len(best["items"]) == 1
    # The product that explains it: dearer here at the cash register, but not dearer here for the same quantity
    words = [word for word, (chain, here) in best["items"].items() if word in cheap["items"]
             and eg.to_pay(here) > eg.to_pay(cheap["items"][word][1]) + 0.005
             and eg.reference_cost(here) <= eg.reference_cost(cheap["items"][word][1]) + 0.005]
    if not words:  # e.g. dearer here at the cash register because of a product that is dearer here anyway
        return "💡 Plus cher aujourd'hui à la caisse, mais le moins cher à quantité égale."
    word = max(words, key=lambda w: eg.to_pay(best["items"][w][1]) - eg.to_pay(cheap["items"][w][1]))
    here, there = best["items"][word][1], cheap["items"][word][1]
    what = "" if one else f" « {html.escape(word)} »"  # the product, when the list has several
    bigger = "le format est plus grand" if one else f"« {html.escape(word)} » est dans un plus grand format"
    general = f"💡 Plus cher aujourd'hui, car {bigger} : à quantité égale, c'est le moins cher."
    mine, theirs = taken_home(here), taken_home(there)
    quantity = here.get("quantity") or {}
    if quantity.get("amount"):  # e.g. "2 kg de riz" and only bags of 8 kg here
        wanted, of = compared_text(quantity), f" de{what}" if what else ""
        reason = (f"il faut acheter {content_text(mine, False)}{of} pour avoir vos {wanted}" if mine else
                  f"le format{of} est plus grand que vos {wanted}")
        return f"💡 Plus cher aujourd'hui, car {reason} : à quantité égale, c'est le moins cher."
    if not mine or not theirs or mine[2] != theirs[2]:
        return general
    count, size, base = mine
    ways = []  # (packages there, what we compare, plural?, exact?), the first that costs more there is shown
    if base != "unité" and count > 1 and theirs[0] == 1 and theirs[1] <= size + 1e-9:
        ways.append((count, f"{count} unités", True, True))  # the same number of units (theirs are not bigger)
    total, their_total = count * size, theirs[0] * theirs[1]  # the same amount, in whole packages there
    packages = math.ceil(total / their_total - 1e-9)           # e.g. 8 kg = 4 bags of 2 kg
    ways.append((packages, size_text(total, base), (total / 1000 if base != "unité" and total >= 1000 else total) >= 2,
                 abs(packages * their_total - total) < 1e-6))
    for packages, same, plural, exact in ways:
        cost = packages * there["price"]
        if cost <= eg.to_pay(here) + 0.005:
            continue  # it would not cost more there: it would explain nothing (e.g. smaller units, cheaper each)
        cost_text = f"{'' if exact else '≈ '}{money(cost)}"
        if packages > 1:
            cost_text += f" ({packages} × {money(there['price'])})"
        start = "mais pour" if one else f"mais{what} est pour"
        verb = "coûteraient" if plural else "coûterait"
        there_name = eg.CHAIN_NAMES[cheap["stores"][0]]
        # "eg-nowrap": on a phone, « 17,88 $ (12 × 1,49 $) » stays on one line
        return (f"💡 Plus cher aujourd'hui, {start} {same} : chez {there_name}, {same} {verb} "
                f'<span class="eg-nowrap">{cost_text}</span>.')
    return general


def cheaper_today_note(cheap):
    """Screen 3 (trajet unique), on the store with the whole list that costs the least at the cash register, when
    it is not the 🏆 (asked by the team, 2026-11-27): « 💵 Le moins cher à payer aujourd'hui, si 1 unité vous
    suffit. » (for several products: « (formats plus petits) »)."""
    if len(cheap["items"]) != 1:
        return "💵 Le moins cher à payer aujourd'hui (formats plus petits)."
    word, (chain, product) = next(iter(cheap["items"].items()))
    quantity = product.get("quantity") or {}
    if quantity.get("amount"):
        return f"💵 Le moins cher à payer aujourd'hui pour vos {compared_text(quantity)}."
    content = taken_home(product)
    if content is None:
        return "💵 Le moins cher à payer aujourd'hui, avec un plus petit format."
    count, size, base = content
    if base == "unité" or sold_in_units(word):
        text, number = size_text(count, "unité"), count  # « 1 unité », « 12 unités »
    else:
        text, number = size_text(size, base), (size / 1000 if size >= 1000 else size)  # « 2 kg », « 1,5 L »
    return f"💵 Le moins cher à payer aujourd'hui, si {text} vous {'suffit' if number < 2 else 'suffisent'}."


def not_recommended_note(option, best_letter, options):
    """Screen 3: why an option with more stores than the recommended one is not recommended (rule of the team,
    2026-11-23, see eg.recommended_option), with what it really saves more than the recommended option, e.g.
    « Pas recommandé : 1 magasin de plus que l'option A pour seulement 0,51 $ d'économie (il en faut au moins
    5,00 $). » ("" for an option with fewer or as many stores).
    Since 2026-11-24 the note gives that saving: next to the « Économie estimée » (measured against the most
    expensive store, see saving_badge), « pour moins de 5,00 $ d'économie » could be read as about that pill."""
    best = options[best_letter]
    extra = len(option["stores"]) - len(best["stores"])
    if extra <= 0:
        return ""
    needed = eg.MIN_SAVING_PER_EXTRA_STORE * extra
    # Which amount saves too little: the same quantity in every store, the amount to pay, or both
    too_small = [(amount, name) for amount, name in (("total", "à quantité égale"), ("package_total", "à la caisse"))
                 if round(best[amount] - option[amount], 2) < needed]
    if not too_small:
        return ""
    # The saving shown: of the amount that saves too little; if both do, of the amount to pay (the big numbers of
    # the two cards: 16,16 $ − 15,65 $ = 0,51 $), without naming it
    amount, name = too_small[0] if len(too_small) == 1 else too_small[1]
    saving = round(best[amount] - option[amount], 2)
    stores = f"{extra} magasin{'s' if extra > 1 else ''} de plus que l'option {best_letter}"
    if saving > 0:
        where = f" {name}" if len(too_small) == 1 else ""
        why = f" pour seulement {money(saving)} d'économie{where} (il en faut au moins {money(needed)})"
    elif saving == 0:
        why = f", sans économie {name}"
    else:  # e.g. a bigger package: this option costs more at the cash register
        why = f", et {money(-saving)} de plus {name}"
    return f'<p class="eg-compare">🚶 Pas recommandé : {stores}{why}.</p>'


def savings_reference(ranking):
    """Screen 3, « Économie estimée » (asked by the team, 2026-11-24): the store it is measured against, i.e. the
    most expensive nearby store that has the WHOLE list (highest amount for the same quantity, the last complete
    store of « Vos magasins »), and whether it is the only store with the whole list. A store with a missing product
    does not count: its total is for fewer products. Returns (store, only_one), or (None, False) if no store has it
    all."""
    complete = [store for store in ranking if not store["missing_here"]]
    if not complete:
        return None, False
    return max(complete, key=lambda store: (store["total"], store["package_total"])), len(complete) == 1


def saving_badge(option, reference):
    """Screen 3: the pill « Économie estimée : 3,64 $ » of a card and, under it, which store it is measured against
    (see savings_reference). The saving is on the amount to pay (the big number), and shown only if the option also
    costs less for the same quantity: otherwise a bigger package could look like a saving (same idea as the 5 $
    rule). "" if there is no saving to show."""
    if reference is None:
        return ""
    saving = round(reference["package_total"] - option["package_total"], 2)
    if saving <= 0 or round(reference["total"] - option["total"], 2) <= 0:
        return ""
    return (f'<span class="eg-badge eg-saving">Économie estimée : {money(saving)}</span>'
            f'<p class="eg-compare">par rapport à {eg.CHAIN_NAMES[reference["stores"][0]]} '
            f'(≈ {money(reference["package_total"])} à payer)</p>')


def same_result(one, other):
    """True if two options buy every product in the same store, at the same price (e.g. B = C when the cheapest
    way already uses at most 2 stores; A = B = C when one store is the cheapest for the whole list)."""
    if one is None or other is None:
        return False  # an impossible option keeps its own card (it says why)

    def bought(option):
        return {word: (chain, product["name"], product["price"]) for word, (chain, product) in option["items"].items()}
    return (one["stores"] == other["stores"] and one["total"] == other["total"]
            and one["package_total"] == other["package_total"] and bought(one) == bought(other))


def distinct_options(options):
    """Screen 3 (asked by the team, 2026-11-23: « parfois les options B et C sont identiques : n'en afficher
    qu'une »): each different result once. An option with the same result as an option before it is not shown;
    the card of the first one names it. Returns [(letter, option, [letters with the same result])]."""
    cards = []
    for letter, option in options.items():
        card = next((card for card in cards if same_result(card[1], option)), None)
        if card is None:
            cards.append((letter, option, []))
        else:
            card[2].append(letter)
    return cards


def same_note(letters):
    """The line of a card that is also other options, e.g. « L'option C · Équilibré donne le même résultat. »"""
    if not letters:
        return ""
    names = " et ".join(f"{letter} · {SHORT_TITLES[letter]}" for letter in letters)
    if len(letters) == 1:
        return f'<p class="eg-same">✓ L\'option {names} donne le même résultat.</p>'
    return f'<p class="eg-same">✓ Les options {names} donnent le même résultat.</p>'


def compared_note():
    """The note under the totals of screen 3: what the small amount is (the same quantity in every store, it
    compares the stores) and what the big one is. Since 2026-11-27 with the names of the cards (see
    comparison_label): « Prix au kilo » for a list of one product, else « À quantité égale »."""
    asked, not_converted, others, units, found = [], [], False, set(), 0
    for word, row in st.session_state.price_table.items():
        products = [p for p in row.values() if p is not None]
        if not products:
            continue
        found += 1
        quantity = products[0].get("quantity")
        if quantity and quantity["amount"]:
            asked.append(f"{word} : {compared_text(quantity)}")
            continue
        others = True  # compared for 1 kg / 1 L / 1 unit
        units.update(p["unit"] for p in products)
        if quantity:   # e.g. "2 L" of a product sold per 100 g
            not_converted.append(f"{word} ({asked_text(*quantity['asked'])})")
    not_converted_text = f" Quantité non convertie : {', '.join(not_converted)}." if not_converted else ""
    unit = next(iter(units)) if len(units) == 1 else None
    if found == 1 and not asked and unit in COMPARISON_NAMES:  # a list of one product: « Prix au kilo »
        basis = {"100g": "1 kg", "100ml": "1 L", "unité": "1 unité"}[unit]
        text = (f"⚖️ « {COMPARISON_NAMES[unit]} » : le prix de {basis}, la même quantité dans chaque épicerie (c'est "
                f"lui qui les compare).{not_converted_text} En grand : ce que vous payez à la caisse, plus élevé quand "
                "il faut acheter plusieurs unités ou un plus grand format.")
    elif not asked and not not_converted:  # the list asks no quantity
        text = ("⚖️ « À quantité égale » : le prix pour 1 kg / 1 L / 1 unité de chaque produit, la même quantité dans "
                "chaque épicerie (c'est lui qui les compare). En grand : ce que vous payez à la caisse pour les "
                "emballages.")
    else:
        compared = [f"les quantités de votre liste ({' · '.join(asked)})"] if asked else []
        if others:
            compared.append(f"1 kg / 1 L / 1 unité {'des autres produits' if asked else 'de chaque produit'}")
        text = (f"⚖️ « À quantité égale » : le prix pour {' et pour '.join(compared)}, la même quantité dans chaque "
                f"épicerie.{not_converted_text} En grand : ce que vous payez à la caisse pour les emballages (leur "
                "nombre est dans le détail).")
    st.markdown(f'<p class="eg-note">{html.escape(text, quote=False)}</p>', unsafe_allow_html=True)


def search_prices_are_old():
    """True when the newest price of épiceries.ca in the search was read more than OLD_PRICE_WARNING_DAYS ago
    (since 2026-10-29 épiceries.ca reads no new price). Screens 3 and 4 then say it ONCE (see old_prices_note and
    dates_note), not under each product."""
    newest = st.session_state.get("newest_price")  # e.g. "2026-10-29"
    return bool(newest) and days_ago(newest) > eg.OLD_PRICE_WARNING_DAYS


def shows_old_warning(product):
    """True if this price of épiceries.ca gets its own yellow ⚠️ on screen 4: read more than OLD_PRICE_WARNING_DAYS
    ago while the newest prices of the search are recent (the sale may have ended, or the product may be out of
    stock). Never while the search prices are old (see search_prices_are_old): the note at the top of screen 4 (see
    dates_note) then says it once for all the prices, and each product shows its date in grey.
    Why (2026-11-22, Gustavo): « un comentario general y no en cada precio », then, about the Roma tomatoes of Maxi
    (Sept. 29 among prices of Oct. 29, still with a yellow warning): « para que poner el disclaimer en el tomates
    roma si ya tenemos un disclaimer general? »."""
    if product.get("flyer") or not product.get("date") or search_prices_are_old():
        return False  # a flyer price of this week (Economilk), no date, or all the prices are old
    return days_ago(product["date"]) > eg.OLD_PRICE_WARNING_DAYS


def dates_note(option):
    """Screen 4, at the top, only when the search prices are old: how long ago épiceries.ca read the prices shown
    (the products and their other choices), e.g. « ⏳ Prix d'épiceries.ca relevés il y a 24 à 54 jours : vérifiez le
    prix et la disponibilité en magasin. ». ONE note for all the prices (2026-11-22, Gustavo): no yellow warning
    under the products (see shows_old_warning), only their date in grey.
    Days, not dates nor « plus de 30 jours »: from Nov. 29, 2026 every price of épiceries.ca is more than 30 days
    old (none newer than Oct. 29), so that would tell nothing; the days change by themselves."""
    if not search_prices_are_old():
        return
    shown = [p for _, best in option["items"].values() for p in [best] + best.get("others", [])]
    ages = sorted(days_ago(p["date"]) for p in shown if p.get("date") and not p.get("flyer"))
    if not ages:
        return  # only flyer prices of this week
    when = f"il y a {ages[0]} jours" if ages[0] == ages[-1] else f"il y a {ages[0]} à {ages[-1]} jours"
    text = f"⏳ Prix d'épiceries.ca relevés {when} : vérifiez le prix et la disponibilité en magasin."
    if any(p.get("flyer") for p in shown):
        text += " Les prix 🏷️ « circulaire » sont ceux de cette semaine."
    st.markdown(f'<div class="eg-banner eg-block">{html.escape(text)}</div>', unsafe_allow_html=True)


def old_prices_note():
    """Say when épiceries.ca read its newest prices (if more than OLD_PRICE_WARNING_DAYS ago), and which nearby
    chains are not compared because their prices are much older than the others (see eg.is_old)."""
    newest = st.session_state.get("newest_price")  # e.g. "2026-10-29" (épiceries.ca stopped reading prices then)
    table = st.session_state.get("price_table", {})
    if search_prices_are_old():
        st.caption(f"⏳ Derniers prix relevés par épiceries.ca : le {french_date(newest)} (il y a {days_ago(newest)} "
                   "jours). Vérifiez les prix en magasin.")
    if eg.has_flyer_prices(table):
        st.caption("🏷️ Certains prix viennent des circulaires de cette semaine, fournies par "
                   "[Economilk](https://economilk.ca). Dans une même épicerie, ils passent avant les anciens rabais "
                   "d'épiceries.ca, probablement terminés.")
    elif st.session_state.get("flyers_ok") is False:
        st.caption("🏷️ Circulaires de la semaine (Economilk) indisponibles pour le moment : prix d'épiceries.ca seulement.")
    # Chains whose prices of épiceries.ca are too old: compared with their flyer deals only, or not at all
    old = st.session_state.get("old_price_chains", [])
    flyer_only = [chain for chain in old if eg.has_flyer_prices(table, chain)]
    not_compared = [chain for chain in old if chain not in flyer_only]
    if flyer_only:
        names = ", ".join(eg.CHAIN_NAMES[chain] for chain in flyer_only)
        st.caption(f"⏳ {names} : prix d'épiceries.ca trop anciens, seuls les produits de la circulaire de cette "
                   "semaine sont comparés.")
    if not_compared:
        names = ", ".join(eg.CHAIN_NAMES[chain] for chain in not_compared)
        st.caption(f"⏳ Non comparé : {names} (prix d'épiceries.ca en retard de plus de {eg.MAX_PRICE_AGE_DAYS} jours "
                   "sur ceux des autres épiceries).")


def show_calculation(option):
    """How the total of an option is calculated (screen 3, only if SHOW_CALCULATION): for each product,
    unit price × the quantity compared = its cost (eg.reference_cost); the total adds these costs.
    "À payer" counts the whole packages to buy (eg.to_pay), so it can be a little different."""
    if not SHOW_CALCULATION:
        return
    with st.expander("🔍 Comment ce prix est calculé"):
        lines = []
        for word, (chain, product) in option["items"].items():
            quantity = product.get("quantity") or {}
            if quantity.get("amount"):  # the quantity of the list, e.g. 500 × 100 g for 50 kg
                times, compared = quantity["amount"], compared_text(quantity)
            else:                       # 1 kg / 1 L / 1 unit
                times, compared = eg.REFERENCE_QUANTITY.get(product["unit"], (1, "1 " + product["unit"]))
            unknown = "vendu au poids" if product.get("per") else "nombre d'emballages inconnu"
            if quantity.get("packages"):
                to_pay = f"{quantity['packages']} × {money(product['price'])} = {money(eg.to_pay(product))}"
            elif quantity.get("amount"):
                to_pay = f"≈ {money(eg.to_pay(product))} ({unknown})"
            elif product.get("per"):  # a flyer price for a weight, e.g. "1 lb = 5,44 $"
                to_pay = f"1 {product['per']} = {money(product['price'])}"
            else:  # e.g. "1 emballage (12 unités de 200 g) = 9,97 $" (see format_line)
                content = taken_home(product)
                inside = f" ({content_text(content, sold_in_units(word) or content[0] > 1)})" if content else ""
                to_pay = f"1 emballage{inside} = {money(product['price'])}"
            flyer = " · 🏷️ circulaire" if product.get("flyer") else ""
            # "nowrap": the cards of the 3 options are narrow, keep "(50 kg)" and "= 80,00 $" on one line
            lines.append(f"**{html.escape(word)}** · {eg.CHAIN_NAMES[chain]}{flyer}  \n"
                         f"{money(product['unit_price'])}/{product['unit']} × {number_text(round(times, 2))} "
                         f"<span style='white-space:nowrap'>({compared})</span> "
                         f"<span style='white-space:nowrap'>= <b>{money(eg.reference_cost(product))}</b></span>  \n"
                         f"<span class='eg-note'>à payer : {to_pay}</span>")
        lines.append(f"**Total = {money(option['total'])}** (la même quantité dans chaque épicerie)  \n"
                     f"<span class='eg-note'>À payer (emballages entiers) ≈ {money(option['package_total'])}</span>")
        st.markdown("\n\n".join(lines), unsafe_allow_html=True)


def show_header(step_number):
    """The top of every screen: the logo, the name, and the 4 steps (✓ = done, green = where we are)."""
    steps = ""
    for number, name in enumerate(STEPS, start=1):
        state = "eg-done" if number < step_number else "eg-now" if number == step_number else ""
        mark = "✓" if number < step_number else number
        steps += f'<li class="{state}"><span class="eg-dot">{mark}</span><span class="eg-step-name">{name}</span></li>'
    # One piece of HTML without line breaks (a blank line would end the HTML for Streamlit).
    # The name is written "Epicer" + "IA" so that "IA" can be green.
    st.markdown(
        '<div class="eg-block"><div class="eg-header"><div class="eg-logo">🛒</div><div>'
        f'<p class="eg-name" role="heading" aria-level="1">{APP_NAME[:-2]}<b>{APP_NAME[-2:]}</b></p>'
        '<p class="eg-tagline">Votre épicerie au meilleur prix, tout près de chez vous</p></div></div>'
        f'<ol class="eg-steps" aria-label="Étape {step_number} sur 4">{steps}</ol></div>', unsafe_allow_html=True)


def show_title(title, subtitle=""):
    """The title of a screen, with a short grey sentence under it."""
    text = f'<p class="eg-title" role="heading" aria-level="2">{html.escape(title)}</p>'
    if subtitle:
        text += f'<p class="eg-subtitle">{html.escape(subtitle)}</p>'
    st.markdown(f'<div class="eg-block eg-close">{text}</div>', unsafe_allow_html=True)


def show_how_it_works():
    """Screen 1, above the form (mockup of the team, 2026-11-23; before, under the form): how the site works,
    in 3 numbered cards."""
    cards = [("Écrivez votre liste", "En français, en anglais ou en texte libre, avec ou sans quantités."),
             ("Précisez vos produits", "L'IA lit votre liste et vous propose les types de chaque produit."),
             ("Comparez les prix", "Un seul magasin ou plusieurs : choisissez, puis suivez votre liste et la carte.")]
    cards_html = "".join(f'<div><span class="eg-how-number">{number}</span><div><p class="eg-how-title">{title}</p>'
                         f"<p>{text}</p></div></div>" for number, (title, text) in enumerate(cards, start=1))
    st.markdown('<div class="eg-block"><p class="eg-how-heading" role="heading" aria-level="2">Comment ça marche</p>'
                f'<div class="eg-how">{cards_html}</div></div>', unsafe_allow_html=True)


def show_ad(ad_html, place=""):
    """One fake ad (see SHOW_ADS). place = a class of ads.css: "eg-ad-narrow" (small screens only),
    "eg-ad-center" (in the middle of a column)."""
    if SHOW_ADS:
        st.markdown(f'<div class="{place}">{ad_html}</div>', unsafe_allow_html=True)


@st.dialog("Politique de confidentialité", width="large")
def show_privacy_policy():
    """The privacy policy in a window over screen 1 (the list being written stays as it is)."""
    st.markdown(PRIVACY_POLICY_FILE.read_text(encoding="utf-8"))


# Screen 4, « Signaler un problème » (demo asked by the team, 2026-11-23): how shoppers could tell us about a
# wrong price, a product out of stock or a wrong product. NOTHING is kept or sent (there is no database).
# The window itself does not say it is a demo (Gustavo, 2026-11-23: no « Démo » note, no « Dans une vraie
# version »); only the privacy policy says that nothing is kept.
REPORT_PROBLEMS = ["💲 Prix erroné", "📦 Rupture de stock", "🔄 Mauvais produit", "✏️ Autre"]


@st.dialog("🚩 Signaler un problème")
def report_problem(product, store_text, key):
    """The window of « Signaler un problème » for one product: the problem in one click, a comment if wanted,
    « Envoyer », then a thank-you. Its clicks only redraw the window (not the list, the map or the AI text)."""
    st.markdown(f'<p class="eg-report-name">{product_link(product)}</p>'
                f'<p class="eg-note">{brand_and_size(product)} · {price_text(product)} · {html.escape(store_text)}</p>',
                unsafe_allow_html=True)
    sent = st.session_state.get(f"report_sent_{key}")
    if sent:  # already sent: the thank-you (the report itself went nowhere)
        st.success(f"Merci ! Signalement reçu : {sent}")
        return
    with st.form(f"report_form_{key}", border=False):
        problem = st.pills("Quel est le problème ?", REPORT_PROBLEMS, key=f"report_problem_{key}")
        details = st.text_area("Précisions (facultatif)", key=f"report_details_{key}", max_chars=300, height=90,
                               placeholder="Ex. : 9,49 $ en magasin aujourd'hui · plus en stock depuis lundi")
        submitted = st.form_submit_button("Envoyer le signalement", type="primary", width="stretch")
    if submitted:
        if not problem:
            st.warning("Choisissez d'abord le problème.")
        else:
            comment = details.strip()
            # Only shown back in the thank-you: the text of the shopper, as plain text ("$" stays a "$")
            st.session_state[f"report_sent_{key}"] = problem + (
                f" — « {no_math(html.escape(comment))} »" if comment else "")
            st.rerun(scope="fragment")  # redraw the window: the thank-you instead of the form


def report_button(word, number, store, product):
    """Screen 4: the small « 🚩 Signaler un problème » under a product (opens report_problem). number = the place
    of the word in the list: "lait 2%" and "lait 2 %" would otherwise get the same key (Streamlit stops then)."""
    key = f"{store['chain']}_{number}_{re.sub(r'[^a-z0-9]+', '_', eg.plain(word))}"  # e.g. "iga_0_pommes_de_terre"
    if st.button("🚩 Signaler un problème", key=f"flag_{key}", type="tertiary"):
        report_problem(product, f"{eg.CHAIN_NAMES[store['chain']]} · {french_address(store)}", key)


def show_error(problem):
    """Show a clear message in French (the functions raise errors in English)."""
    text = str(problem)
    # The free services we use are sometimes busy: say it simply, and what to do
    if "RESOURCE_EXHAUSTED" in text:     # Gemini: daily limit (20 requests) reached
        st.error("La limite quotidienne de l'IA (Gemini, version gratuite) est atteinte. Réessayez plus tard.")
    elif "UNAVAILABLE" in text or "over capacity" in text:   # Gemini / Groq (error 503): too many people now
        st.error(f"L'IA ({eg.AI_NAME}) est très demandée en ce moment. Réessayez dans quelques minutes.")
    elif "rate_limit" in text:           # Groq: too many requests or tokens per minute / per day
        st.error(f"La limite d'utilisation de l'IA ({eg.AI_NAME}, version gratuite) est atteinte. "
                 "Attendez une minute et réessayez.")
    elif "geocoder.ca" in text:          # postal code service: too many requests in a short time
        st.error("Le service des codes postaux (geocoder.ca) est occupé. Attendez une dizaine de secondes et réessayez.")
    elif "Overpass" in text:             # store map service: busy
        st.error("Le service de carte qui trouve les épiceries (OpenStreetMap) est occupé. Réessayez dans une minute.")
    elif "Invalid postal code" in text:  # Step 1: neither a zone ("H2X") nor a full code ("H2X 1Y4")
        st.error("Code postal non valide : écrivez ses 3 premiers caractères (ex. H2X) ou le code complet (ex. H2X 1Y4).")
    elif "was not found on the map" in text:  # Step 2: a zone that does not exist (e.g. "Z9Z")
        st.error("Zone de code postal introuvable : vérifiez les 3 premiers caractères (ex. H2X).")
    else:
        st.error(f"Oups, la recherche s'est arrêtée : {text}")


@st.cache_data(show_spinner=False)
def coordinates_of(zone):
    """Same as eg.get_coordinates, but remembered: the same postal code zone (e.g. "H2X") is
    looked for only once. Errors are not remembered, so a failed request can be tried again."""
    return eg.get_coordinates(zone)


@st.cache_data(show_spinner=False)
def address_of(latitude, longitude):
    """Approximate address of a store that has none in OpenStreetMap (remembered: asked once)."""
    return eg.address_from_position(latitude, longitude)


def go_to(stage):
    """Change screen and draw the page again."""
    st.session_state.stage = stage
    st.rerun()


def new_search():
    """Forget everything and go back to screen 1."""
    for name in list(st.session_state.keys()):
        del st.session_state[name]
    st.rerun()


# Where are we? (first visit → screen 1)
if "stage" not in st.session_state:
    st.session_state.stage = "form"
stage = st.session_state.stage


# =====================================================================
# Header (every screen): logo + name + the 4 steps
# =====================================================================

show_header(STEP_NUMBERS[stage])
# Fake ads on the sides of the page (wide screens only). Fixed on the screen: they stay in view when the page
# scrolls, and where they are written does not matter. Written here, at the top, so that they are drawn at once.
show_ad(ads.side_ads(*SIDE_ADS[stage]))


# =====================================================================
# Screen 1 — Accueil: the 3 inputs
# =====================================================================

if stage == "form":
    show_how_it_works()  # first how the site works, then the form (mockup of the team, 2026-11-23)

    # One card: the form, then under its button what we do with the data and the link to the policy (a button
    # cannot be inside a form, so the card is a container around the form)
    with st.container(border=True, key="search_card"):
        with st.form("search", border=False):
            left, right = st.columns(2)
            # Only the zone (3 first characters) is needed, and only the zone is kept (decision 2026-11-22)
            postal_code_text = left.text_input("📍 Code postal (les 3 premiers caractères suffisent)", placeholder="H2X")
            radius = right.pills("📏 Rayon", [2, 5, 10], default=5, required=True,
                                 format_func=lambda value: f"{value} km")
            trip = st.pills("🚗 Type de trajet", list(TRIP_TYPES), default="multiple", required=True,
                            format_func=TRIP_TYPES.get)
            grocery_text = st.text_area("📝 Votre liste (français, anglais ou texte libre)",
                                        placeholder="épinards, tomates")
            submitted = st.form_submit_button("🔍 Trouver les meilleurs prix", type="primary", width="stretch")
        st.markdown(f'<p class="eg-privacy">{html.escape(PRIVACY_NOTICE)}</p>', unsafe_allow_html=True)
        if st.button("Politique de confidentialité", type="tertiary", key="privacy_link"):
            show_privacy_policy()  # a window over the page: what is being written stays

    if submitted:
        try:
            # Step 1 — check and clean the 3 inputs ("H2X 1Y4" → zone "H2X": the rest is not kept)
            zone, grocery_list, radius_km = eg.read_inputs(postal_code_text, grocery_text, radius)
            missing_keys = eg.missing_ai_keys()  # the AI keys we need but do not have
            if missing_keys:
                raise RuntimeError(f"clé(s) absente(s) : {', '.join(missing_keys)} (voir le README, section 3.2).")

            with st.status("Recherche en cours…", expanded=True) as status:
                # Steps 2 and 3 — where is the user, which stores are near
                st.write(f"📍 Localisation de la zone {zone}…")
                latitude, longitude = coordinates_of(zone)
                st.write("🏪 Recherche des épiceries à proximité…")
                nearby_stores = eg.find_nearby_stores(latitude, longitude, radius_km)
                nearby_chains = [store["chain"] for store in nearby_stores]

                # Step 4 — understand the list (AI), e.g.
                # [{"label": "lait 2% biologique", "search": "lait 2%", "details": ["biologique"]}]
                # At the same time (Step 5b): this week's flyer deals near the user (Economilk, remembered for
                # Step 7). They never stop the search: None = Economilk did not answer.
                st.write("🧠 Lecture de votre liste et des circulaires de la semaine…")
                grocery_items = eg.run_in_parallel(lambda task: task(), [
                    lambda: eg.understand_list(grocery_list),
                    lambda: eg.flyer_deals(zone, nearby_chains)])[0]  # [1] = the deals (remembered)

                # Step 5 — search the products in épiceries.ca (all the chains at once)
                labels = ", ".join(f"« {item['label']} »" for item in grocery_items)
                st.write(f"🔎 Recherche de {labels} sur épiceries.ca…")
                # label → products; cut_words = the labels with too many results (searched again in Step 7)
                search_results, cut_words = eg.search_all_items(grocery_items)
                for label, products in search_results.items():
                    if not products:
                        raise ValueError(f"aucun produit « {label} » sur épiceries.ca.")

                # Step 6 (AI part) — the kinds of each product (all the products at the same time)
                st.write("🧺 Préparation des précisions…")
                kinds_per_word, wanted_kinds = eg.group_all_variants(grocery_items, search_results)
                for label, kinds in kinds_per_word.items():
                    if not kinds:
                        raise ValueError(f"« {label} » n'a pas été trouvé comme produit (seulement des plats qui en contiennent).")
                status.update(label="Recherche terminée", state="complete")

            # Save everything (the page will be drawn again)
            st.session_state.update(
                zone=zone, grocery_list=grocery_list, radius_km=radius_km, trip=trip,
                latitude=latitude, longitude=longitude, nearby_stores=nearby_stores,
                nearby_chains=nearby_chains, grocery_items=grocery_items, search_results=search_results,
                cut_words=cut_words, kinds_per_word=kinds_per_word, wanted_kinds=wanted_kinds,
            )
            go_to("clarify")
        except Exception as problem:  # any error → clear message, the user can try again
            show_error(problem)

    # Fake ad: a banner on small screens (phones, tablets), where there is no room for the ads on the sides
    show_ad(ads.milk_banner(), "eg-ad-narrow")

    # Under the form: the chains we look for near the user (how the site works is now above the form)
    chains = "".join(f'<span class="eg-chip">{name}</span>' for name in eg.CHAIN_NAMES.values())
    st.markdown('<div class="eg-block"><p class="eg-label">Épiceries recherchées près de chez vous :</p>'
                f'<div class="eg-chips">{chains}</div></div>', unsafe_allow_html=True)


# =====================================================================
# Screen 2 — Précisions: which kind of each product (all on one screen)
# =====================================================================

elif stage == "clarify":
    show_title("Précisez vos produits", "Choisissez le type voulu pour chaque produit de votre liste.")
    # The nearby stores, each one as a small label: "IGA 1,5 km"
    nearby_stores = st.session_state.nearby_stores
    chips = "".join(f'<span class="eg-chip">{eg.CHAIN_NAMES[s["chain"]]} <small>{km(s["distance_km"])}</small></span>'
                    for s in nearby_stores)
    count = "1 épicerie" if len(nearby_stores) == 1 else f"{len(nearby_stores)} épiceries"
    st.markdown(f'<div class="eg-box eg-block"><p>🏪 {count} à moins de {st.session_state.radius_km:g} km</p>'
                f'<div class="eg-chips">{chips}</div></div>', unsafe_allow_html=True)
    if eg.LOCATION_PROVIDER == "geonames":
        # The GeoNames file only knows the zone (3 first characters): distances are approximate
        st.caption(f"📍 Position approximative : centre de la zone {st.session_state.zone} "
                   "(les distances sont approximatives).")

    # The quantities of the list, shown with each product, e.g. "riz" → " (50 kg)"
    asked = {item["label"]: f" ({asked_text(item['quantity'], item['quantity_unit'])})"
             for item in st.session_state.grocery_items if item.get("quantity")}

    # Brands written in the list, e.g. "Great Value (beurre d'arachide)": not searched, only said (2026-11-10)
    brands = [f"{item['brand']} ({item['label']})" for item in st.session_state.grocery_items if item.get("brand")]
    if brands:
        st.caption(f"ℹ️ Marques non prises en compte : {', '.join(brands)}. EpicerIA compare les produits "
                   "équivalents de toutes les marques pour trouver le prix le plus bas.")
    show_ad(ads.milk_banner())  # fake ad: seen before the questions, without hiding the « Comparer » button

    # One question per product with 2 or more kinds (1 kind → no question)
    choices = {}
    with st.container(border=True):
        for word, kinds in st.session_state.kinds_per_word.items():
            # The kind that matches what the shopper wrote (e.g. "Lait 2 % biologique"); None = not found
            wanted = st.session_state.wanted_kinds.get(word)
            if len(kinds) == 1:
                choices[word] = kinds[0]
                st.markdown(f"**{word}**{asked.get(word, '')} : {kinds[0]} ✓")
            else:
                # Selected first: the choice made before (back on this screen), else the wanted kind
                previous = st.session_state.get("user_choices", {}).get(word, wanted or kinds[0])
                choices[word] = st.pills(f"Quel type de « {word} »{asked.get(word, '')} ?", kinds, default=previous,
                                         required=True, key=f"kind_{word}")
            if wanted is None and len(kinds) == 1:
                # Only one kind: nothing to choose (2026-11-11, « poulets entiers »)
                st.caption(f"⚠️ Nous n'avons pas trouvé exactement « {word} » : voici le type le plus proche.")
            elif wanted is None:
                st.caption(f"⚠️ Nous n'avons pas trouvé exactement « {word} » : choisissez le type le plus proche.")

    left, right = st.columns([1, 2])
    if left.button("← Nouvelle recherche"):
        new_search()
    if right.button("Comparer les prix →", type="primary", width="stretch"):
        try:
            with st.spinner("Comparaison des prix dans chaque épicerie…"):
                # This week's flyer deals (asked on screen 1 and remembered: no new request, unless the day changed)
                flyers = eg.flyer_deals(st.session_state.zone, st.session_state.nearby_chains)
                # Step 7 — the matching product in each chain (AI + latest prices of each chain + flyers)
                price_table, old_price_chains = eg.pick_matching_products(
                    choices, st.session_state.search_results, st.session_state.nearby_chains,
                    st.session_state.kinds_per_word,  # kinds NOT to pick
                    cut_words=st.session_state.cut_words,  # searched again with the chosen kind
                    flyer_deals=flyers)
                # Step 8 — the quantities of the list (e.g. 50 kg of rice = 7 bags of 8 kg), then options A, B, C (math)
                price_table = eg.apply_quantities(price_table, st.session_state.grocery_items)
                store_distances = {s["chain"]: s["distance_km"] for s in st.session_state.nearby_stores}
                options = eg.calculate_options(price_table, store_distances)
                # "Trajet unique": also the cost in each store, to choose one (math only, no AI)
                ranking = eg.rank_single_stores(price_table, store_distances)
            st.session_state.update(user_choices=choices, price_table=price_table, options=options,
                                    ranking=ranking, old_price_chains=old_price_chains,
                                    newest_price=eg.newest_price_date(price_table), flyers_ok=flyers is not None)
            go_to("stores" if st.session_state.get("trip") == "unique" else "options")
        except Exception as problem:
            show_error(problem)


# =====================================================================
# Screen 3 — Vos 3 options: A, B, C as cards (each different result once, 2026-11-23)
# =====================================================================

elif stage == "options":
    options = st.session_state.options
    # The recommended option gets the trophy: one store more only if it saves at least 5 $ more, for the same
    # quantity AND at the cash register (rule of the team, 2026-11-23, see eg.recommended_option)
    best_letter = eg.recommended_option(options)  # always the first of its same results: its card is shown
    # « Économie estimée » (2026-11-24): against the most expensive store that has the whole list (math only)
    reference, only_one = savings_reference(st.session_state.ranking)
    saving_shown = False  # True once a card shows its « Économie estimée » (then the note under the cards says how)

    # Each different result once: when B (or C) is the same as an option before it, one card says both
    cards = distinct_options(options)
    if len(cards) == 3:
        show_title("Vos 3 options", "La même liste, trois façons de l'acheter.")
        columns = st.columns(3)
    elif len(cards) == 2:
        show_title("Vos 2 options", "La même liste, deux façons de l'acheter (deux des 3 calculs donnent le même résultat).")
        columns = st.columns(2)
    else:
        show_title("Votre option", "Un seul magasin, le moins cher ou équilibré : les 3 calculs donnent le même résultat.")
        columns = [st.columns([1, 2, 1])[1]]  # one card, in the middle
    for column, (letter, option, same_letters) in zip(columns, cards):
        is_best = letter == best_letter
        # key "best_…" → the green frame (see style.css); height="stretch" → the 3 cards have the same height
        with column.container(border=True, height="stretch", key=f"{'best_' if is_best else ''}card_{letter}"):
            # The same first line in the 3 cards (hidden if not the best), so that the prices stay side by side
            ribbon = f'<span class="eg-best{"" if is_best else " eg-hidden"}">🏆 Recommandé</span>'
            label = f'<p class="eg-label">{letter} · {OPTION_TITLES[letter]}</p>'
            if option is None:
                st.markdown(f'<div class="eg-block">{ribbon}{label}<p class="eg-price eg-medium">Impossible</p>'
                            "<p class='eg-label'>Aucun magasin n'a toute votre liste.</p></div>", unsafe_allow_html=True)
                continue
            stores = len(option["stores"])
            # « Économie estimée : 3,64 $ » against the most expensive store (asked by the team, 2026-11-24; before:
            # « −0,51 $ · 2 magasins » against option A, so the recommended option A never showed a saving)
            badge = saving_badge(option, reference)
            saving_shown = saving_shown or bool(badge)
            if not badge:
                badge = f'<span class="eg-badge eg-grey">{stores} {"magasin" if stores == 1 else "magasins"}</span>'
            to_pay, comparison = price_lines(option)
            why_not = "" if is_best else not_recommended_note(option, best_letter, options)
            st.markdown(f'<div class="eg-block">{ribbon}{label}{to_pay}'
                        f'<p class="eg-stores">{eg.store_names(option)}</p>{badge}{comparison}{why_not}'
                        f'{same_note(same_letters)}</div>', unsafe_allow_html=True)
            if st.button("Choisir", key=f"choose_{letter}", width="stretch",
                         type="primary" if is_best else "secondary"):
                st.session_state.chosen_letter = letter
                go_to("result")
            show_calculation(option)

    show_ad(ads.cereal_banner())  # fake ad: right under the 3 cards
    compared_note()
    if saving_shown:
        name = eg.CHAIN_NAMES[reference["stores"][0]]
        which = (f"{name}, la seule épicerie près de vous qui a toute votre liste" if only_one else
                 f"{name}, l'épicerie la plus chère près de vous parmi celles qui ont toute votre liste")
        st.markdown(f'<p class="eg-note">💰 Économie estimée : ce que vous payez de moins qu\'à {which}.</p>',
                    unsafe_allow_html=True)
    st.markdown(f'<p class="eg-note">🏆 Recommandé : un magasin de plus seulement s\'il fait économiser au moins '
                f"{money(eg.MIN_SAVING_PER_EXTRA_STORE)} de plus, à quantité égale et à la caisse.</p>",
                unsafe_allow_html=True)
    old_prices_note()
    missing = next(o["missing"] for o in options.values() if o is not None)
    if missing:
        st.warning(f"Introuvable dans les épiceries à proximité : {', '.join(missing)}")
    # Navigation: back to screen 2 (keeps the search, no new search needed) or start again
    left, right = st.columns(2)
    if left.button("← Modifier les précisions"):
        go_to("clarify")
    if right.button("🔄 Nouvelle recherche", key="new_search_options"):
        new_search()


# =====================================================================
# Screen 3 (trajet unique) — Vos magasins: every nearby store, best first
# =====================================================================

elif stage == "stores":
    ranking = st.session_state.ranking
    best_single = st.session_state.options["A"]  # cheapest store that has the whole list (or None)
    # The 🏆 (the cheapest for the same quantity) can cost MORE at the cash register than another store with the
    # whole list, e.g. 12 boxes of Kraft Dinner at 9,97 $ against 1 box at 1,49 $: then both cards say why
    # (asked by the team, 2026-11-27, see best_costs_more_note and cheaper_today_note)
    complete = [option for option in ranking if not option["missing_here"]]
    best_store = next((option for option in complete
                       if best_single is not None and option["stores"] == best_single["stores"]), None)
    cheapest_today = min(complete, key=lambda option: option["package_total"], default=None)  # first if equal
    best_costs_more = (best_store is not None and cheapest_today is not best_store
                       and round(best_store["package_total"] - cheapest_today["package_total"], 2) > 0)

    show_title("Vos magasins", "Un seul arrêt : voici ce que coûte votre liste dans chaque épicerie à proximité.")
    incomplete_title_shown = False
    for option in ranking:
        chain = option["stores"][0]
        missing_here = option["missing_here"]  # products sold in other stores, not in this one
        if missing_here and not incomplete_title_shown:
            # The ranking puts these stores last: their total is for fewer products
            st.caption("Ces épiceries n'ont pas toute votre liste :")
            incomplete_title_shown = True
        is_best = best_single is not None and option["stores"] == best_single["stores"]
        # key "best_…" → the green frame (see style.css)
        with st.container(border=True, key=f"{'best_' if is_best else ''}store_{chain}"):
            left, middle, right = st.columns([3, 2, 1.3], vertical_alignment="center")
            trophy = "🏆 " if is_best else ""
            left.markdown(f'<div class="eg-block"><b class="eg-store-name">{trophy}{eg.CHAIN_NAMES[chain]}</b>'
                          f'<span class="eg-chip">{km(option["distance_km"])}</span></div>', unsafe_allow_html=True)
            if missing_here:
                # Fewer products → a lower total: shown small, so it does not look cheaper
                found = len(option["items"])
                wanted = found + len(missing_here)
                middle.markdown(f'<div class="eg-block"><p class="eg-label">≈ {money(option["package_total"])} à payer pour {found} '
                                f'{"produit" if found == 1 else "produits"} sur {wanted}</p>'
                                f'<span class="eg-note">⚠️ Il manque ici : {html.escape(", ".join(missing_here))}</span>'
                                '</div>', unsafe_allow_html=True)
            else:
                # Same as the cards of "trajet multiple": the amount to pay big, what a list of one product buys
                # (« pour 12 unités de 200 g »), the price for the same quantity small (it ranks the stores)
                note = f"{comparison_label(option)} : {money(option['total'])}"
                if is_best and len(complete) > 1:
                    note += " · le plus bas"
                elif best_single is not None and not is_best:
                    extra = round(option["total"] - best_single["total"], 2)
                    note += f" ({money(extra)} de plus)" if extra > 0 else " (même prix)"
                middle.markdown(f'<div class="eg-block"><p class="eg-price eg-medium">≈ {money(option["package_total"])} '
                                f'<small>à payer</small></p>{format_line(option)}<span class="eg-note">{note}</span></div>',
                                unsafe_allow_html=True)
            if right.button("Choisir", key=f"choose_store_{chain}", width="stretch",
                            type="primary" if is_best else "secondary"):
                st.session_state.chosen_letter = "U"
                st.session_state.chosen_store = option  # kept apart from the options A, B, C
                go_to("result")
            if best_costs_more and option is best_store:
                st.markdown(f'<p class="eg-why">{best_costs_more_note(option, cheapest_today)}</p>',
                            unsafe_allow_html=True)
            elif best_costs_more and option is cheapest_today:
                st.markdown(f'<p class="eg-why eg-cash">{cheaper_today_note(option)}</p>', unsafe_allow_html=True)
            show_calculation(option)

    show_ad(ads.cereal_banner())  # fake ad: right under the stores
    compared_note()
    old_prices_note()
    if ranking and ranking[0]["missing"] != ranking[0]["missing_here"]:
        # Products missing in every store (the same list for all stores)
        everywhere = [w for w in ranking[0]["missing"] if w not in ranking[0]["missing_here"]]
        st.warning(f"Introuvable dans les épiceries à proximité : {', '.join(everywhere)}")
    left, right = st.columns(2)
    if left.button("← Modifier les précisions", key="back_clarify_stores"):
        go_to("clarify")
    if right.button("🔄 Nouvelle recherche", key="new_search_stores"):
        new_search()


# =====================================================================
# Screen 4 — Votre liste et la carte
# =====================================================================

elif stage == "result":
    letter = st.session_state.chosen_letter
    # "U" = the store chosen on "Vos magasins" (trajet unique), added to a copy of the options A, B, C
    options = {**st.session_state.options, "U": st.session_state.get("chosen_store")}
    option = options[letter]
    stores_by_chain = {s["chain"]: s for s in st.session_state.nearby_stores}

    # Stores without an address in OpenStreetMap: find the nearest address (only for the stores to visit)
    for chain in option["stores"]:
        store = stores_by_chain[chain]
        if store["address"] == "address not available" and not store.get("approximate_address"):
            try:
                found = address_of(store["latitude"], store["longitude"])
            except Exception:
                found = None  # the address is only extra information: the list and the map still work
            if found:
                store["address"] = found
                store["approximate_address"] = True

    products, stores = len(option["items"]), len(option["stores"])
    summary = (f"{products} {'produit' if products == 1 else 'produits'} à acheter dans "
               f"{stores} {'magasin' if stores == 1 else 'magasins'}")
    if letter == "U":
        show_title(f"{OPTION_TITLES[letter]} · {eg.store_names(option)}", summary)
    else:
        show_title(f"Option {letter} · {OPTION_TITLES[letter]} · {eg.store_names(option)}", summary)
    dates_note(option)  # once for all the prices (only when épiceries.ca's prices are old)
    left, right = st.columns([3, 2])

    # Left: what to buy in each store
    with left:
        for chain in option["stores"]:
            store = stores_by_chain[chain]
            with st.container(border=True, key=f"store_card_{chain}"):
                # The store, then each product as ONE piece of HTML without line breaks (a blank line would end
                # the HTML for Streamlit), with its « 🚩 Signaler un problème » under it (2026-11-23)
                st.markdown(f'<div class="eg-block"><div class="eg-store-head"><b class="eg-store-name">'
                            f'{eg.CHAIN_NAMES[chain]}</b><span class="eg-chip">{km(store["distance_km"])}</span></div>'
                            f'<div class="eg-note">{html.escape(french_address(store))}</div></div>',
                            unsafe_allow_html=True)
                for number, (word, (item_chain, product)) in enumerate(option["items"].items()):
                    if item_chain != chain:
                        continue
                    # When épiceries.ca read this price in this chain (or until when the flyer deal is valid),
                    # and if it is a sale
                    read_on, old_price = "", ""
                    if product.get("flyer"):  # this week's flyer (Economilk, 2026-11-21), with its link (2026-12-03)
                        until = french_date(product["valid_to"])
                        read_on = f" · 🏷️ {flyer_link(chain)} jusqu'au {until} (Economilk)"
                    elif product.get("date"):
                        if shows_old_warning(product):
                            # Read more than a week ago while the other prices are recent: the sale may have ended,
                            # or the product may be out of stock (test of 2026-10-30: 3 such IGA products were "en
                            # rupture de stock"). While all the prices are old, dates_note says it once (2026-11-22).
                            old_price = (f'<div class="eg-warn">⚠️ Prix relevé le {french_date(product["date"])} '
                                         f'(il y a {days_ago(product["date"])} jours) : vérifiez le prix et la '
                                         'disponibilité</div>')
                        else:
                            read_on = f" · prix du {french_date(product['date'])}"  # in grey (shorter since 2026-11-22)
                    sale = ' · <span class="eg-badge">en rabais</span>' if product.get("discounted") else ""
                    sale += flyer_notes(product)  # « prix membre », "2 pour 5,00 $"
                    # Other products of the same kind in this store, in case this one is missing (2026-10-30)
                    others = []
                    for other in product.get("others", []):
                        note = ""
                        if other.get("flyer"):
                            note = (f", 🏷️ {flyer_link(chain)} (Economilk)"
                                    + (", prix membre" if other.get("member") else ""))
                        elif shows_old_warning(other):  # only while the other prices are recent (2026-11-22)
                            note = f", ⚠️ prix du {french_date(other['date'])}"
                        others.append(f"{product_link(other)} ({brand_and_size(other)}, {price_text(other)}{note})")
                    other_choices = (f'<div class="eg-note">↳ Si ce produit manque : {" ou ".join(others)}</div>'
                                     if others else "")
                    # The quantity of the list (e.g. 50 kg of rice): how many packages, and what they cost
                    for_quantity = ""
                    quantity = product.get("quantity")
                    if quantity and quantity["amount"] and quantity["packages"]:
                        for_quantity = (f"🧮 Pour {compared_text(quantity)} : {quantity['packages']} × "
                                        f"{money(product['price'])} = <b>{money(eg.to_pay(product))}</b>")
                    elif quantity and quantity["amount"] and product.get("per"):
                        # A flyer price for a weight (e.g. 5,44 $/lb): no package to count
                        for_quantity = (f"🧮 Pour {compared_text(quantity)} : ≈ <b>{money(eg.to_pay(product))}</b> "
                                        "(vendu au poids)")
                    elif quantity and quantity["amount"]:
                        # Size unknown or not trusted (e.g. a pack of 24 bottles with the size of one bottle)
                        for_quantity = (f"🧮 Pour {compared_text(quantity)} : ≈ <b>{money(eg.to_pay(product))}</b> "
                                        "(nombre d'emballages inconnu : vérifiez le format en magasin)")
                    elif quantity:
                        for_quantity = (f"🧮 Quantité « {asked_text(*quantity['asked'])} » non convertie : "
                                        "prix d'un emballage")
                    if for_quantity:
                        for_quantity = f'<div class="eg-quantity">{for_quantity}</div>'
                    # Name on the left, price on the right; under them the small notes
                    st.markdown(f'<div class="eg-item eg-with-flag"><div class="eg-item-top">{product_link(product)}'
                                f'<span class="eg-item-price">{price_text(product)}</span></div>'
                                f'<div class="eg-note">{brand_and_size(product)} · {html.escape(product["kind"])} · '
                                f'{money(product["unit_price"])}/{product["unit"]}{read_on}{sale}</div>'
                                f'{for_quantity}{old_price}{other_choices}</div>', unsafe_allow_html=True)
                    report_button(word, number, store, product)
        st.markdown('<div class="eg-total eg-block"><span>À payer (emballages)</span>'
                    f'<span class="eg-total-price">≈ {money(option["package_total"])}</span></div>',
                    unsafe_allow_html=True)
        # ONE note about the links (2026-11-22, Gustavo; before: 2 notes). The store websites show the price and
        # stock of the store chosen ON THEIR SITE (test of 2026-10-30: iga.ca said "en rupture de stock" for IGA
        # Atwater, not for the store near the user). The flyer deals (Economilk) have no product page: the link
        # « circulaire Maxi » opens the chain's flyer (2026-12-03), except for Walmart (see FLYER_PAGES).
        links = ("🔗 Liens facultatifs : un nom souligné ouvre la page du produit sur le site de l'épicerie (le prix "
                 "et la disponibilité y sont ceux du magasin choisi sur ce site).")
        # The chains with a flyer product on this screen (the product to buy or one of its other choices)
        flyer_chains = {item_chain for item_chain, item in option["items"].values()
                        for shown in [item] + item.get("others", []) if shown.get("flyer")}
        if flyer_chains & FLYER_PAGES.keys():
            links += (" Les produits 🏷️ « circulaire » viennent d'[Economilk](https://economilk.ca), sans page de "
                      "produit : cherchez-les dans la circulaire de l'épicerie (lien « circulaire ») ou en magasin.")
        elif flyer_chains:
            links += (" Les produits 🏷️ « circulaire » viennent d'[Economilk](https://economilk.ca) et n'ont pas de "
                      "lien : cherchez-les dans la circulaire ou en magasin.")
        st.caption(links)
        missing_here = option.get("missing_here", [])  # only "trajet unique": sold elsewhere, not here
        if missing_here:
            st.warning(f"Pas dans ce magasin : {', '.join(missing_here)} "
                       "(disponible dans d'autres épiceries à proximité)")
        not_found = [word for word in option["missing"] if word not in missing_here]
        if not_found:
            st.warning(f"Introuvable : {', '.join(not_found)}")

    # Right: the map (red = you, green = stores)
    with right:
        shopping_map = eg.show_map(st.session_state.latitude, st.session_state.longitude,
                                   option, st.session_state.nearby_stores)
        # The folium map as a small web page that fills the frame (before 2026-11-11 "_repr_html_" drew a map
        # only 60 % as high as it is wide, with an empty space under it)
        st.iframe(shopping_map.get_root().render(), height=380)
        st.caption("Rouge : vous · vert : vos épiceries · © les contributeurs d'OpenStreetMap")
        show_ad(ads.pasta_skyscraper(), "eg-ad-center")  # fake ad: the empty space under the map, next to the list

    # Step 11 — the AI explanation (asked only once, then remembered)
    if "explanation" not in st.session_state:
        try:
            with st.spinner("L'IA rédige un résumé…"):
                st.session_state.explanation = eg.explain_result(letter, options, language="French")
        except Exception as problem:
            st.session_state.explanation = None
            show_error(problem)
    if st.session_state.explanation:
        st.success(f"✨ {no_math(st.session_state.explanation)}  \n*— écrit par l'IA*")

    # Navigation: back to the 3 options (free, nothing is searched again) or start again
    left, right = st.columns(2)
    back_to = "stores" if letter == "U" else "options"
    if left.button("← Revenir aux magasins" if letter == "U" else "← Revenir aux options"):
        st.session_state.pop("explanation", None)  # the explanation belongs to this option: ask again for the next one
        go_to(back_to)
    if right.button("🔄 Nouvelle recherche", type="primary", key="new_search_result"):
        new_search()


# =====================================================================
# Footer (every screen): disclaimer + credits
# =====================================================================

st.divider()
st.caption(f"ℹ️ {DISCLAIMER}")
st.caption("Prix : [épiceries.ca](https://epiceries.ca) · Circulaires : [Economilk](https://economilk.ca) · "
           "Codes postaux : [GeoNames](https://www.geonames.org) (CC-BY 4.0) · "
           f"Cartes : © les contributeurs d'OpenStreetMap · IA : {eg.AI_NAME}")
if eg.STORES_PROVIDER == "file" and eg.stores_file_date():
    # The stores come from our file: say how recent it is
    st.caption(f"Liste des épiceries : données OpenStreetMap (ODbL) du {eg.stores_file_date()}")
