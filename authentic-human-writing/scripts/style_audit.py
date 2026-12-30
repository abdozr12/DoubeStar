#!/usr/bin/env python3
"""style_audit.py - bilingual (EN/FR) stylometric diagnostics for prose.

Python 3.8+ standard library only. Reads plain text or Markdown and reports
rhythm, repetition, cliche, voice and (French) typography signals.

The output is a set of DIAGNOSTIC SIGNALS for an editor. It is not an
AI-detector verdict and says nothing reliable about who wrote a text.
Thresholds are editorial rules of thumb, not values taken from research.
"""
import argparse
import json
import re
import statistics
import sys
from collections import Counter

DISCLAIMER = ("Stylometric diagnostic signals, not an AI-detector verdict. Human text can "
              "trigger every flag; a clean report does not mean text is undetectable.")
GENRES = ("essay", "academic", "technical", "email", "persuasive", "casual")

# Per-genre limits: sentence-length CV floor, share of sentences opened by a
# transition, hedges /100w, passives /100 sentences, nominalizations /100w,
# em dashes /1000w, MATTR floor.
LIMITS = {
    "essay":      dict(cv=.45, trans=.12, hedge=1.5, passive=20, nominal=6,  dash=6, mattr=.72),
    "academic":   dict(cv=.35, trans=.20, hedge=2.5, passive=45, nominal=10, dash=5, mattr=.66),
    "technical":  dict(cv=.35, trans=.12, hedge=1.5, passive=45, nominal=9,  dash=5, mattr=.60),
    "email":      dict(cv=.40, trans=.12, hedge=2.0, passive=20, nominal=6,  dash=5, mattr=.70),
    "persuasive": dict(cv=.45, trans=.12, hedge=1.2, passive=18, nominal=6,  dash=7, mattr=.72),
    "casual":     dict(cv=.50, trans=.08, hedge=2.0, passive=12, nominal=4,  dash=8, mattr=.72),
}

STOP = {
    "en": set("the of and to in is that it for was with as be by this are from at which not have has had "
              "but they their its were been or an you we he she his her will would there what when who".split()),
    "fr": set("le la les de des du et un une est que qui dans pour pas sur avec ce cette ces au aux il elle "
              "nous vous ne se sont par plus mais ou où leur leurs son sa ses être été l' d' qu' n' s' c' j'".split()),
}
# Words that belong to only one language's set, used for detection.
ONLY = {"en": STOP["en"] - STOP["fr"], "fr": STOP["fr"] - STOP["en"]}

ABBR = {
    "en": ["e.g.", "i.e.", "Dr.", "Mr.", "Mrs.", "Ms.", "Prof.", "St.", "Jr.", "Sr.", "vs.", "cf.", "Fig.",
           "fig.", "Eq.", "al.", "approx.", "a.m.", "p.m.", "U.S.", "U.K.", "Inc.", "Ltd.", "pp.", "p."],
    "fr": ["M.", "MM.", "Mme.", "Mlle.", "Dr.", "Pr.", "p.", "pp.", "cf.", "Cf.", "c.-à-d.", "env.", "ex.",
           "art.", "al.", "fig.", "éd.", "vol.", "chap.", "av.", "apr.", "J.-C.", "réf.", "tél.", "n.b."],
}
FINAL_ABBR = {"en": ["etc."], "fr": ["etc."]}  # may also end a sentence

TRANSITIONS = {
    "en": ["however", "moreover", "furthermore", "additionally", "in addition", "consequently", "therefore",
           "thus", "nevertheless", "nonetheless", "as a result", "in conclusion", "to conclude", "overall",
           "ultimately", "firstly", "secondly", "thirdly", "finally", "in summary", "to summarize",
           "on the other hand", "similarly", "likewise", "notably", "importantly", "in contrast"],
    "fr": ["cependant", "de plus", "par ailleurs", "en outre", "toutefois", "néanmoins", "ainsi", "par conséquent",
           "en conséquence", "de ce fait", "tout d'abord", "dans un premier temps", "dans un second temps",
           "ensuite", "enfin", "en conclusion", "pour conclure", "en somme", "en définitive", "en résumé",
           "d'une part", "d'autre part", "de surcroît", "également", "en effet", "finalement"],
}
HEDGES = {
    "en": ["may", "might", "could", "perhaps", "possibly", "potentially", "arguably", "generally", "typically",
           "somewhat", "relatively", "seems", "seem", "appears", "appear", "likely", "tends to", "tend to"],
    "fr": ["peut-être", "pourrait", "pourraient", "sans doute", "probablement", "éventuellement", "semble",
           "semblent", "généralement", "relativement", "potentiellement", "parfois", "dans une certaine mesure",
           "tend à", "tendent à"],
}
# Single words that matter only in clusters. Genre exemptions below.
VOCAB = {
    "en": "delve delves tapestry testament underscore underscores underscoring pivotal crucial vibrant intricate "
          "meticulous meticulously seamless seamlessly robust leverage leverages leveraging foster fosters "
          "fostering showcase showcases showcasing holistic transformative multifaceted landscape realm garner "
          "bolster bolstered enhance enhances enhancing streamline streamlines empower empowers "
          "unlock unlocks elevate comprehensive ever-evolving cutting-edge game-changer".split(),
    "fr": "crucial cruciale cruciaux essentiel essentielle incontournable incontournables primordial primordiale "
          "fluide optimiser optimisation holistique transformateur transformatrice synergie synergies dynamique "
          "innovant innovante innovants innovantes robuste robustes véritable permettant significatif "
          "significative levier leviers enjeu enjeux".split(),
}
VOCAB_EXEMPT = {"technical": {"robust", "robuste", "robustes", "comprehensive", "optimiser", "optimisation"},
                "academic": {"robust", "robuste", "robustes", "significatif", "significative", "enjeu", "enjeux"}}


