"""ads.py — FAKE ads of EpicerIA (demo asked by the team, 2026-11-23): where ads could go on the site.

The brands and the offers are FICTIONAL (mockups of the team: Tavolino, Croquelune, Clairval). Every ad says
« Publicité » and « Offre fictive (maquette) ». Nothing is sent anywhere (no ad network) and the ads do not depend
on the user's list. The look and the movements are in ads.css; app.py shows them only if SHOW_ADS is True.

Each function returns ONE piece of HTML without line breaks (a blank line would end the HTML for Streamlit).
"$" is written "&#36;": Streamlit reads two "$" in the same text as a math formula.
"""

DOLLAR = "&#36;"
FAKE = '<p class="eg-ad-fake">Offre fictive (maquette)</p>'
TAG = '<span class="eg-ad-tag">Publicité</span>'


# ----- The drawings (SVG: sharp at any size) -----

def pasta_package(width=78):
    """The package of Tavolino pasta: a window with spaghetti, a green band with the name."""
    spaghetti = "".join(f'<line x1="{x}" y1="26" x2="{x}" y2="98"/>' for x in (28, 39, 50, 61, 72))
    return (f'<svg class="eg-ad-pasta-pack" viewBox="0 0 100 180" width="{width}" height="{width * 1.8:.0f}" '
            'aria-hidden="true">'
            '<rect x="2" y="2" width="96" height="176" rx="8" fill="#F4DC94"/>'
            '<rect x="13" y="16" width="74" height="92" rx="6" fill="#FBF0C8"/>'
            f'<g stroke="#D4A843" stroke-width="4" stroke-linecap="round">{spaghetti}</g>'
            '<rect x="2" y="122" width="96" height="30" fill="#2F5E2A"/>'
            '<text x="50" y="142" text-anchor="middle" font-size="13" font-weight="700" letter-spacing="2" '
            'fill="#FFFFFF">TAVOLINO</text></svg>')


def cereal_box(width=120, bowl=True):
    """The red box of Croquelune cereal (a moon on the label); with bowl=True, a bowl where rings fall."""
    height = 170 if bowl else 124
    box = ('<polygon points="22,24 98,24 90,8 30,8" fill="#A33232"/>'
           '<rect x="22" y="24" width="76" height="98" fill="#C94C4C"/>'
           '<rect x="32" y="34" width="56" height="64" rx="5" fill="#FAF0DA"/>'
           '<text x="60" y="51" text-anchor="middle" font-size="10" font-weight="700" fill="#3A2312">CROQUE</text>'
           '<text x="60" y="63" text-anchor="middle" font-size="10" font-weight="700" fill="#3A2312">LUNE</text>'
           '<circle cx="58" cy="82" r="11" fill="#F0C75A"/><circle cx="63" cy="78" r="10" fill="#FAF0DA"/>')
    if bowl:
        rings = "".join(f'<circle class="eg-ad-ring" cx="{x}" cy="{y}" r="6"/>'
                        for x, y in ((40, 128), (54, 124), (68, 128), (82, 130)))
        box += ('<ellipse cx="60" cy="162" rx="42" ry="6" fill="#D9B04A"/>'
                f'<g fill="none" stroke="#B87A3D" stroke-width="4">{rings}</g>'
                '<path d="M12 132 Q60 178 108 132 Z" fill="#FFFFFF" stroke="#3A2312" stroke-width="3"/>')
    return (f'<svg class="eg-ad-cereal-box" viewBox="0 0 120 {height}" width="{width}" '
            f'height="{width * height / 120:.0f}" aria-hidden="true">{box}</svg>')


def milk_carton(width=46):
    """The Clairval milk carton with « 20 g » (of proteins) on its band."""
    return (f'<svg class="eg-ad-milk-carton" viewBox="0 0 50 90" width="{width}" height="{width * 1.8:.0f}" '
            'aria-hidden="true">'
            '<polygon points="4,22 46,22 39,4 11,4" fill="#E3E8FF"/>'
            '<rect x="4" y="22" width="42" height="66" fill="#FFFFFF"/>'
            '<rect x="4" y="46" width="42" height="20" fill="#5B7FE0"/>'
            '<text x="25" y="60" text-anchor="middle" font-size="11" font-weight="700" fill="#FFFFFF">20 g</text>'
            '</svg>')


# ----- The ads -----

