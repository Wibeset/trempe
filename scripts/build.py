#!/usr/bin/env python3
"""Builds the site: python3 scripts/build.py (standard library only).

Everything that will change at launch is in the settings below. The words are in src/, the look in
assets/site.css. The French words of the lists and of the frame are below, the English ones in
english.py. The pages it writes use relative links, so the site works at a domain's root or in
a folder such as wibeset.github.io/training/.
"""
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import quote, urlsplit

import english


# --- Settings -----------------------------------------------------------------------------------
NAME = "Trempé"
BASE_URL = "https://trempeapp.com/"  # With its final slash. A domain also gets a CNAME file.
APP_STORE_ID = ""  # The number after "id" in the App Store link. Empty: "Coming soon", which is not a link.
TRIAL = 25  # Sessions to try the app (../training-ios, TrialPolicy).
EMAIL = "hello@wibeset.ca"
UPDATED = "30 décembre 2026"  # Shown on the privacy and terms pages. Its English twin is in english.py.
# ------------------------------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

APPLE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.4 12.6c0-2.6 2.1-3.8 2.2-3.9-1.2-1.8-3.1-2-3.7-2-1.6-.2-3.1.9-3.9.9-.8 0-2-.9-3.4-.9-1.7 0-3.3 1-4.2 2.6-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8 1.6 0 2 .8 3.4.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9-.1 0-2.7-1-2.7-4.1ZM13.9 4.9c.7-.9 1.2-2.1 1.1-3.3-1 0-2.3.7-3 1.6-.7.8-1.3 2-1.1 3.2 1.1.1 2.3-.6 3-1.5Z"/></svg>'

ARROW = '<svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'

# The words around the pages.
WORDS = {
    "lang": "fr-CA",
    "locale": "fr_CA",
    "updated": UPDATED,
    "soon": "Bientôt disponible",
    "soon_small": "Bientôt",
    "get": "Télécharger sur l’App Store",
    "get_small": "Obtenir l’app",
    "what": "Journal d’entraînement pour iPhone",
    "og_image": "og-fr.png",
    "og_alt": "Ta routine de A à Z. Ou juste « jambes ».",
    "breadcrumb": "Fil d’Ariane",
    "skip": "Aller au contenu",
    "sections": "Sections",
    "help": "Aide",
    "nav": (("toi", "Crinqué ou relax"), ("app", "L’app")),
    "nav_help": (("routines", "Routines"), ("questions", "Questions")),
    "home_label": "accueil",
    "timers": "Outils et guides",
    "other_timers": "Aussi gratuits",
    "others_say": "Ces outils viennent de {{name}}, un journal d’entraînement pour iPhone. Dans l’app, tu enchaînes les chronos dans une même routine, l’écran te montre les disques à mettre, et chaque séance est notée.",
    "total": "Poids total, barre comprise",
    "bar": "Barre",
    "plates": "Disques de ton gym",
    "unit": "Unité",
    "units": (("kg", "Kilos"), ("lb", "Livres")),
    "load": ("Total", "De chaque côté"),
    "point": ",",
    "care": "Échauffe-toi quelques minutes avant. Si tu as une blessure ou un problème de santé, parles-en à un professionnel. Arrête si un mouvement te fait mal.",
    "what_is": "{{name}} est un journal d’entraînement et un créateur de routines pour iPhone, conçu par Wibeset, au Québec. {{trial}} séances pour tout essayer, puis un seul achat, sans abonnement.",
    "by": "Par <a href=\"https://wibeset.ca\">Wibeset</a>, qui conçoit {{name}}.<br>Publié le {date}.",
    "months": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(),
    "date": "{day} {month} {year}",
    "colon": "\u00a0: ",
    "no_script": "Active JavaScript dans ton navigateur pour utiliser cet outil.",
    "h1": {"disques": "Calculateur de disques pour barre de musculation"},
    "see_app": "Découvrir le journal d’entraînement {{name}}",
    "start": "Lancer le chrono",
    "length": "Durée",
    "timer": "Chrono",
    "close": "Fermer le chrono",
    "sounds": "Sons",
    "pause": "Pause",
    "add_round": "+ 1 tour",
    "ready_made": "Réglages prêts",
    "less": "Moins",
    "more": "Plus",
    "fields": {"work": "Effort, en secondes", "rest": "Repos, en secondes", "rounds": "Tours", "every": "Durée d’un tour, en secondes", "minutes": "Minutes"},
    "sets": {"tabata": (("Classique 20/10", "20,10,8"), ("Débutant 15/15", "15,15,8"), ("Plus long 40/20", "40,20,8")),
             "emom": (("10 minutes", "10,60"), ("20 minutes", "20,60"), ("E2MOM, 20 minutes", "10,120")),
             "amrap": (("7 minutes", "7"), ("12 minutes", "12"), ("20 minutes", "20"))},
    "tagline": "Alors, tu as fait quoi aujourd’hui ?",
    "footer": "Pied de page",
    "home": "Accueil",
    "write": "Nous écrire",
    "makers": "Des mêmes créateurs",
    "made": 'Fait avec <span role="img" aria-label="amour">♥</span> par <a href="https://wibeset.ca">Wibeset</a>, au Canada.',
}

