# app.py — the EpicerIA website (Streamlit), in French (project first called "EasyGrocery")
#
# What: the 4 screens of the approved mockup:
#   1. "Accueil"      — the inputs (postal code, radius, trip type, grocery list)
#   2. "Précisions"   — which kind of each product (all questions on one screen)
#   3. "Vos 3 options" — options A, B, C as cards ("trajet multiple")
#      or "Vos magasins" — every nearby store, best first ("trajet unique")
#      (temporary: "Comment ce prix est calculé" under each total, see SHOW_CALCULATION)
#   4. "Votre liste"  — shopping list per store + map + AI explanation
# How:  all the logic comes from easygrocery.py (import easygrocery as eg).
#       This file only shows screens and remembers the results.
# Run:  py -m streamlit run app.py
#
# Important Streamlit idea: the WHOLE script runs again after every click.
# So every result (and every AI answer!) is saved in st.session_state,
# otherwise we would call épiceries.ca and Gemini again at each click.

import html
import os
from datetime import date

import streamlit as st

# On Streamlit Community Cloud the keys are in "Secrets" (not in Windows).
# Copy them to the environment BEFORE importing easygrocery (which reads them).
try:
    for key_name in ["ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY"]:
        if key_name in st.secrets:
            os.environ[key_name] = st.secrets[key_name]
except FileNotFoundError:
    pass  # on our computer there is no secrets file: the key comes from Windows (setx)

import easygrocery as eg  # noqa: E402  (must come after the key is ready)


# =====================================================================
# Page setup, texts and small helpers
# =====================================================================

APP_NAME = "EpicerIA"  # name shown to users (renamed from "EasyGrocery" on 2026-10-22)

st.set_page_config(page_title=APP_NAME, page_icon="🛒", layout="centered")

# Must always be visible (project rule + épiceries.ca terms)
DISCLAIMER = (
    "Projet étudiant · prix indicatifs d'épiceries.ca (mis à jour environ chaque semaine, "
    "erreurs ou retards possibles) · disponibilité en magasin non garantie · "
    "cette application utilise l'IA, et l'IA peut se tromper · vérifiez toujours en magasin. "
    f"{APP_NAME} n'est affilié à aucune épicerie."
)

OPTION_TITLES = {"A": "Un seul magasin", "B": "Le moins cher", "C": "Équilibré (2 magasins max)",
                 "U": "Trajet unique"}  # "U" = the store chosen on the "Vos magasins" screen
TRIP_TYPES = {"multiple": "🗺️ Trajet multiple (jusqu'à 3 magasins)", "unique": "🏪 Trajet unique (1 magasin)"}
STEP_NAMES = {"form": (1, "Accueil"), "clarify": (2, "Précisions"),
              "options": (3, "Vos 3 options"), "stores": (3, "Vos magasins"),
              "result": (4, "Votre liste et la carte")}

# Temporary (2026-11-05, asked by Gustavo): screen 3 shows how each total is calculated, product
# by product (see show_calculation). False → hidden again, nothing else changes.
SHOW_CALCULATION = True

# A little CSS for the "modern" look of the mockup (big prices, small grey notes)
st.markdown("""
<style>
.eg-price {font-size: 2rem; font-weight: 600; margin: 0.2rem 0;}
.eg-label {font-size: 0.85rem; color: #5F6B65; margin: 0;}
.eg-badge {display: inline-block; background: #E1F5EE; color: #085041; font-size: 0.8rem;
           padding: 2px 10px; border-radius: 999px;}
.eg-note {font-size: 0.8rem; color: #5F6B65;}
</style>
""", unsafe_allow_html=True)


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