def pasta_skyscraper():
    """Tall ad (170 px wide): « 2 pour 5 $ » pâtes Tavolino."""
    return (f'<aside class="eg-ad eg-ad-sky eg-ad-pasta" aria-label="Publicité fictive : pâtes Tavolino, 2 pour 5 {DOLLAR}">'
            f'{TAG}<p class="eg-ad-pasta-two">2 pour</p><p class="eg-ad-price">5 {DOLLAR}</p>'
            '<p class="eg-ad-name">Pâtes Tavolino</p><p class="eg-ad-small">Spaghetti, penne ou fusilli</p>'
            f'{pasta_package()}<p class="eg-ad-small">Format de 450 g</p>'
            f'<span class="eg-ad-button">Voir l\'offre</span>{FAKE}</aside>')


def cereal_skyscraper():
    """Tall ad (170 px wide): « 2 $ de rabais » céréales Croquelune, with a coupon."""
    return (f'<aside class="eg-ad eg-ad-sky eg-ad-cereal" aria-label="Publicité fictive : 2 {DOLLAR} de rabais sur les '
            f'céréales Croquelune">{TAG}<p class="eg-ad-price">2 {DOLLAR}</p><p class="eg-ad-off">DE RABAIS</p>'
            '<p class="eg-ad-small">sur les céréales</p><p class="eg-ad-name">Croquelune</p>'
            f'{cereal_box()}<div class="eg-ad-coupon"><p class="eg-ad-coupon-title">COUPON</p>'
            '<p class="eg-ad-small">Valide jusqu\'au</p><p class="eg-ad-coupon-date">31 déc. 2026</p></div>'
            f'<span class="eg-ad-button">Obtenir le coupon</span>{FAKE}</aside>')


def milk_skyscraper():
    """Tall ad (170 px wide): lait haute protéine Clairval (the banner as a tall ad, for the sides of screens 3 and 4)."""
    return ('<aside class="eg-ad eg-ad-sky eg-ad-milk" aria-label="Publicité fictive : lait haute protéine Clairval, '
            f'20 g de protéines par portion de 250 ml">{TAG}<p class="eg-ad-price">20 g</p>'
            '<p class="eg-ad-off">PROTÉINES</p><p class="eg-ad-small">par portion de 250 ml</p>'
            '<p class="eg-ad-name">Clairval</p><p class="eg-ad-small">Lait haute protéine</p>'
            f'{milk_carton(width=72)}<span class="eg-ad-button">En savoir plus</span>{FAKE}</aside>')


def milk_banner():
    """Wide ad: lait haute protéine Clairval."""
    return ('<aside class="eg-ad eg-ad-banner eg-ad-milk" aria-label="Publicité fictive : lait haute protéine Clairval">'
            f'{TAG}{milk_carton()}<div class="eg-ad-banner-text"><p class="eg-ad-banner-title">Lait haute protéine '
            'Clairval</p><p class="eg-ad-small">20 g de protéines par portion de 250 ml</p>'
            f'{FAKE}</div><span class="eg-ad-button">En savoir plus</span></aside>')


def cereal_banner():
    """Wide ad: the Croquelune coupon (same offer as cereal_skyscraper)."""
    return (f'<aside class="eg-ad eg-ad-banner eg-ad-cereal" aria-label="Publicité fictive : 2 {DOLLAR} de rabais sur les '
            f'céréales Croquelune">{TAG}{cereal_box(width=64, bowl=False)}<p class="eg-ad-price">2 {DOLLAR}</p>'
            '<div class="eg-ad-banner-text"><p class="eg-ad-banner-title">de rabais sur les céréales Croquelune</p>'
            '<p class="eg-ad-coupon eg-ad-small">Coupon valide jusqu\'au <b>31 déc. 2026</b></p>'
            f'{FAKE}</div><span class="eg-ad-button">Obtenir le coupon</span></aside>')


SKYSCRAPERS = {"pasta": pasta_skyscraper, "cereal": cereal_skyscraper, "milk": milk_skyscraper}


def side_ads(left="pasta", right="cereal"):
    """One tall ad on each side of the page (fixed on the screen, only on wide screens: see ads.css).
    left, right = "pasta", "cereal" or "milk" (the keys of SKYSCRAPERS)."""
    return (f'<div class="eg-ad-sides"><div class="eg-ad-side eg-ad-left">{SKYSCRAPERS[left]()}</div>'
            f'<div class="eg-ad-side eg-ad-right">{SKYSCRAPERS[right]()}</div></div>')