PAGES = [
    # source, folder, title, description, breadcrumb
    ("home", "", f"{NAME} : journal d’entraînement et routines sur iPhone",
     "Crée tes routines d’entraînement de A à Z, ou note simplement « jambes ». Chronos Tabata, AMRAP et EMOM, 12 routines prêtes et tes progrès, sur iPhone.", ""),
    ("tabata", "minuteur-tabata/", f"Minuteur Tabata en ligne, gratuit et sans pub : {NAME}",
     "Un minuteur Tabata gratuit, sans pub ni inscription. Règle l’effort, le repos et les tours, et lis le chrono de loin. 20/10, 8 tours par défaut.", "Minuteur Tabata"),
    ("emom", "minuteur-emom/", f"Minuteur EMOM en ligne, gratuit et sans pub : {NAME}",
     "Un minuteur EMOM gratuit, sans pub ni inscription. Choisis le nombre de tours et leur durée : un signal sonore au début de chaque minute.", "Minuteur EMOM"),
    ("amrap", "minuteur-amrap/", f"Minuteur AMRAP en ligne, avec compteur de tours : {NAME}",
     "Un minuteur AMRAP gratuit, sans pub ni inscription. Choisis la durée, touche « + 1 tour » à chaque tour et vois ton résultat à la fin.", "Minuteur AMRAP"),
    ("choisir", "amrap-emom-ou-tabata/", f"AMRAP, EMOM ou Tabata : lequel choisir ? {NAME}",
     "AMRAP, EMOM et Tabata comparés : durée, repos, intensité et à qui chacun convient. Avec une courte séance de chaque et son chrono gratuit.", "AMRAP, EMOM ou Tabata ?"),
    ("sans-materiel", "seances-sans-materiel/", f"6 séances sans matériel de moins de 15 minutes : {NAME}",
     "Six séances au poids du corps, de 4 à 12 minutes, sans matériel. Les mouvements, une version plus facile et un chrono gratuit déjà réglé.", "Séances sans matériel"),
    ("disques", "calculateur-de-disques/", f"Calculateur de disques pour barre de musculation : {NAME}",
     "Écris un poids et vois quels disques mettre de chaque côté de la barre, en kg ou en lb. Gratuit, avec ta barre et les disques de ton gym.", "Calculateur de disques"),
    ("assistance", "assistance/", f"Assistance : {NAME}",
     f"Une question sur {NAME}, tes routines ou ton journal ? Les réponses, et comment nous écrire.", "Assistance"),
    ("confidentialite", "confidentialite/", f"Confidentialité : {NAME}",
     f"{NAME} n’a ni compte ni serveur : tes entraînements restent sur ton iPhone. Voici le détail.", "Confidentialité"),
    ("conditions", "conditions/", f"Conditions d’utilisation : {NAME}",
     f"Les conditions d’utilisation de {NAME} : l’essai, l’achat unique, ta santé et tes données.", "Conditions"),
]

FAQ = [
    ("Est-ce que je peux créer mes propres routines ?", "Oui, de A à Z. Tu assembles des blocs (échauffement, force, Tabata, AMRAP, EMOM, retour au calme), tu choisis les exercices, les séries, les charges et les repos, et tu les remets dans l’ordre que tu veux."),
    ("Je ne veux rien compter. Est-ce pour moi ?", "Oui. Touche « Jambes » et c’est noté. Ça compte autant que le reste : pour ta semaine, ton calendrier et tes jalons."),
    ("Je débute. Je commence par quoi ?", f"À la première ouverture, tu choisis combien de fois tu veux bouger par semaine et si tu as du matériel. {NAME} te suggère ensuite des routines que tu peux faire."),
    ("Faut-il du matériel ?", "Non. Huit des douze routines incluses se font sans rien. Si tu as des poids, il y a de quoi t’occuper aussi."),
    ("Est-ce que je peux essayer avant d’acheter ?", f"Oui. Tu notes {TRIAL} séances pour tout essayer. Ensuite, c’est un seul achat, jamais d’abonnement. Sans l’achat, les chronos restent gratuits et ton journal reste lisible et exportable. Les remboursements passent par Apple."),
    ("Mes données sont-elles privées ?", "Oui. Il n’y a ni compte, ni serveur, ni publicité. Ton journal est enregistré sur ton iPhone et nous ne le recevons jamais."),
    ("Et si je change d’iPhone ?", f"{NAME} ne synchronise pas avec iCloud pour le moment. Ton journal fait partie de la sauvegarde de ton iPhone et revient quand tu la restaures."),
    ("Puis-je sortir mes données ?", "Oui, en tout temps. Le journal s’exporte en fichier CSV, qui s’ouvre dans Numbers ou Excel."),
    ("Sur quels appareils ?", "Sur iPhone, avec iOS 18 ou plus récent. L’app sera offerte en français et en anglais dès le lancement."),
]