def compared_note():
    """The note under the totals of screen 3: which quantity of each product they are for."""
    asked, not_converted, others = [], [], False
    for word, row in st.session_state.price_table.items():
        product = next((p for p in row.values() if p is not None), None)
        quantity = (product or {}).get("quantity")
        if quantity and quantity["amount"]:
            asked.append(f"{word} : {compared_text(quantity)}")
        elif product is not None:
            others = True  # compared for 1 kg / 1 L / 1 unit
            if quantity:   # e.g. "2 L" of a product sold per 100 g
                not_converted.append(f"{word} ({asked_text(*quantity['asked'])})")
    if not asked and not not_converted:  # the list asks no quantity
        text = ("⚖️ Prix pour 1 kg / 1 L / 1 unité de chaque produit, pour comparer équitablement. "
                "Le prix des emballages est dans le détail.")
    else:
        compared = [f"les quantités de votre liste ({' · '.join(asked)})"] if asked else []
        if others:
            compared.append(f"1 kg / 1 L / 1 unité {'des autres produits' if asked else 'de chaque produit'}")
        text = f"⚖️ Prix pour {' et pour '.join(compared)}, pour comparer équitablement."
        if not_converted:
            text += f" Quantité non convertie : {', '.join(not_converted)}."
        text += " Le nombre d'emballages à acheter est dans le détail."
    st.markdown(f'<p class="eg-note">{html.escape(text)}</p>', unsafe_allow_html=True)


def old_prices_note():
    """Say which nearby chains are not compared because épiceries.ca has not read them for a long time."""
    old = st.session_state.get("old_price_chains", [])
    if old:
        names = ", ".join(eg.CHAIN_NAMES[chain] for chain in old)
        st.caption(f"⏳ Non comparé : {names} (prix d'épiceries.ca vieux de plus de {eg.MAX_PRICE_AGE_DAYS} jours).")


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
            if quantity.get("packages"):
                to_pay = f"{quantity['packages']} × {money(product['price'])} = {money(eg.to_pay(product))}"
            elif quantity.get("amount"):
                to_pay = f"≈ {money(eg.to_pay(product))} (nombre d'emballages inconnu)"
            else:
                to_pay = f"1 emballage = {money(product['price'])}"
            # "nowrap": the cards of the 3 options are narrow, keep "(50 kg)" and "= 80,00 $" on one line
            lines.append(f"**{html.escape(word)}** · {eg.CHAIN_NAMES[chain]}  \n"
                         f"{money(product['unit_price'])}/{product['unit']} × {number_text(round(times, 2))} "
                         f"<span style='white-space:nowrap'>({compared})</span> "
                         f"<span style='white-space:nowrap'>= <b>{money(eg.reference_cost(product))}</b></span>  \n"
                         f"<span class='eg-note'>à payer : {to_pay}</span>")
        lines.append(f"**Total = {money(option['total'])}** (la même quantité dans chaque épicerie)  \n"
                     f"<span class='eg-note'>À payer (emballages entiers) ≈ {money(option['package_total'])}</span>")
        st.markdown("\n\n".join(lines), unsafe_allow_html=True)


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
    else:
        st.error(f"Oups, la recherche s'est arrêtée : {text}")


@st.cache_data(show_spinner=False)
def coordinates_of(postal_code):
    """Same as eg.get_coordinates, but remembered: the same postal code is asked to
    geocoder.ca only once (its free version blocks quick repeated requests).
    Errors are not remembered, so a failed request can be tried again."""
    return eg.get_coordinates(postal_code)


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
# Header (every screen): title + progress bar
# =====================================================================

st.title(f"🛒 {APP_NAME}")
st.caption("Votre épicerie au meilleur prix, tout près de chez vous")
step_number, step_name = STEP_NAMES[stage]
st.progress(step_number / 4, text=f"Étape {step_number} sur 4 · {step_name}")


# =====================================================================
# Screen 1 — Accueil: the 3 inputs
# =====================================================================