def P(cat, rx, fix):
    return (cat, re.compile(rx, re.I), fix)


A = "['’]"
PATTERNS = {
    "en": [
        P("frame", r"\bnot (?:just|only|merely|simply)\b[^.!?\n]{2,90}?(?:\bbut\b|[;—–]\s*it)", "State the second half; keep the contrast only if someone holds the first."),
        P("frame", r"\b(?:it|this|that)(?: is|['’]s) not (?:just |about )?[^.!?;\n]{2,60}[.;,—–]\s*(?:it|this|that)(?: is|['’]s)\b", "Say what it is."),
        P("frame", r"\bin (?:today|this)(?:['’]s)? (?:\w+[- ]){0,3}(?:world|age|era|landscape|environment)\b", "Delete; open on the subject."),
        P("frame", r"\bfrom \w+(?: \w+)? to \w+(?: \w+)?, [^.!?\n]{0,40}\b(?:everything|every|all)\b", "Name the cases that matter."),
        P("meta", r"\b(?:it is|it['’]s) (?:important|worth|crucial|essential|vital) (?:to )?(?:note|noting|remember|mention|mentioning|understand)\w*\b", "Cut the announcement; state the point."),
        P("meta", r"\b(?:in this (?:article|essay|post|guide),? we will|let['’]s (?:dive|delve|explore|unpack))\b", "Start with the content."),
        P("cliche", r"\bdelv(?:e|es|ing) (?:in)?to\b", "examine / look at, or just begin."),
        P("cliche", r"\b(?:stands? as|serves? as) an? (?:\w+ )?(?:testament|reminder|beacon|cornerstone)\b", "Use 'is', or give the evidence."),
        P("cliche", r"\b(?:rich|complex|intricate) tapestry\b", "Name the parts."),
        P("cliche", r"\bplay(?:s|ed|ing)? an? (?:\w+ )?(?:pivotal|crucial|vital|key|significant|essential) role\b", "Say what it does."),
        P("cliche", r"\b(?:ever[- ](?:evolving|changing)|rapidly (?:evolving|changing)) (?:landscape|world|environment)\b", "Say what changed, and when."),
        P("cliche", r"\bpav(?:e|es|ing) the way\b|\bat the heart of\b|\ba wide (?:range|array) of\b|\bunlock(?:s|ing)? the (?:full )?(?:potential|power)\b|\bshap(?:e|es|ing) the future\b", "Replace with the specific claim."),
        P("cliche", r"\bnavigat(?:e|es|ing) the (?:complexities|challenges|intricacies)\b", "Name the difficulty."),
        P("formula", r"\bdespite (?:these|its|their) (?:challenges|benefits|advantages|limitations|\w+ challenges)\b", "Name the limitation and its consequence."),
        P("formula", r"\b(?:in conclusion|in summary|to sum up|at the end of the day|all in all)\b", "End on the last real point."),
        P("email", r"\bI hope this (?:email|message) finds you well\b|\bplease (?:do not|don['’]t) hesitate to\b|\bI wanted to reach out\b", "Open with the reason for writing; close with the ask."),
        P("chat-residue", r"\bas an AI (?:language )?model\b|^\s*(?:certainly|sure|absolutely)! here(?: is|['’]s)\b|\bI hope this helps\b", "Remove conversation text."),
        P("translated-from-fr", r"\bin the frame of\b|\baccording to me\b|\bit exists (?:a|many|several)\b|\bpermit(?:s)? to \w+\b|\bactual(?:ly)? situation of\b", "French-shaped English: rephrase."),
    ],
    "fr": [
        P("cadre", r"\bnon seulement\b[^.!?\n]{2,120}?\bmais (?:aussi|également|encore)\b", "Affirmer directement le second terme, ou coordonner par « et »."),
        P("cadre", r"\b(?:ce n%sest pas|il ne s%sagit pas) (?:seulement |simplement )?[^.!?;\n]{2,70}[.;,—–]\s*(?:c%sest|il s%sagit)\b" % (A, A, A, A), "Dire ce que c'est."),
        P("cadre", r"\b(?:dans un monde (?:où|en)|à l%sère (?:de|du|numérique)|dans le paysage \w+ actuel|de nos jours)" % A, "Supprimer ; entrer dans le sujet."),
        P("méta", r"\bil (?:est|convient|importe) (?:de |important |essentiel |crucial |intéressant )*(?:de )?(?:noter|souligner|rappeler|préciser|mentionner)\b", "Supprimer l'annonce, garder l'information."),
        P("méta", r"\bforce est de constater\b", "Constater, sans l'annoncer."),
        P("méta", r"\bil est (?:crucial|essentiel|primordial|indispensable|impératif) (?:de|d%s|que)" % A, "Dire qui doit faire quoi, ou « il faut »."),
        P("cliché", r"\bplong(?:er|eons|ez|eant) (?:dans|au cœur)\b", "Entrer dans le sujet sans l'annoncer."),
        P("cliché", r"\b(?:paysage|monde|environnement|contexte|secteur)(?: \w+)? en (?:constante|perpétuelle|pleine) (?:évolution|mutation)\b", "Dire ce qui a changé et quand."),
        P("cliché", r"\bau cœur d(?:e|es|u|%s)" % A, "Garder si le sens est spatial ; sinon préciser le lien."),
        P("cliché", r"\bun (?:large |vaste )?éventail d(?:e|%s)|\bune (?:multitude|myriade|pléthore) d(?:e|%s)" % (A, A), "Nommer deux ou trois éléments, ou « plusieurs »."),
        P("cliché", r"\b(?:levier|atout|acteur|outil|rendez-vous|élément) (?:incontournable|clé|essentiel|majeur|stratégique)s?\b", "Dire ce que la chose permet, concrètement."),
        P("cliché", r"\bfaçonn(?:er|e|ent|ant) (?:l%savenir|le futur|le monde|notre)\b" % A, "Nommer l'effet attendu."),
        P("cliché", r"\bjou(?:e|ent|er|ant) un rôle (?:\w+ )?(?:clé|crucial|essentiel|central|majeur|déterminant|primordial|important)\b", "Dire ce que la chose fait."),
        P("cliché", r"\bmarqu(?:e|ent|ant) un tournant\b|\bouvr(?:e|ent|ant|ir) la voie\b|\btémoign(?:e|ent) de (?:l%simportance|la richesse)\b" % A, "Donner le fait qui le montre."),
        P("formule", r"\b(?:en somme|en définitive|en conclusion|pour conclure|en résumé)\b", "Finir sur la dernière idée utile."),
        P("formule", r"\bmalgré (?:ces|ses|les) (?:\w+ )?(?:défis|avantages|atouts|limites)\b", "Nommer la limite et sa conséquence."),
        P("courriel", r"\bn%shésitez (?:surtout )?pas à\b" % A, "Formule usée : demander précisément, ou supprimer."),
        P("résidu-chat", r"\ben tant qu%s(?:IA|intelligence artificielle|modèle de langage)\b|^\s*(?:bien sûr|certainement|absolument)\s?! voici\b" % A, "Supprimer."),
        P("calque", r"\bj%sespère que (?:ce|cet|votre) (?:message|courriel|mail|e-mail|courrier) vous trouve\b" % A, "Supprimer, ou « J'espère que vous allez bien »."),
        P("calque", r"\b(?:fai(?:t|re|sait|ra)|font) (?:du |beaucoup de |plus de |parfaitement )?sens\b", "avoir du sens, être logique, se tenir."),
        P("calque", r"\ben termes? d(?:e|es|u|%s)" % A, "quant à, en matière de, pour ; souvent supprimable."),
        P("calque", r"\bbasée?s? sur\b", "fondé sur, d'après, à partir de (emploi contesté, courant en technique)."),
        P("calque", r"\badress(?:er|e|ent|ons|ez|ant|é|ée|és|ées) (?:ce|cette|ces|le|la|les|l%s|un|une|des|efficacement)\s?(?:\w+ )?(?:problèm|question|défi|enjeu|sujet|besoin|point|risque|problématique)\w*" % A, "traiter, aborder, régler, s'attaquer à."),
        P("calque", r"\bdéfinitivement (?:un|une|le|la|les|important|utile|plus|nécessaire|essentiel)\b", "vraiment, sans aucun doute, bel et bien."),
        P("calque", r"\bsupport(?:er|e|ent|ons|ez) (?:les |vos |nos |leurs |l%s|la |le |votre |notre )(?:équipe|client|utilisateur|collaborateur|croissance|initiative|projet|développement|démarche|décision)\w*" % A, "soutenir, accompagner, aider."),
        P("calque", r"\bà la fin de la journée\b|\bprendre avantage de\b|\bdélivrer de la valeur\b|\bl%simpact sur le long terme de\b|\bêtre en charge de\b" % A, "au bout du compte / profiter de / apporter / être chargé de."),
        P("calque", r"\bsur une base (?:quotidienne|hebdomadaire|mensuelle|régulière)\b", "chaque jour, chaque semaine, régulièrement."),
    ],
}