# The routines the app comes with (../training-ios, RoutineLibrary.swift): poster, name, length, exercises, filters.
ROUTINES = [
    ("huit-fois-vingt", "Huit fois vingt", "4 min", "Tabata. Fentes sautées et gainage", "libre court"),
    ("cinq-par-cinq", "Cinq par cinq", "5 × 5", "Force. Squat, développé couché, rowing", "charge"),
    ("chaque-minute", "Chaque minute", "12 min", "EMOM. Pompes et squats", "libre court"),
    ("douze-minutes", "Douze minutes", "12 min", "AMRAP. Burpees, swings et squats", "charge court"),
    ("souffle-court", "Souffle court", "10 min", "Tabata. Montées de genoux et corde à sauter", "libre court"),
    ("lechelle", "L’échelle", "18 min", "Pyramide. Pompes et relevés de jambes", "libre"),
    ("dix-minutes-de-calme", "Dix minutes de calme", "10 min", "Hanches, dos et épaules", "libre court"),
    ("vingt-et-un", "Vingt et un, quinze, neuf", "15 min", "For time. Thrusters et tractions", "charge"),
    ("ventre-solide", "Ventre solide", "7 min", "Tabata. Gainage, grimpeurs, relevés de jambes", "libre court"),
    ("haut-du-corps", "Haut du corps", "3 blocs", "Force. Épaules, dos et dips", "charge"),
    ("sept-minutes", "Sept minutes", "7 min", "AMRAP. Des burpees, c’est tout", "libre court"),
    ("cent-pompes", "Cent pompes", "15 min", "For time. Au poids du corps", "libre"),
]
# The app's formats (WorkoutFormat.swift): name, length, what it asks for, then a session (RoutineLibrary.swift):
# its name, its lines, and how it goes.
FORMATS = [
    ("tabata", "Tabata", "4 min", "De courts efforts à fond, suivis de repos plus courts encore.",
     "Huit fois vingt", [("Fentes sautées", "20 s"), ("Repos", "10 s"), ("Gainage", "20 s"), ("Repos", "10 s")], "Huit efforts de 20 secondes en tout."),
    ("amrap", "AMRAP", "12 min", "Le plus de tours possible avant la fin, à un rythme que tu peux tenir.",
     "Douze minutes", [("Burpees", "10"), ("Swings", "15"), ("Squats", "20")], "Et tu recommences, jusqu’à la fin."),
    ("emom", "EMOM", "12 min", "Un effort au début de chaque minute. Ce qui en reste sert de repos.",
     "Chaque minute", [("Pompes", "12"), ("Squats", "15")], "Plus tu vas vite, plus tu te reposes."),
    ("for-time", "For time", "15 min max", "Tout le travail, aussi vite que possible, avec de beaux mouvements.",
     "Vingt et un, quinze, neuf", [("Thrusters", "21, 15, 9"), ("Tractions", "21, 15, 9")], "Ton temps est noté, pour le battre la prochaine fois."),
    ("force", "Force", "5 × 5", "Des séries lourdes et de vrais repos.",
     "Cinq par cinq", [("Squat arrière", "5 × 5"), ("Développé couché", "5 × 5"), ("Rowing barre", "5 × 5")], "Deux minutes de repos entre les séries."),
    ("pyramide", "Pyramide", "18 min", "Une répétition de plus à chaque barreau, puis on redescend.",
     "L’échelle", [("Pompes", "1 à 10, puis 10 à 1"), ("Relevés de jambes", "Autant")], "Le milieu est le plus dur. Après, ça descend."),
    ("libre", "Libre", "À toi de voir", "Un chronomètre, et tu fais ce que tu veux.",
     "Ce qui te tente", [("Un cours de yoga", ""), ("Une partie de hockey", ""), ("Une heure de grimpe", "")], "Tout compte, tout se note."),
    ("calme", "Calme", "10 min", "Doucement, sans compter.",
     "Dix minutes de calme", [("Hanches", "4 min"), ("Dos", "3 min"), ("Épaules", "3 min")], "Pour les jours où le corps dit non."),
]
EXERCISES = ["Squat arrière", "Tractions", "Burpees", "Soulevé de terre", "Pompes", "Corde à sauter", "Hip thrust", "Gainage", "Développé couché", "Swings",
             "Fentes sautées", "Dips", "Rameur", "Développé militaire", "Grimpeurs", "Thrusters", "Rowing barre", "Relevés de jambes", "Squat avant", "Curls",
             "Montées de genoux", "Presse à cuisses", "Squats", "Élévations latérales", "Fentes", "Tirage vertical"]