if stage == "form":
    with st.form("search"):
        left, right = st.columns(2)
        postal_code_text = left.text_input("📍 Code postal", placeholder="H2X 1Y4")
        radius = right.pills("📏 Rayon", [2, 5, 10], default=5, required=True,
                             format_func=lambda value: f"{value} km")
        trip = st.pills("🚗 Type de trajet", list(TRIP_TYPES), default="multiple", required=True,
                        format_func=TRIP_TYPES.get)
        grocery_text = st.text_area("📝 Votre liste (français, anglais ou texte libre)",
                                    placeholder="épinards, tomates")
        submitted = st.form_submit_button("🔍 Trouver les meilleurs prix", type="primary")

    if submitted:
        try:
            # Step 1 — check and clean the 3 inputs
            postal_code, grocery_list, radius_km = eg.read_inputs(postal_code_text, grocery_text, radius)
            missing_keys = eg.missing_ai_keys()  # the AI keys we need but do not have
            if missing_keys:
                raise RuntimeError(f"clé(s) absente(s) : {', '.join(missing_keys)} (voir le README, section 3.2).")

            with st.status("Recherche en cours…", expanded=True) as status:
                # Steps 2 and 3 — where is the user, which stores are near
                st.write("📍 Localisation du code postal…")
                latitude, longitude = coordinates_of(postal_code)
                st.write("🏪 Recherche des épiceries à proximité…")
                nearby_stores = eg.find_nearby_stores(latitude, longitude, radius_km)
                nearby_chains = [store["chain"] for store in nearby_stores]

                # Step 4 — understand the list (AI), e.g.
                # [{"label": "lait 2% biologique", "search": "lait 2%", "details": ["biologique"]}]
                st.write("🧠 Lecture de votre liste…")
                grocery_items = eg.understand_list(grocery_list)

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
                postal_code=postal_code, grocery_list=grocery_list, radius_km=radius_km, trip=trip,
                latitude=latitude, longitude=longitude, nearby_stores=nearby_stores,
                nearby_chains=nearby_chains, grocery_items=grocery_items, search_results=search_results,
                cut_words=cut_words, kinds_per_word=kinds_per_word, wanted_kinds=wanted_kinds,
            )
            go_to("clarify")
        except Exception as problem:  # any error → clear message, the user can try again
            show_error(problem)


# =====================================================================
# Screen 2 — Précisions: which kind of each product (all on one screen)
# =====================================================================

elif stage == "clarify":
    stores_text = ", ".join(f"{eg.CHAIN_NAMES[s['chain']]} ({km(s['distance_km'])})"
                            for s in st.session_state.nearby_stores)
    st.info(f"🏪 {len(st.session_state.nearby_stores)} épiceries à moins de "
            f"{st.session_state.radius_km:g} km : {stores_text}")
    if eg.LOCATION_PROVIDER == "geonames":
        # The GeoNames file only knows the zone (3 first characters): distances are approximate
        st.caption(f"📍 Position approximative : centre de la zone {st.session_state.postal_code[:3]} "
                   "(les distances sont approximatives).")

    # The quantities of the list, shown with each product, e.g. "riz" → " (50 kg)"
    asked = {item["label"]: f" ({asked_text(item['quantity'], item['quantity_unit'])})"
             for item in st.session_state.grocery_items if item.get("quantity")}

    # Brands written in the list, e.g. "Great Value (beurre d'arachide)": not searched, only said (2026-11-10)
    brands = [f"{item['brand']} ({item['label']})" for item in st.session_state.grocery_items if item.get("brand")]
    if brands:
        st.caption(f"ℹ️ Marques non prises en compte : {', '.join(brands)}. EpicerIA compare les produits "
                   "équivalents de toutes les marques pour trouver le prix le plus bas.")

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
    if right.button("Comparer les prix →", type="primary"):
        try:
            with st.spinner("Comparaison des prix dans chaque épicerie…"):
                # Step 7 — the matching product in each chain (AI + latest prices of each chain)
                price_table, old_price_chains = eg.pick_matching_products(
                    choices, st.session_state.search_results, st.session_state.nearby_chains,
                    st.session_state.kinds_per_word,  # kinds NOT to pick
                    cut_words=st.session_state.cut_words)  # searched again with the chosen kind
                # Step 8 — the quantities of the list (e.g. 50 kg of rice = 7 bags of 8 kg), then options A, B, C (math)
                price_table = eg.apply_quantities(price_table, st.session_state.grocery_items)
                store_distances = {s["chain"]: s["distance_km"] for s in st.session_state.nearby_stores}
                options = eg.calculate_options(price_table, store_distances)
                # "Trajet unique": also the cost in each store, to choose one (math only, no AI)
                ranking = eg.rank_single_stores(price_table, store_distances)
            st.session_state.update(user_choices=choices, price_table=price_table, options=options,
                                    ranking=ranking, old_price_chains=old_price_chains)
            go_to("stores" if st.session_state.get("trip") == "unique" else "options")
        except Exception as problem:
            show_error(problem)


# =====================================================================
# Screen 3 — Vos 3 options: A, B, C as cards
# =====================================================================