ING_STRONG = set("highlighting underscoring emphasizing emphasising showcasing demonstrating reflecting ensuring "
                 "fostering enabling allowing making contributing paving reinforcing illustrating creating "
                 "enhancing cementing solidifying signaling signalling driving leading".split())
ING_SKIP = set("including during according regarding nothing something everything anything morning evening "
               "building meeting being excluding concerning string thing king spring".split())
ANT_STRONG = set("soulignant mettant témoignant permettant offrant garantissant favorisant renforçant illustrant "
                 "contribuant assurant créant démontrant reflétant facilitant entraînant rendant ouvrant "
                 "marquant faisant".split())
ANT_SKIP = set("maintenant pourtant cependant avant autant devant durant pendant auparavant dorénavant important "
               "constant suivant enfant instant montant courant vivant tant moyennant nonobstant notamment "
               "néanmoins restaurant élégant méchant étudiant dirigeant représentant habitant participant "
               "existant intéressant suffisant croissant brillant".split())

EN_IRREG = ("made done given taken seen known shown written built held kept sent set put found told brought "
            "thought chosen driven drawn grown lost paid read run sold spent understood begun broken").split()
FR_ETRE = ("suis es est sommes êtes sont étais était étions étiez étaient serai sera serons serez seront serait "
           "seraient sois soit soient fut furent été être étant").split()
FR_PP_SKIP = set("allé allée allés allées venu venue venus venues arrivé arrivée arrivés arrivées parti partie partis "
                 "parties resté restée restés restées devenu devenue devenus devenues né née nés nées tombé tombée "
                 "tombés entré entrée entrés sorti sortie sortis passé passée passés retourné rentré rentrée monté "
                 "descendu revenu revenue ici aussi ainsi parmi lui qui celui midi oui plus nous vous tous sous "
                 "dessus déjà issu issue issus vrai moins absolu connue parce été étés côté année".split())
FR_PP_IRR = set("écrit écrite écrits écrites produit produite produits produites construit construite décrit décrite "
                "décrits réduit réduite réduits dit dite fait faite faits faites inscrit inscrite pris prise prises "
                "mis mise mises compris comprise permis offert offerte ouvert ouverte couvert couverte".split())