APPS = [
    ("Coutume", "https://coutume.app/fr/", "coutume-icon", "Tes habitudes, un jour à la fois"),
    ("Arpente", "https://arpente.app/fr/", "arpente-icon", "Le journal de tes marches et randonnées"),
    ("Porcom", "https://porcom.app/fr/", "porcom-logo", "Un petit journal pour tout ce que tu regardes"),
    ("Reliure", "https://reliure.me/fr/", "reliure-icon-dark", "Le suivi de tes lectures"),
    ("Dernier Verre", "https://dernierverre.app/fr/", "dernierverre-icon", "Des recettes de cocktails"),
    ("Make a resume", "https://makearesu.me/fr", "makearesume-icon", "Ton CV en ligne"),
]


# Each language, the default one first: its folder, the name the other one gives it, and its words. English borrows the routines' posters and
# filters, and the makers' other sites are in English at their root.
LANGUAGES = [
    {"folder": "", "code": "en", "label": "English", "words": english.WORDS, "pages": english.PAGES, "faq": english.FAQ, "formats": english.FORMATS,
     "exercises": english.EXERCISES, "routines": [(slug, *english.ROUTINES[slug], tags) for slug, *_, tags in ROUTINES],
     "apps": [(name, re.sub(r"fr/?$", "", url), icon, words) for name, url, icon, words in APPS]},
    {"folder": "fr/", "code": "fr", "label": "Français", "words": WORDS, "pages": PAGES, "faq": FAQ, "formats": FORMATS, "exercises": EXERCISES,
     "routines": ROUTINES, "apps": APPS},
]


def versioned(html):
    """Adds a file's fingerprint to its link, so a browser never keeps an old one."""
    def stamp(match):
        digest = hashlib.sha256((ROOT / match[2]).read_bytes()).hexdigest()[:8]
        return f'{match[1]}{match[2]}?v={digest}"'
    return re.sub(r'((?:href|src|srcset|poster)="(?:\.\./)*)(assets/(?:(?:site|timer|plates)\.(?:css|js)|(?:video|routines|formats)/[\w.-]+))"', stamp, html)


def styles(up):
    """site.css inside the page, so nothing holds back its first paint. Only comments and line breaks go."""
    css = re.sub(r"/\*.*?\*/", "", (ROOT / "assets/site.css").read_text(), flags=re.S)
    css = re.sub(r"\s*\n\s*", "\n", css).strip().replace('url("fonts/', f'url("{up}assets/fonts/')
    return f"<style>{css}</style>"


def tiles(up, routines):
    return "\n".join(
        f'<li class="tile" data-tags="{tags}"><div class="card"><img src="{up}assets/routines/{slug}.webp" width="720" height="720" alt="" loading="lazy"></div>'
        f'<h3>{name}</h3><p>{moves}</p><span class="tag">{length}</span></li>' for slug, name, length, moves, tags in routines)


def formats(up, items):
    return "\n".join(
        f'<li class="format{" on" if i == 0 else ""}"><h3><button type="button" aria-expanded="{"true" if i == 0 else "false"}" aria-controls="f-{slug}">'
        f'<span class="f-name">{name}</span><span class="f-what">{words}</span><span class="f-long">{length}</span></button></h3>'
        f'<div class="f-more" id="f-{slug}"><div><div class="f-in">'
        f'<video src="{up}assets/formats/{slug}.mp4" data-poster="{up}assets/formats/{slug}.webp" width="840" height="560" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>'
        f'<p class="f-say">{words}</p><div class="f-eg"><h4>{session}</h4><ul>'
        + "".join(f"<li>{move}<span>{amount}</span></li>" for move, amount in moves) +
        f'</ul><p>{note}</p></div></div></div></div><i class="f-time" aria-hidden="true"></i></li>'
        for i, (slug, name, length, words, session, moves, note) in enumerate(items))


def exercises(names):
    items = "".join(f"<li>{name}</li>" for name in names)
    return f'<div class="belt"><ul>{items}</ul><ul aria-hidden="true">{items}</ul></div>'


def apps(up, sites):
    return "".join(f'<li><a href="{url}"><img src="{up}assets/apps/{icon}.png" width="28" height="28" alt="" loading="lazy">{name}</a></li>'
                   for name, url, icon, words in sites)


# The timers with a page of their own: their fields, each with its first value, its limits and its step.
TIMERS = {
    "tabata": (("work", 20, 5, 300, 5), ("rest", 10, 5, 300, 5), ("rounds", 8, 1, 40, 1)),
    "emom": (("rounds", 12, 1, 60, 1), ("every", 60, 15, 300, 15)),
    "amrap": (("minutes", 12, 1, 60, 1),),
}
GUIDES = {"choisir": "2026-12-30", "sans-materiel": "2026-12-30"}  # The articles, with the day each was published.
TOOLS = (*TIMERS, "disques")  # The pages with a panel.

# The bar and the plates of each unit, as in the app (Load.swift). plates.js has its own copy.
BARS = {"kg": (20, (25, 20, 15, 10, 5, 2.5, 1.25), (40, 60, 80, 100, 120, 140, 160, 180, 200)),
        "lb": (45, (45, 35, 25, 10, 5, 2.5), (95, 135, 155, 185, 205, 225, 275, 315, 405))}