elif stage == "options":
    options = st.session_state.options
    option_a = options["A"]
    # The cheapest possible option gets the trophy
    cheapest = min((o["total"] for o in options.values() if o is not None))

    columns = st.columns(3)
    for column, (letter, option) in zip(columns, options.items()):
        with column.container(border=True):
            if option is None:
                st.markdown(f'<p class="eg-label">{letter} · {OPTION_TITLES[letter]}</p>', unsafe_allow_html=True)
                st.markdown("**Impossible**")
                st.caption("Aucun magasin n'a toute votre liste.")
                continue
            trophy = "🏆 " if option["total"] == cheapest else ""
            st.markdown(f'<p class="eg-label">{trophy}{letter} · {OPTION_TITLES[letter]}</p>'
                        f'<p class="eg-price">{money(option["total"])}</p>', unsafe_allow_html=True)
            st.markdown(eg.store_names(option))
            if option_a is not None and option["total"] < option_a["total"]:
                saving = option_a["total"] - option["total"]
                st.markdown(f'<span class="eg-badge">−{money(saving)} · {len(option["stores"])} magasins</span>',
                            unsafe_allow_html=True)
            if st.button("Choisir", key=f"choose_{letter}",
                         type="primary" if option["total"] == cheapest else "secondary"):
                st.session_state.chosen_letter = letter
                go_to("result")
            show_calculation(option)

    compared_note()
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

    st.markdown("Un seul arrêt : voici ce que coûte votre liste dans chaque épicerie à proximité.")
    incomplete_title_shown = False
    for option in ranking:
        chain = option["stores"][0]
        missing_here = option["missing_here"]  # products sold in other stores, not in this one
        if missing_here and not incomplete_title_shown:
            # The ranking puts these stores last: their total is for fewer products
            st.caption("Ces épiceries n'ont pas toute votre liste :")
            incomplete_title_shown = True
        is_best = best_single is not None and option["stores"] == best_single["stores"]
        with st.container(border=True):
            left, middle, right = st.columns([3, 2, 1.3], vertical_alignment="center")
            trophy = "🏆 " if is_best else ""
            left.markdown(f"**{trophy}{eg.CHAIN_NAMES[chain]}**  \n"
                          f"<span class='eg-note'>{km(option['distance_km'])}</span>", unsafe_allow_html=True)
            if missing_here:
                # Fewer products → a lower total: shown small, so it does not look cheaper
                found = len(option["items"])
                wanted = found + len(missing_here)
                middle.markdown(f'<p class="eg-label">{money(option["total"])} pour {found} '
                                f'{"produit" if found == 1 else "produits"} sur {wanted}</p>'
                                f"<span class='eg-note'>⚠️ Il manque ici : {html.escape(', '.join(missing_here))}</span>",
                                unsafe_allow_html=True)
            else:
                middle.markdown(f'<p class="eg-price" style="font-size:1.5rem">{money(option["total"])}</p>',
                                unsafe_allow_html=True)
                if best_single is not None and not is_best:
                    extra = round(option["total"] - best_single["total"], 2)
                    note = f"+{money(extra)} par rapport au moins cher" if extra > 0 else "même prix que le moins cher"
                    middle.markdown(f'<span class="eg-note">{note}</span>', unsafe_allow_html=True)
            if right.button("Choisir", key=f"choose_store_{chain}", type="primary" if is_best else "secondary"):
                st.session_state.chosen_letter = "U"
                st.session_state.chosen_store = option  # kept apart from the options A, B, C
                go_to("result")
            show_calculation(option)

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

    if letter == "U":
        st.subheader(f"{OPTION_TITLES[letter]} · {eg.store_names(option)}")
    else:
        st.subheader(f"Option {letter} · {OPTION_TITLES[letter]} · {eg.store_names(option)}")
    left, right = st.columns(2)

    # Left: what to buy in each store
    with left:
        for chain in option["stores"]:
            store = stores_by_chain[chain]
            with st.container(border=True):
                st.markdown(f"**{eg.CHAIN_NAMES[chain]}** · {km(store['distance_km'])}  \n"
                            f"<span class='eg-note'>{french_address(store)}</span>", unsafe_allow_html=True)
                for word, (item_chain, product) in option["items"].items():
                    if item_chain != chain:
                        continue
                    # When épiceries.ca read this price in this chain, and if it is a sale
                    read_on = ""
                    if product.get("date"):
                        age = days_ago(product["date"])
                        if age > eg.OLD_PRICE_WARNING_DAYS:
                            # Read more than a week ago: the sale may have ended, or the product may be out of
                            # stock (test of 2026-10-30: 3 such IGA products were "en rupture de stock")
                            read_on = (f" · ⚠️ prix relevé le {french_date(product['date'])} (il y a {age} jours) : "
                                       "vérifiez le prix et la disponibilité")
                        else:
                            read_on = f" · prix relevé le {french_date(product['date'])}"
                    sale = " · en rabais" if product.get("discounted") else ""
                    # Other products of the same kind in this store, in case this one is missing (2026-10-30)
                    others = []
                    for other in product.get("others", []):
                        old = ""
                        if other.get("date") and days_ago(other["date"]) > eg.OLD_PRICE_WARNING_DAYS:
                            old = f", ⚠️ prix du {french_date(other['date'])}"
                        others.append(f"[{other['name']}]({other['link']}) ({brand_and_size(other)}, "
                                      f"{money(other['price'])}{old})")
                    other_choices = (f"  \n<span class='eg-note'>↳ Si ce produit manque : {' ou '.join(others)}</span>"
                                     if others else "")
                    # The quantity of the list (e.g. 50 kg of rice): how many packages, and what they cost
                    for_quantity = ""
                    quantity = product.get("quantity")
                    if quantity and quantity["amount"] and quantity["packages"]:
                        for_quantity = (f"  \n🧮 Pour {compared_text(quantity)} : {quantity['packages']} × "
                                        f"{money(product['price'])} = **{money(eg.to_pay(product))}**")
                    elif quantity and quantity["amount"]:
                        # Size unknown or not trusted (e.g. a pack of 24 bottles with the size of one bottle)
                        for_quantity = (f"  \n🧮 Pour {compared_text(quantity)} : ≈ **{money(eg.to_pay(product))}** "
                                        "(nombre d'emballages inconnu : vérifiez le format en magasin)")
                    elif quantity:
                        for_quantity = (f"  \n🧮 Quantité « {asked_text(*quantity['asked'])} » non convertie : "
                                        "prix d'un emballage")
                    st.markdown(f"[{product['name']}]({product['link']}) · {brand_and_size(product)} — "
                                f"**{money(product['price'])}**{for_quantity}  \n"
                                f"<span class='eg-note'>{product['kind']} · "
                                f"{money(product['unit_price'])}/{product['unit']}{read_on}{sale}</span>{other_choices}",
                                unsafe_allow_html=True)
        st.markdown(f"**À payer (emballages) ≈ {money(option['package_total'])}**")
        # The store websites show the price and stock of the store chosen ON THEIR SITE
        # (test of 2026-10-30: iga.ca said "en rupture de stock" for IGA Atwater, not for the store near the user)
        st.caption("ℹ️ Sur le site de chaque épicerie, le prix et la disponibilité affichés sont ceux du magasin "
                   "choisi sur ce site.")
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
        st.iframe(shopping_map._repr_html_(), height=380)  # the folium map as a small web page
        st.caption("Rouge : vous · vert : vos épiceries · © les contributeurs d'OpenStreetMap")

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
    if left.button("← Revenir aux magasins" if letter == "U" else "← Revenir aux 3 options"):
        st.session_state.pop("explanation", None)  # the explanation belongs to this option: ask again for the next one
        go_to(back_to)
    if right.button("🔄 Nouvelle recherche", type="primary", key="new_search_result"):
        new_search()


# =====================================================================
# Footer (every screen): disclaimer + credits
# =====================================================================

st.divider()
st.caption(f"ℹ️ {DISCLAIMER}")
st.caption("Prix : [épiceries.ca](https://epiceries.ca) · Codes postaux : [GeoNames](https://www.geonames.org) (CC-BY 4.0) · "
           f"Cartes : © les contributeurs d'OpenStreetMap · IA : {eg.AI_NAME}")
if eg.STORES_PROVIDER == "file" and eg.stores_file_date():
    # The stores come from our file: say how recent it is
    st.caption(f"Liste des épiceries : données OpenStreetMap (ODbL) du {eg.stores_file_date()}")