WORD = {
    "en": re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*|\d[\d.,:%]*"),
    "fr": re.compile(r"aujourd['’]hui|presqu['’]île|quelqu['’]un|[^\W\d_]{1,8}['’](?=[^\W\d_])|[^\W\d_]+(?:-[^\W\d_]+)*|\d[\d.,:%]*", re.I),
}
LETTER_UP = "A-ZÀ-ÖØ-ÞŒ"


def blank(m):
    """Replace a match with spaces, keeping newlines so offsets and lines hold."""
    return re.sub(r"[^\n]", " ", m.group(0))


def strip_markup(text):
    text = re.sub(r"\A---\n.*?\n---(?=\n)", blank, text, flags=re.S)
    text = re.sub(r"<!--.*?-->", blank, text, flags=re.S)
    text = re.sub(r"^(```|~~~).*?^\1[^\n]*$", blank, text, flags=re.S | re.M)
    text = re.sub(r"\]\([^)\n]*\)", lambda m: "]" + " " * (len(m.group(0)) - 1), text)
    text = re.sub(r"https?://\S+", blank, text)
    # Inline code stands for one word, so keep a neutral token of equal length.
    return re.sub(r"`[^`\n]+`", lambda m: "x" * len(m.group(0)), text)


def tokens(s, lang):
    return [w.lower().replace("’", "'") for w in WORD[lang].findall(s)]


def detect(s):
    ws = tokens(s, "fr") + tokens(s, "en")
    en = sum(w in ONLY["en"] for w in ws)
    fr = sum(w in ONLY["fr"] for w in ws) + .5 * len(re.findall(r"[éèêàçùîôœ]", s.lower()))
    total = en + fr
    if not total:
        return None, 0.0
    return ("fr", fr / total) if fr > en else ("en", en / total)


def split_blocks(text):
    """Yield dicts: kind (para|list|heading|quote|table), text, offset."""
    out, cur = [], None
    pos = 0
    for line in text.split("\n"):
        s = line.strip()
        kind = None
        if not s or re.fullmatch(r"[-*_=]{3,}", s):
            cur = None
        elif re.match(r"#{1,6}\s", s):
            kind = "heading"
        elif s.startswith("|"):
            kind = "table"
        elif s.startswith(">"):
            kind = "quote"
        elif re.match(r"(?:[-*+•]|\d+[.)])\s", s):
            kind = "list"
        elif cur is not None and cur["kind"] in ("para", "list", "quote"):
            cur["text"] += "\n" + line
        else:
            kind = "para"
        if kind:
            cur = dict(kind=kind, text=line, offset=pos)
            out.append(cur)
            if kind in ("heading", "table"):
                cur = None
        pos += len(line) + 1
    return out


def sentences(s, lang):
    """Return [(offset, sentence)] with abbreviations protected."""
    g = s
    for ab in ABBR[lang]:
        g = re.sub(r"(?<![\w])" + re.escape(ab), lambda m: m.group(0).replace(".", "\x01"), g)
    for ab in FINAL_ABBR[lang]:
        g = re.sub(r"(?<!\w)" + re.escape(ab) + r"(?!\s+[%s])" % LETTER_UP,
                   lambda m: m.group(0).replace(".", "\x01"), g)
    g = re.sub(r"(?<![\w'’])([%s])\.(?=\s?[%s])" % (LETTER_UP, LETTER_UP), "\\1\x01", g)  # initials
    g = re.sub(r"(?<=\d)\.(?=\d)", "\x01", g)
    out, start = [], 0
    end = re.compile(r"[.!?…]+(?:\s?»|[”\"’')\]*_]+)*(?=\s+[*_(\[«“\"‘—–-]*\s?[%s\d]|\s*\Z)" % LETTER_UP)
    for m in end.finditer(g):
        out.append((start, s[start:m.end()]))
        start = m.end()
    if s[start:].strip():
        out.append((start, s[start:]))
    return [(o + len(t) - len(t.lstrip()), t.strip()) for o, t in out if re.search(r"\w", t)]


def cv(xs):
    return statistics.pstdev(xs) / statistics.mean(xs) if len(xs) > 1 and statistics.mean(xs) else 0.0


def mattr(ws, window=50):
    if len(ws) < window:
        return None
    return statistics.mean(len(set(ws[i:i + window])) / window for i in range(len(ws) - window + 1))


def longest_similar_run(lens):
    best = run = 1 if lens else 0
    for a, b in zip(lens, lens[1:]):
        run = run + 1 if abs(a - b) <= max(2, .15 * max(a, b)) else 1
        best = max(best, run)
    return best


def count_phrases(text, phrases):
    t = text.lower().replace("’", "'")
    return sum(len(re.findall(r"(?<!\w)" + re.escape(p) + r"(?!\w)", t)) for p in phrases)


def repeated_ngrams(sent_tokens, lang):
    found = {}
    for n, need in ((4, 2), (3, 3)):
        c = Counter()
        for ws in sent_tokens:
            c.update(tuple(ws[i:i + n]) for i in range(len(ws) - n + 1))
        for g, k in c.items():
            content = sum(w not in STOP[lang] and len(w) > 2 for w in g)
            if k >= need and content >= 2 and not any(" ".join(g) in x for x in found):
                found[" ".join(g)] = k
    return dict(sorted(found.items(), key=lambda kv: -kv[1])[:10])