def loads(words, unit):
    """The usual weights and their plates, the heaviest first."""
    bar, plates, totals = BARS[unit]
    rows = ""
    for total in totals:
        side, on = (total - bar) / 2, []
        for plate in plates:
            while side >= plate:
                on.append(f"{plate:g}")
                side -= plate
        assert side == 0, total
        rows += f'<tr><th scope="row">{total} {unit}</th><td>{(" + ".join(on)).replace(".", words["point"])}</td></tr>'
    return f'<div class="table"><table class="loads"><thead><tr><th scope="col">{words["load"][0]}</th><th scope="col">{words["load"][1]}</th></tr></thead><tbody>{rows}</tbody></table></div>'


def plates(words):
    def button(sign, word, way, label):
        return f'<button type="button" data-step="{way}" aria-label="{word}{words["colon"]}{label}">{sign}</button>'
    def number(name, label, value):
        return (f'{button("−", words["less"], -1, label)}<input id="p-{name}" name="{name}" type="number" inputmode="decimal" step="any" min="0" value="{value}">'
                f'{button("+", words["more"], 1, label)}')
    units = "".join(f'<button type="button" data-unit="{unit}" aria-pressed="{str(unit == "kg").lower()}">{label}</button>' for unit, label in words["units"])
    return (f'<form class="setup plates" novalidate>\n<noscript><p>{words["no_script"]}</p></noscript>\n<div class="tabs" role="group" aria-label="{words["unit"]}">{units}</div>\n'
            f'<label for="p-weight">{words["total"]}, <span class="p-unit">kg</span></label>\n<div class="weight">{number("weight", words["total"], 100)}</div>\n'
            f'<div class="barbell" aria-hidden="true"><div id="p-bar-picture"></div></div>\n'
            f'<div role="status"><p class="side-says"><strong id="p-side">25 + 15</strong> <span id="p-each">kg {words["load"][1].lower()}</span></p><p id="p-note"></p></div>\n'
            f'<div class="fields"><div class="field"><label for="p-bar">{words["bar"]}, <span class="p-unit">kg</span></label><div>{number("bar", words["bar"], 20)}</div></div></div>\n'
            f'<p class="rack" id="p-rack">{words["plates"]}</p>\n<div class="tabs" id="p-plates" role="group" aria-labelledby="p-rack"></div>\n</form>')


def setup(words, mode):
    def field(name, value, low, high, step):
        label = words["fields"][name]
        def button(sign, word, way):
            return f'<button type="button" data-step="{way}" aria-label="{word}{words["colon"]}{label}">{sign}</button>'
        return (f'<div class="field"><label for="s-{name}">{label}</label><div>{button("−", words["less"], -1)}'
                f'<input id="s-{name}" name="{name}" type="number" inputmode="numeric" value="{value}" min="{low}" max="{high}" step="{step}">{button("+", words["more"], 1)}</div></div>')
    now = {item[0]: item[1] for item in TIMERS[mode]}
    seconds = (now["rounds"] * (now["work"] + now["rest"]) - now["rest"] if mode == "tabata" else now["rounds"] * now["every"] if mode == "emom" else now["minutes"] * 60)
    total = f"{seconds // 60}:{seconds % 60:02}"  # Written here too, so nothing moves when the script arrives.
    first = ",".join(str(item[1]) for item in TIMERS[mode])
    sets = "".join(f'<button type="button" data-set="{value}" aria-pressed="{str(value == first).lower()}">{label}</button>' for label, value in words["sets"][mode])
    return (f'<form class="setup" novalidate>\n<noscript><p>{words["no_script"]}</p></noscript>\n<p class="length"><span>{words["length"]}</span><output id="total" style="--n:{len(total)}">{total}</output></p>\n<div class="rhythm" aria-hidden="true"></div>\n'
            f'<button type="button" class="pill" id="try" data-mode="{mode}" aria-haspopup="dialog">{words["start"]}{ARROW}</button>\n'
            f'<div class="fields">{"".join(field(*item) for item in TIMERS[mode])}</div>\n'
            f'<div class="tabs" role="group" aria-label="{words["ready_made"]}">{sets}</div>\n</form>')


def dialog(words):
    return f"""  <dialog id="timer" class="effort" aria-label="{words["timer"]}">
    <div class="t-top">
      <button type="button" class="t-round" id="t-close" aria-label="{words["close"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button>
      <p><strong id="t-turn"></strong><br><span id="t-left"></span></p>
      <button type="button" class="t-round" id="t-sound" aria-label="{words["sounds"]}" aria-pressed="true"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9.5v5h3.5L12 18.5v-13L7.5 9.5zM15.5 9a4.2 4.2 0 0 1 0 6M18 6.5a7.8 7.8 0 0 1 0 11"/><path class="mute" d="M4 4l16 16"/></svg></button>
    </div>
    <p id="t-phase" role="status"></p>
    <p id="t-count" aria-hidden="true"></p>
    <div class="t-now"><p id="t-move"></p><p id="t-next"></p></div>
    <div class="t-bars" aria-hidden="true"></div>
    <div class="t-act"><button type="button" id="t-add" hidden>{words["add_round"]}</button><button type="button" id="t-pause">{words["pause"]}</button><div id="t-end" hidden>{cta(words)}</div></div>
  </dialog>"""