def passive_count(s, lang):
    t = s.lower()
    if lang == "en":
        rx = r"\b(?:am|is|are|was|were|be|been|being)\s+(?:\w+ly\s+|not\s+)?(?:\w{2,}ed|%s)\b" % "|".join(EN_IRREG)
        return len(re.findall(rx, t))
    ws, n = tokens(t, "fr"), 0
    for i, w in enumerate(ws):
        if w not in FR_ETRE or (i and ws[i - 1] in ("s'", "se", "me", "m'", "t'")):
            continue
        for nxt in ws[i + 1:i + 3]:
            if nxt in FR_PP_IRR or (nxt not in FR_PP_SKIP and len(nxt) > 3
                                    and re.search(r"(?:é|ée|és|ées|ie|ies|ue|ues|[lnrd]i|[tdnl]u)$", nxt)):
                n += 1
                break
            if not nxt.endswith("ment") and nxt not in ("pas", "plus", "bien", "souvent", "toujours", "déjà", "aussi"):
                break
    return n


def nominal_count(ws, lang):
    if lang == "en":
        return sum(len(w) > 6 and bool(re.search(r"(?:tion|sion|ment|ness|ity)s?$", w)) for w in ws)
    det = set("le la les l' un une des du de d' ce cet ces son leur au aux sans par".split())
    n = 0
    for i, w in enumerate(ws):
        if len(w) > 6 and re.search(r"(?:tion|sion|ité|ance|ence)s?$", w):
            n += 1
        elif len(w) > 6 and re.search(r"ments?$", w) and i and ws[i - 1] in det:  # skips most adverbs
            n += 1
    return n


def contraction_rate(text):
    t = text.replace("’", "'")
    c = len(re.findall(r"\b\w+(?:n't|'re|'ve|'ll|'d|'m)\b|\b(?:it|that|there|what|here|let|he|she|who)'s\b", t, re.I))
    full = len(re.findall(r"\b(?:do|does|did|is|are|was|were|has|have|had|would|could|should|will|can) ?not\b|"
                          r"\b(?:it|that|there|what|here|he|she) is\b|\b(?:we|you|they) (?:are|have|will)\b|"
                          r"\bI (?:am|have|will)\b", t, re.I))
    return c, full, (c / (c + full) if c + full else None)


def title_case(h):
    ws = re.findall(r"[^\W\d_]+", re.sub(r"^#+\s*", "", h))
    rest = [w for w in ws[1:] if len(w) >= 4]
    if len(ws) < 3 or len(rest) < 2 or h.upper() == h:
        return False
    return sum(w[0].isupper() and not w.isupper() for w in rest) / len(rest) >= .6


def fr_typography(raw, mode, add):
    for m in re.finditer(r"\"[^\"\n]{1,200}\"", raw):
        add(m, "typographie", "Guillemets droits : employer « … ».")
    for m in re.finditer(r"“[^”\n]{1,200}”", raw):
        add(m, "typographie", "Guillemets anglais : « … » au premier niveau.")
    caps = (r"\bA (?=(?:la|l['’]|partir|cette|cet|ce|propos|titre|noter|savoir|défaut|terme|chaque|long|court|bientôt)\b)"
            r"|\b(?:Etat|Etats|Ecole|Etre|Ecrire|Eviter|Evaluer|Etape|Etapes|Etude|Etudes|Evolution|Energie|Equipe|"
            r"Echange|Edition|Elément|Etant|Ecran|Editer|Economie)\b|\bCa (?=\w)")
    for m in re.finditer(caps, raw):
        add(m, "typographie", "Capitale probablement non accentuée (À, É, Ç).")
    if not mode:
        return
    signs = "[;:?!]" if mode == "france" else ":"
    for m in re.finditer(r"(?<=[\w)»”%])" + signs + r"(?=\s|$|[»”)])", raw, re.M):
        add(m, "typographie", "Espace insécable manquante avant « %s »." % m.group(0))
    for m in re.finditer(r"(?<=\S) " + signs + r"(?=\s|$|[»”)])", raw, re.M):
        add(m, "typographie", "Espace ordinaire avant « %s » : la rendre insécable." % m.group(0).strip())
    for m in re.finditer(r"«(?![\u00a0\u202f])|(?<![\u00a0\u202f])»", raw):
        add(m, "typographie", "Espace insécable attendue à l'intérieur des guillemets.")