def cta(words, small=False):
    size = " small" if small else ""
    if APP_STORE_ID:
        label = words["get_small" if small else "get"]
        return f'<a class="pill{size}" href="https://apps.apple.com/app/id{APP_STORE_ID}">{"" if small else APPLE}{label}</a>'
    return f'<span class="soon{size}">{words["soon_small" if small else "soon"]}</span>'


def typography(html, french=True):
    """Non-breaking spaces, in the text only: never inside tags, scripts or styles."""
    parts = re.split(r"(<script.*?</script>|<style.*?</style>|<[^>]+>)", html, flags=re.S)
    for i in range(0, len(parts), 2):
        if french:
            parts[i] = re.sub(r" ([?!:;»])", "\u00a0\\1", parts[i]).replace("« ", "«\u00a0")
        parts[i] = re.sub(r"(\d) (?=(?:kg|lb|min|s|h|séances|semaines|sessions|weeks)\b)", "\\1\u00a0", parts[i])
    return "".join(parts)


# The same identity as on wibeset.ca, so both sites speak of one maker.
ORGANIZATION = {"@type": "Organization", "@id": "https://wibeset.ca/#organization", "name": "Wibeset", "url": "https://wibeset.ca", "email": EMAIL,
                "logo": "https://wibeset.ca/android-chrome-512x512.png", "sameAs": ["https://github.com/Wibeset"]}


def schema(language):
    code, words, url = language["code"], language["words"], BASE_URL + language["folder"]
    app = {"@type": "MobileApplication", "@id": BASE_URL + "#app", "name": NAME, "description": language["pages"][0][3],
           "operatingSystem": "iOS 18", "applicationCategory": "HealthApplication", "inLanguage": ["en", "fr"], "url": url,
           "image": BASE_URL + "assets/" + words["og_image"], "publisher": {"@id": ORGANIZATION["@id"]}}
    if APP_STORE_ID:
        app["installUrl"] = f"https://apps.apple.com/app/id{APP_STORE_ID}"
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": BASE_URL + "#website", "name": NAME, "url": BASE_URL, "inLanguage": ["en", "fr"], "publisher": {"@id": ORGANIZATION["@id"]}},
        app,
        {"@type": "FAQPage", "inLanguage": code, "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in language["faq"]]},
        ORGANIZATION,
    ]}


def guide_schema(language, url, title, description, crumb, day):
    organization = {"@id": ORGANIZATION["@id"]}
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": url + "#article", "headline": crumb, "description": description, "url": url, "mainEntityOfPage": url, "inLanguage": language["code"],
         "datePublished": day, "dateModified": day, "image": BASE_URL + "assets/" + language["words"]["og_image"], "author": organization, "publisher": organization},
        *timer_schema(language, url, title, description, crumb)["@graph"][1:],
    ]}


def timer_schema(language, url, title, description, crumb):
    home = BASE_URL + language["folder"]
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "@id": url + "#timer", "name": crumb, "description": description, "url": url, "inLanguage": language["code"],
         "applicationCategory": "HealthApplication", "operatingSystem": "Any", "browserRequirements": "Requires JavaScript", "isAccessibleForFree": True,
         "publisher": {"@id": ORGANIZATION["@id"]}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": NAME, "item": home}, {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]},
        ORGANIZATION,
    ]}