def audit(raw, lang="auto", genre="essay", fr_typo=None):
    raw = raw.replace("\r\n", "\n")
    text = strip_markup(raw)
    blocks = split_blocks(text)
    lim = LIMITS[genre]

    # --- language, per block so bilingual documents are visible
    share = Counter()
    doc_lang, conf = (lang, 1.0) if lang != "auto" else detect(text)
    doc_lang = doc_lang or "en"
    for b in blocks:
        n = len(tokens(b["text"], "en"))
        b["lang"] = doc_lang
        if lang == "auto" and n >= 12:
            l, c = detect(b["text"])
            if l and c >= .7:
                b["lang"] = l
        share[b["lang"]] += n
    words_all = sum(share.values()) or 1
    minority = 1 - max(share.values(), default=1) / words_all
    language = dict(used=doc_lang, mode="explicit" if lang != "auto" else "auto", confidence=round(conf, 2),
                    mixed=minority >= .15, share={k: round(v / words_all, 2) for k, v in share.items()})

    # --- sentences. Rhythm uses running prose only; list items are not sentences.
    # Greetings, sign-offs and subject lines would distort sentence lengths.
    prose = [b for b in blocks if b["kind"] == "para"
             and not re.match(r"\s*(?:subject|objet|to|from|cc|à|de)\s?:", b["text"], re.I)
             and (len(tokens(b["text"], b["lang"])) > 6 or re.search(r"[.!?…:][\"»”)*_\s]*$", b["text"]))]
    sents, para_lens = [], []
    for b in prose:
        ss = sentences(b["text"], b["lang"])
        b["n_sent"] = len(ss)
        para_lens.append(len(tokens(b["text"], b["lang"])))
        for o, s in ss:
            sents.append(dict(off=b["offset"] + o, text=s, lang=b["lang"], ws=tokens(s, b["lang"])))
    sents = [s for s in sents if s["ws"]]
    lens = [len(s["ws"]) for s in sents]
    body = [b for b in blocks if b["kind"] in ("para", "list")]
    ws = [w for b in body for w in tokens(b["text"], b["lang"])]
    n_words = len(ws) or 1
    n_sent = len(sents) or 1
    body_text = "\n".join(b["text"] for b in body)

    hits = []

    def line_of(off):
        return raw.count("\n", 0, off) + 1

    def hit(off, end, cat, fix):
        a, z = max(0, off - 12), min(len(raw), max(end, off + 1) + 22)
        excerpt = re.sub(r"\s+", " ", raw[a:z]).strip()
        hits.append(dict(line=line_of(off), category=cat, match=re.sub(r"\s+", " ", raw[off:end]).strip(),
                         excerpt=excerpt, fix=fix))

    for b in blocks:
        if b["kind"] == "table":
            continue
        spans = [(m.start(), m.end(), cat, fix) for cat, rx, fix in PATTERNS[b["lang"]]
                 for m in rx.finditer(b["text"])]
        kept = []
        for sp in sorted(spans, key=lambda x: x[0] - x[1]):  # longest first; overlaps count once
            if all(sp[1] <= k[0] or sp[0] >= k[1] for k in kept):
                kept.append(sp)
                hit(b["offset"] + sp[0], b["offset"] + sp[1], sp[2], sp[3])
        if b["kind"] == "heading" and title_case(b["text"]):
            if b["lang"] == "fr":
                hit(b["offset"], b["offset"] + len(b["text"]), "typographie",
                    "Majuscules à l'anglaise : seule l'initiale et les noms propres en prennent.")
        if b["lang"] == "fr":
            base = b["offset"]
            fr_typography(raw[base:base + len(b["text"])] if "`" not in raw[base:base + len(b["text"])]
                          else b["text"], fr_typo,
                          lambda m, c, f, base=base: hit(base + m.start(), base + m.end(), c, f))

    # --- trailing participial clauses
    trailing = 0
    for s in sents:
        en = s["lang"] == "en"
        rx = (r",\s+(?:thereby |thus |further |ultimately )?(\w+ing)\b[^;:]*[.!…]$" if en
              else r",\s+(?:tout en |en |ainsi )?(\w+ant)\b[^;:]*[.!…]$")
        for m in list(re.finditer(rx, s["text"], re.I))[-1:]:
            w = m.group(1).lower()
            if w in (ING_SKIP if en else ANT_SKIP):
                continue
            trailing += 1
            if w in (ING_STRONG if en else ANT_STRONG):
                hit(s["off"] + m.start(1), s["off"] + m.end(1), "trailing-ing" if en else "participe-final",
                    "Make it a sentence with evidence, or cut it." if en
                    else "En faire une phrase appuyée sur un fait, ou couper.")

    # --- repetition
    op1 = Counter(s["ws"][0] for s in sents)
    op2 = Counter(" ".join(s["ws"][:2]) for s in sents if len(s["ws"]) > 1)
    run = best = 1
    for a, b in zip(sents, sents[1:]):
        run = run + 1 if a["ws"][0] == b["ws"][0] else 1
        best = max(best, run)
    trans = [s for s in sents if any(re.match(re.escape(t) + r"(?!\w)", s["text"].lower().replace("’", "'"))
                                     for t in TRANSITIONS[s["lang"]])]
    counts = Counter(ws)
    vocab = [w for w in ws if w in set(VOCAB[doc_lang]) - VOCAB_EXEMPT.get(genre, set())]
    triads = len(re.findall(r"\b[\w'’-]+(?: [\w'’-]+){0,2}, [\w'’-]+(?: [\w'’-]+){0,2},? (?:and|or|et|ou) [\w'’-]+", body_text))
    dashes = len(re.findall(r"—|(?<=\s)–(?=\s)", body_text))
    passive = sum(passive_count(s["text"], s["lang"]) for s in sents)
    nominal = sum(nominal_count(tokens(b["text"], b["lang"]), b["lang"]) for b in body)
    hedge = sum(count_phrases(b["text"], HEDGES[b["lang"]]) for b in body)
    bold_items = sum(bool(re.match(r"\s*(?:[-*+•]|\d+[.)])\s+\*\*[^*\n]+\*\*", b["text"])) for b in blocks)
    n_list = sum(b["kind"] == "list" for b in blocks)
    per_k = lambda n: round(1000 * n / n_words, 1)

    M = dict(
        words=len(ws),
        rhythm=dict(sentences=len(sents), mean=round(statistics.mean(lens), 1) if lens else 0,
                    median=statistics.median(lens) if lens else 0,
                    stdev=round(statistics.pstdev(lens), 1) if lens else 0, cv=round(cv(lens), 2),
                    min=min(lens, default=0), max=max(lens, default=0), longest_similar_run=longest_similar_run(lens)),
        paragraphs=dict(count=len(prose), mean_words=round(statistics.mean(para_lens), 1) if para_lens else 0,
                        cv=round(cv(para_lens), 2),
                        single_sentence_ratio=round(sum(b["n_sent"] == 1 for b in prose) / len(prose), 2) if prose else 0,
                        headings=sum(b["kind"] == "heading" for b in blocks), list_items=n_list,
                        bold_label_items=bold_items),
        lexical=dict(ttr=round(len(counts) / n_words, 3),
                     mattr50=round(mattr(ws), 3) if len(ws) >= 50 else None,
                     hapax_ratio=round(sum(v == 1 for v in counts.values()) / n_words, 3),
                     inflated_vocabulary=dict(Counter(vocab))),
        repetition=dict(openers_1={k: v for k, v in op1.most_common(5) if v > 1},
                        openers_2={k: v for k, v in op2.most_common(5) if v > 1},
                        same_opener_run=best if sents else 0,
                        transition_openers=len(trans), transition_ratio=round(len(trans) / n_sent, 2),
                        repeated_ngrams=repeated_ngrams([s["ws"] for s in sents if s["lang"] == doc_lang], doc_lang)),
        syntax=dict(passive_per_100_sentences=round(100 * passive / n_sent, 1),
                    nominalizations_per_100_words=round(100 * nominal / n_words, 1),
                    hedges_per_100_words=round(100 * hedge / n_words, 1),
                    trailing_participles=trailing, triads=triads),
        punctuation_per_1000_words=dict(em_dash=per_k(dashes), semicolon=per_k(body_text.count(";")),
                                        colon=per_k(body_text.count(":")), exclamation=per_k(body_text.count("!")),
                                        question=per_k(body_text.count("?")),
                                        ellipsis=per_k(len(re.findall(r"…|\.\.\.", body_text)))),
    )
    if doc_lang == "en":
        c, f, r = contraction_rate(body_text)
        M["voice"] = dict(contractions=c, uncontracted=f, contraction_rate=round(r, 2) if r is not None else None)
    else:
        M["voice"] = dict(tu=sum(counts[w] for w in ("tu", "toi", "te", "t'", "tes")),
                          vous=sum(counts[w] for w in ("vous", "votre", "vos")),
                          nous=counts["nous"], on=counts["on"])

    # --- flags
    F = []

    def flag(key, msg):
        F.append(dict(signal=key, message=msg))

    if len(sents) >= 8:
        if M["rhythm"]["cv"] < lim["cv"]:
            flag("uniform_rhythm", "sentence-length CV %.2f (usual floor for %s: %.2f)" % (M["rhythm"]["cv"], genre, lim["cv"]))
        if M["rhythm"]["longest_similar_run"] >= 5:
            flag("similar_run", "%d consecutive sentences of similar length" % M["rhythm"]["longest_similar_run"])
        if len(trans) >= 2 and len(trans) / n_sent > lim["trans"]:
            flag("transition_scaffolding", "%d of %d sentences open with a transition" % (len(trans), len(sents)))
        if M["syntax"]["passive_per_100_sentences"] > lim["passive"]:
            flag("passive", "about %.0f passives per 100 sentences" % M["syntax"]["passive_per_100_sentences"])
    if len(prose) >= 4 and M["paragraphs"]["cv"] < .25:
        flag("uniform_paragraphs", "paragraph-length CV %.2f" % M["paragraphs"]["cv"])
    if len(prose) >= 6 and M["paragraphs"]["single_sentence_ratio"] > .6 and genre not in ("email", "technical"):
        flag("choppy", "%.0f%% of paragraphs are one sentence" % (100 * M["paragraphs"]["single_sentence_ratio"]))
    if best >= 3:
        flag("same_opener", "%d consecutive sentences start with the same word" % best)
    if M["lexical"]["mattr50"] and M["lexical"]["mattr50"] < lim["mattr"]:
        flag("low_diversity", "MATTR-50 %.2f" % M["lexical"]["mattr50"])
    if len(vocab) >= 3 and per_k(len(vocab)) > 8:
        flag("inflated_vocabulary", ", ".join("%s x%d" % kv for kv in Counter(vocab).most_common(8)))
    if hedge >= 3 and M["syntax"]["hedges_per_100_words"] > lim["hedge"]:
        flag("over_hedged", "%.1f hedges per 100 words" % M["syntax"]["hedges_per_100_words"])
    if n_words >= 80 and M["syntax"]["nominalizations_per_100_words"] > lim["nominal"]:
        flag("nominal_style", "%.1f nominalizations per 100 words" % M["syntax"]["nominalizations_per_100_words"])
    if trailing >= 2 and trailing / n_sent > .1:
        flag("trailing_participles", "%d sentences end in a participial clause" % trailing)
    if triads >= 3 and per_k(triads) > 8:
        flag("triads", "%d three-part lists" % triads)
    if dashes >= 3 and per_k(dashes) > lim["dash"]:
        flag("dashes", "%.1f em/spaced dashes per 1000 words" % per_k(dashes))
    if bold_items >= 3 and bold_items / max(1, n_list) > .6:
        flag("bold_label_lists", "%d list items open with a bold label" % bold_items)
    if doc_lang == "fr" and M["voice"]["tu"] and M["voice"]["vous"]:
        flag("tu_vous", "tu-forms %d, vous-forms %d (check quotations)" % (M["voice"]["tu"], M["voice"]["vous"]))
    if doc_lang == "en" and genre in ("casual", "email") and M["voice"]["contraction_rate"] == 0 and M["voice"]["uncontracted"] >= 3:
        flag("no_contractions", "no contractions in a %s text" % genre)

    seen, uniq = set(), []
    for h in sorted(hits, key=lambda h: (h["line"], h["category"])):
        k = (h["line"], h["category"], h["match"], h["excerpt"])
        if k not in seen:
            seen.add(k)
            uniq.append(h)
    notes = []
    if len(sents) < 8:
        notes.append("Under 8 prose sentences: rhythm, transition and passive flags are switched off.")
    if language["mixed"]:
        notes.append("Mixed-language text: patterns follow each block's language; pooled metrics are indicative only.")
    return dict(language=language, genre=genre, metrics=M, flags=F, hits=uniq, notes=notes, disclaimer=DISCLAIMER)


SECTION = r"<!--\s*%s:start\s*-->\n(.*?)<!--\s*%s:end\s*-->"


def load(path, section=None):
    if path == "-":
        data = sys.stdin.buffer.read().decode("utf-8-sig")
    else:
        with open(path, encoding="utf-8-sig") as f:
            data = f.read()
    if section:
        m = re.search(SECTION % (section, section), data, re.S)
        if not m:
            raise ValueError("no '%s' section markers in %s" % (section, path))
        data = "\n" * data.count("\n", 0, m.start(1)) + m.group(1)  # keep line numbers
    return data


def render(name, r):
    L, m = r["language"], r["metrics"]
    out = ["== %s" % name,
           "language: %s (%s, confidence %.2f)%s | genre: %s | words: %d" % (
               L["used"], L["mode"], L["confidence"], " MIXED %s" % L["share"] if L["mixed"] else "", r["genre"], m["words"])]
    for k, v in m.items():
        if isinstance(v, dict):
            out.append("  %-27s %s" % (k, ", ".join("%s=%s" % kv for kv in v.items())))
    out.append("signals (%d):" % len(r["flags"]) if r["flags"] else "signals: none")
    out += ["  ! %-23s %s" % (f["signal"], f["message"]) for f in r["flags"]]
    out.append("phrase/typography hits (%d):" % len(r["hits"]) if r["hits"] else "phrase/typography hits: none")
    for h in r["hits"]:
        out.append("  L%-4d [%s] …%s…\n         -> %s" % (h["line"], h["category"], h["excerpt"], h["fix"]))
    out += ["note: " + n for n in r["notes"]]
    return "\n".join(out)