def page(language, source, path, title, description, crumb):
    words, folder = language["words"], language["folder"] + path
    up = "../" * folder.count("/")  # To the site's root, for the assets.
    back = "../" * path.count("/")  # To the home page in the same language.
    home = back or "./"
    url = BASE_URL + folder
    body = (ROOT / "src" / language["folder"] / f"{source}.html").read_text()
    if source in GUIDES:  # Signed and dated, under the first paragraph.
        year, month, day = GUIDES[source].split("-")
        date = words["date"].format(day=int(day), month=words["months"][int(month) - 1], year=year)
        body = body.replace("</p>", f'</p>\n<p class="byline">{words["by"].replace("{date}", f'<time datetime="{GUIDES[source]}">{date}</time>')}</p>', 1)
    if crumb:
        body = (f'<main id="main" class="doc wrap{" tool" if source in TOOLS else " guide" if source in GUIDES else ""}">\n<nav class="breadcrumb" aria-label="{words["breadcrumb"]}"><a href="{home}">{NAME}</a> '
                f'<span aria-hidden="true">›</span> <span aria-current="page">{crumb}</span></nav>\n<h1>{words["h1"].get(source, crumb)}</h1>\n{body}\n</main>{"\n" + dialog(words) if source in TIMERS else ""}')
    banner = f'\n  <meta name="apple-itunes-app" content="app-id={APP_STORE_ID}">' if APP_STORE_ID else ""
    graph = timer_schema(language, url, title, description, crumb) if source in TOOLS else guide_schema(language, url, title, description, crumb, GUIDES[source]) if source in GUIDES else None if crumb else schema(language)
    data = f'\n  <script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>' if graph else ""
    script = "" if crumb else f'\n  <script src="{up}assets/site.js" defer></script>'
    if source in TIMERS or not crumb:
        script += f'\n  <script src="{up}assets/timer.js" defer></script>'
    if source == "disques":
        script += f'\n  <script src="{up}assets/plates.js" defer></script>'
    def links(*items):
        return "".join(f'<a class="chip" href="{home if crumb else ""}#{anchor}">{label}</a>' for anchor, label in items)

    mark = (ROOT / "src/name.svg").read_text().strip()  # Drawn, so it fills the width whatever the font does.
    # The same page in each language, for the search engines and for the reader.
    twins = [(other, next(p[1] for p in other["pages"] if p[0] == source)) for other in LANGUAGES]
    alternates = "".join(f'\n  <link rel="alternate" hreflang="{code}" href="{BASE_URL}{other["folder"]}{twin}">'
                         for code, other, twin in [(o["code"], o, t) for o, t in twins] + [("x-default", *twins[0])])
    def switch(short=False):  # The one in the bar shrinks to its code on a phone.
        def shown(other):
            return f'<span>{other["label"]}</span><abbr>{other["code"].upper()}</abbr>' if short else other["label"]
        def kind(other):
            return f' class="chip lang" aria-label="{other["code"].upper()}, {other["label"]}"' if short else ""
        return "".join(f'<a{kind(other)} href="{up + other["folder"] + twin or "./"}" lang="{other["code"]}" hreflang="{other["code"]}">{shown(other)}</a>'
                       for other, twin in twins if other is not language)

    def foot(target, label):
        return f'<a href="{back + target or "./"}"{' aria-current="page"' if target == path else ""}>{label}</a>'

    html = f"""<!doctype html>
<html lang="{words["lang"]}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{url}">{alternates}
  <meta name="color-scheme" content="light">
  <meta name="theme-color" content="#ffffff">{banner}
  <link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
  <link rel="icon" type="image/png" sizes="32x32" href="{up}assets/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="{up}assets/favicon-16x16.png">
  <link rel="apple-touch-icon" href="{up}assets/apple-touch-icon.png">
  <link rel="manifest" href="{up}site.webmanifest">
  <link rel="preload" href="{up}assets/fonts/archivo-expanded-black-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{up}assets/fonts/instrument-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{up}assets/fonts/instrument-serif-latin.woff2" as="font" type="font/woff2" crossorigin>
  {styles(up)}
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{NAME}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{url}">
  <meta property="og:locale" content="{words["locale"]}">
  <meta property="og:image" content="{BASE_URL}assets/{words["og_image"]}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="{words["og_alt"]}">
  <meta name="twitter:card" content="summary_large_image">
  <script>document.documentElement.classList.add("js")</script>{data}
</head>
<body data-tone="white">
  <a class="skip" href="#main">{words["skip"]}</a>
  <header class="top">
    <nav aria-label="{words["sections"]}">{links(*words["nav"])}</nav>
    <p class="news"><a class="mini" href="{home}" tabindex="-1" aria-hidden="true">{NAME}</a><span>{words["what"]}</span></p>
    <nav aria-label="{words["help"]}">{links(*words["nav_help"])}{switch(short=True)}{cta(words, small=True)}</nav>
  </header>
  <a class="mark" href="{home}" aria-label="{NAME}, {words["home_label"]}">{mark}</a>

{body}

  <footer class="foot" data-tone="gray"><div class="wrap">
    <div class="foot-top">
      <div><p class="foot-tag">{words["tagline"]}</p>{cta(words)}</div>
      <nav aria-label="{words["timers"]}"><h2>{words["timers"]}</h2><ul>{"".join(f"<li>{foot(p[1], p[4])}</li>" for p in language["pages"] if p[0] in TOOLS or p[0] in GUIDES)}</ul></nav>
      <nav aria-label="{words["footer"]}"><h2>{NAME}</h2><ul><li>{foot("", words["home"])}</li>{"".join(f"<li>{foot(p[1], p[4])}</li>" for p in language["pages"][1:] if p[0] not in TOOLS and p[0] not in GUIDES)}<li><a href="mailto:{EMAIL}">{words["write"]}</a></li><li>{switch()}</li></ul></nav>
      <nav aria-label="{words["makers"]}" class="apps"><h2>{words["makers"]}</h2><ul>{apps(up, language["apps"])}</ul></nav>
    </div>
    <p class="foot-end">{words["made"]}</p>
  </div></footer>{script}
</body>
</html>
"""
    values = {"name": NAME, "email": EMAIL, "trial": str(TRIAL), "subject": quote(NAME), "updated": words["updated"], "up": up, "home": home, "cta": cta(words),
              "faq": "\n".join(f'<details class="qa"><summary>{q}</summary><p>{a}</p></details>' for q, a in language["faq"])}
    values |= {"tiles": tiles(up, language["routines"]), "formats": formats(up, language["formats"]), "exercises": exercises(language["exercises"]), "count": str(len(ROUTINES)), "dialog": dialog(words)}
    def chips(*names):
        return "".join(f'<a class="chip" href="{back}{p[1]}">{p[4]}</a>' for p in language["pages"] if p[0] in names and p[0] != source)
    timers = chips(*TIMERS)
    values |= {"guides": chips("disques", *GUIDES), "care": words["care"], "what_is": words["what_is"]}
    values |= {"arrow": ARROW, "plates": plates(words), "loads_kg": loads(words, "kg"), "loads_lb": loads(words, "lb")}
    values |= {"timers": timers, "setup": setup(words, source) if source in TIMERS else "",
               "others": f'<h2>{words["other_timers"]}</h2>\n<p class="others">{chips(*TOOLS, *GUIDES)}</p>\n<p>{words["others_say"]} <a href="{home}">{words["see_app"]}</a></p>'}
    html = re.sub(r"\{\{([\w:-]+)\}\}", lambda m: values[m[1]], html).replace("{{name}}", NAME).replace("{{trial}}", str(TRIAL))  # The words may hold the name too.
    target = ROOT / folder / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(versioned(typography(html, french=language["code"] == "fr")))