def compare(names, a, b):
    get = [("words", lambda r: r["metrics"]["words"]),
           ("sentences", lambda r: r["metrics"]["rhythm"]["sentences"]),
           ("mean sentence length", lambda r: r["metrics"]["rhythm"]["mean"]),
           ("sentence-length CV", lambda r: r["metrics"]["rhythm"]["cv"]),
           ("min-max length", lambda r: "%(min)d-%(max)d" % r["metrics"]["rhythm"]),
           ("paragraph CV", lambda r: r["metrics"]["paragraphs"]["cv"]),
           ("transition openers", lambda r: r["metrics"]["repetition"]["transition_openers"]),
           ("trailing participles", lambda r: r["metrics"]["syntax"]["trailing_participles"]),
           ("triads", lambda r: r["metrics"]["syntax"]["triads"]),
           ("nominalizations /100w", lambda r: r["metrics"]["syntax"]["nominalizations_per_100_words"]),
           ("inflated vocabulary", lambda r: sum(r["metrics"]["lexical"]["inflated_vocabulary"].values())),
           ("MATTR-50", lambda r: r["metrics"]["lexical"]["mattr50"]),
           ("phrase/typography hits", lambda r: len(r["hits"])),
           ("signals", lambda r: len(r["flags"]))]
    rows = ["| Metric | %s | %s |" % names, "|---|---|---|"]
    rows += ["| %s | %s | %s |" % (k, f(a), f(b)) for k, f in get]
    rows += ["", "Remaining signals in %s: %s" % (names[1], "; ".join(f["signal"] + " - " + f["message"] for f in b["flags"]) or "none")]
    return "\n".join(rows)


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Bilingual EN/FR style diagnostics for prose (text or Markdown). " + DISCLAIMER,
        epilog="examples:\n  style_audit.py draft.md --genre essay\n"
               "  style_audit.py note.md --lang fr --genre email --fr-typo\n"
               "  style_audit.py before.md after.md --compare --genre technical\n"
               "  style_audit.py ../examples/fr-before-after-email.md --section both --genre email\n"
               "  cat draft.txt | style_audit.py - --json",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+", help="file(s) to audit, or - for stdin")
    p.add_argument("--lang", choices=("en", "fr", "auto"), default="auto", help="language (default: auto)")
    p.add_argument("--genre", choices=GENRES, default="essay", help="sets thresholds (default: essay)")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--fr-typo", nargs="?", const="france", choices=("france", "quebec"), metavar="france|quebec",
                   help="check spacing before ; : ? ! and inside « » (default convention: france; "
                        "quebec checks only the colon and « »)")
    p.add_argument("--compare", action="store_true", help="with two files: print a before/after table")
    p.add_argument("--section", choices=("before", "after", "both"),
                   help="audit only the marked section(s) of a file from examples/; 'both' compares them")
    a = p.parse_args(argv)
    if a.section == "both" and len(a.files) != 1:
        p.error("--section both takes exactly one file")
    if a.compare and len(a.files) != 2:
        p.error("--compare takes exactly two files")
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8")
    try:
        if a.section == "both":
            items = [("before", load(a.files[0], "before")), ("after", load(a.files[0], "after"))]
        else:
            items = [(f, load(f, a.section)) for f in a.files]
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print("style_audit: %s" % e, file=sys.stderr)
        return 2
    res = [(n, audit(t, a.lang, a.genre, a.fr_typo)) for n, t in items]
    if a.json:
        print(json.dumps([dict(file=n, **r) for n, r in res] if len(res) > 1 else dict(file=res[0][0], **res[0][1]),
                         ensure_ascii=False, indent=2))
        return 0
    if a.compare or a.section == "both":
        print(compare((res[0][0], res[1][0]), res[0][1], res[1][1]))
    else:
        print("\n\n".join(render(n, r) for n, r in res))
    print("\n" + DISCLAIMER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