for language in LANGUAGES:
    for entry in language["pages"]:
        page(language, *entry)
folders = [language["folder"] + entry[1] for language in LANGUAGES for entry in language["pages"]]

# GitHub serves 404.html at any depth: its styles are inside, its links absolute.
not_found = (ROOT / "src" / "404.html").read_text()
(ROOT / "404.html").write_text(typography(not_found.replace("{{home}}", urlsplit(BASE_URL).path).replace("{{name}}", NAME)))
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                  + "".join(f"  <url><loc>{BASE_URL}{folder}</loc></url>\n" for folder in folders) + "</urlset>\n")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}sitemap.xml\n")


# How to link to a tool already set. The French pages take the same names.
LINKS = f"""The tools read their settings from the address, and need JavaScript to show a result:

- [Tabata, 40 s of work, 20 s of rest, 8 rounds]({BASE_URL}tabata-timer/?work=40&rest=20&rounds=8): `work` and `rest` from 5 to 300 seconds, `rounds` from 1 to 40.
- [EMOM, 10 rounds of 60 s]({BASE_URL}emom-timer/?rounds=10&every=60): `rounds` from 1 to 60, `every` from 15 to 300 seconds.
- [AMRAP, 12 minutes]({BASE_URL}amrap-timer/?minutes=12): `minutes` from 1 to 60.
- [Plates for 225 lb on a 45 lb bar]({BASE_URL}plate-calculator/?unit=lb&weight=225&bar=45): `unit` is `lb` or `kg` and should always be given, `weight` is the total with the bar, `without=45-35` leaves plates out."""


def llms():
    """llms.txt: what the site holds, in plain Markdown, for the assistants that read it. In English, with the French pages listed."""
    def entries(language, wanted):
        return "\n".join(f'- [{crumb or NAME}]({BASE_URL}{language["folder"]}{path}): {about}' for source, path, _, about, crumb in language["pages"] if wanted(source))
    first, others = LANGUAGES[0], LANGUAGES[1:]
    parts = [f"# {NAME}", f"> {first['pages'][0][3]}",
             f"{NAME} is made by Wibeset, in Canada. " + ("It is on the App Store." if APP_STORE_ID else "It is coming soon to the App Store.") +
             f" People log {TRIAL} sessions to try everything, then it is a single purchase, never a subscription. No account, no server, no ads.",
             "## Free tools\n\n" + entries(first, lambda s: s in TOOLS), "## Settings in the address\n\n" + LINKS, "## Guides\n\n" + entries(first, lambda s: s in GUIDES),
             "## The app\n\n" + entries(first, lambda s: s not in TOOLS and s not in GUIDES),
             "## Questions about the app\n\n" + "\n\n".join(f"### {q}\n\n{a}" for q, a in first["faq"])]
    parts += [f"## {other['label']}\n\n" + entries(other, lambda s: True) for other in others]
    return "\n\n".join(parts).replace("{{name}}", NAME).replace("{{trial}}", str(TRIAL)) + "\n"


(ROOT / "llms.txt").write_text(llms())
(ROOT / "site.webmanifest").write_text(json.dumps({
    "name": NAME, "short_name": NAME, "start_url": "./", "display": "browser", "theme_color": "#ffffff", "background_color": "#ffffff",
    "icons": [{"src": f"assets/icon-{s}.png", "sizes": f"{s}x{s}", "type": "image/png"} for s in (192, 512)]}, indent=2) + "\n")
host = urlsplit(BASE_URL).hostname
if host.endswith("github.io"):
    (ROOT / "CNAME").unlink(missing_ok=True)
else:
    (ROOT / "CNAME").write_text(host + "\n")
print(f"{len(folders)} pages for {BASE_URL}")
