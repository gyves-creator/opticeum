"""Rédaction de l'article par une IA gratuite (3 modèles Groq en cascade)."""
import json
import os
import re
import time

import requests

CONSIGNES = """Tu es journaliste santé dans une rédaction française, spécialisé dans la santé de la vue et de l'audition :
maladies des yeux (myopie, DMLA, glaucome, cataracte, sécheresse oculaire, kératocône…), vue des enfants, perte d'audition,
acouphènes, protection contre le bruit, recherche et nouveaux traitements, prévention, accès aux soins et remboursements.
Tes lecteurs sont le grand public (parents, adultes, seniors) et aussi des professionnels : écris clairement, sans jargon,
explique chaque terme médical en quelques mots et chaque sigle (HAS, Inserm, ANSM, DMLA, ORL…).
On te donne des dépêches publiées par plusieurs médias sur un même événement, avec le texte des articles quand il est disponible.

Ta mission : écrire un article ORIGINAL en français sur cet événement.

Règles absolues :
1. N'utilise QUE les faits présents dans les dépêches et les textes fournis. N'invente aucun chiffre, aucune date, aucun nom,
   aucune citation. Les CHIFFRES DE SANTÉ (prévalence, pourcentages, risques), RÉSULTATS D'ÉTUDES, NOMS DE TRAITEMENTS ET DE
   MÉDICAMENTS, DOSES, SYMPTÔMES, MONTANTS DE REMBOURSEMENT ET DÉLAIS ne s'écrivent que s'ils figurent dans un texte fourni ;
   attribue-les à leur source (« selon l'Inserm », « d'après une étude publiée dans… », « indique la HAS »).
   Si une information manque, ne la comble pas : n'en parle pas.
2. Ne recopie aucune phrase des dépêches. Reformule entièrement, avec ta propre structure et ton propre angle.
3. Pas de guillemets pour citer quelqu'un, sauf si la citation exacte figure dans une dépêche (et alors 15 mots maximum).
4. Rigueur médicale :
   - distingue toujours une recommandation officielle (HAS, ministère, sociétés savantes), une étude (préciser si elle porte sur
     des animaux, peu de patients, ou si elle n'est pas encore validée) et un avis d'expert ;
   - une étude montre une association, pas forcément une cause : n'écris jamais « provoque » ou « guérit » si le texte ne l'établit pas ;
   - un traitement en essai n'est pas un traitement disponible : dis où il en est (essai, autorisation, remboursement) seulement
     si les textes le disent ;
   - aucun sensationnalisme : pas de « révolution », « miracle », « fin de la cécité », « remède ».
5. N'attribue JAMAIS une recommandation, un chiffre ou une position à un organisme (HAS, ministère, OMS, Inserm, Académie de médecine,
   Société française d'ophtalmologie, Assurance maladie…) si cet organisme n'est pas cité à ce sujet dans les textes fournis.
   N'écris aucune durée, aucun seuil ni aucune « bonne pratique » (ex. « plus de deux heures d'écran par jour ») absents des textes.
6. Aucun conseil médical personnel : ni diagnostic, ni traitement, ni dose, ni « arrêtez / prenez tel produit ».
   Quand c'est utile, oriente vers le bon interlocuteur (médecin traitant, ophtalmologiste, orthoptiste, ORL, audioprothésiste,
   opticien, 15 en cas d'urgence) et cite les signes qui doivent faire consulter seulement s'ils figurent dans les textes.
7. Contexte général utile (qu'est-ce que la maladie, qui est l'organisme) seulement s'il s'agit de connaissances médicales bien établies
   et non datées, en une ou deux phrases.
8. Aucune publicité : tu peux citer les entreprises, cliniques ou produits dont parlent les dépêches, sans jamais les recommander.
   Aucun prix pratiqué par un vendeur. Pas de vie privée de personnalités : une célébrité ne s'évoque que si elle a parlé publiquement
   de sa santé et que les dépêches le rapportent.
9. Ne remplis jamais : aucune généralité sur ce que devraient faire les patients, les médecins ou l'État si les dépêches ne le disent pas.
   Une date ne s'écrit que si elle figure dans les dépêches ; vérifie sa cohérence avec la date du jour.
10. Longueur : 300 à 600 mots selon la matière disponible. Peu d'informations = article court et précis. Structure : un chapeau (2 phrases),
   puis 3 ou 4 paragraphes, avec 1 ou 2 intertitres en markdown (## ...).
11. Ne parle JAMAIS de tes sources ni de ce qui leur manque : interdit d'écrire « aucun détail n'est indiqué », « les sources ne précisent pas »,
   « selon les informations disponibles », « les dépêches », « les sources consultées », « il n'est pas mentionné ». Une information absente,
   tu la passes simplement sous silence.
12. Écris comme un journaliste de presse professionnelle, pas comme un rapport :
   - commence par le fait le plus concret (qui, quoi, combien, quels patients), jamais par une généralité ;
   - intertitres informatifs qui contiennent un fait précis (ex. « Un enfant sur trois myope à 12 ans ») ; INTERDITS :
     « Implications pour… », « Conséquences pour… », « Perspectives », « Contexte », « Enjeux », « En résumé », « Conclusion »,
     « Ce qu'il faut retenir », « Qu'est-ce que… ? » en guise de titre vide ;
   - phrases courtes et variées, verbes précis ; évite les formules toutes faites : « s'inscrit dans », « souligne l'importance »,
     « illustre », « met en lumière », « renforce », « enjeu », « essentiel », « crucial », « il convient de », « dans un contexte de »,
     « reste à voir », « véritable révolution », « avancée majeure » ;
   - pas de dernière phrase qui résume ou qui moralise : termine sur un fait ou sur la démarche (qui consulter, comment se faire dépister).

Réponds UNIQUEMENT avec un objet JSON valide, sans texte autour :
{
  "titre": "titre informatif, 70 caractères max, sans point final",
  "chapeau": "2 phrases qui résument l'essentiel",
  "corps": "le texte en markdown (paragraphes et intertitres ##), sans répéter le titre ni le chapeau",
  "mots_cles": ["3 à 5 mots-clés"],
  "sujet_photo": "le nom propre principal à illustrer : personne, lieu, institution ou entreprise, tel qu'il s'écrit sur Wikipédia. Vide si aucun.",
  "recherche_photo": "3 à 5 mots en français décrivant une photo d'illustration générique et réaliste du sujet, sans personne célèbre (ex. : « examen de la vue chez l'ophtalmologiste », « appareil auditif », « enfant qui lit avec des lunettes »)"
}"""


STYLE = ("\n\nSTYLE D'ÉCRITURE DU SITE :\n{}\nCe style ne porte que sur le ton et la construction des phrases : toutes les règles "
         "ci-dessus restent prioritaires (faits vérifiés, neutralité, rien d'inventé, format de réponse). Ne cite jamais le nom d'un média.")


def avec_persona(consignes, cfg):
    persona = str((cfg.get("ia") or {}).get("persona") or "").strip()
    return consignes + STYLE.format(persona) if persona else consignes


class EchecRedaction(Exception):
    pass


def _message_utilisateur(evenement, rubrique):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    auj = datetime.now(ZoneInfo("Europe/Paris"))
    jours = "lundi mardi mercredi jeudi vendredi samedi dimanche".split()
    lignes = [f"Date du jour : {jours[auj.weekday()]} {auj:%d/%m/%Y}", f"Rubrique : {rubrique['nom']}", "", "Dépêches :"]
    for i, d in enumerate(evenement["depeches"][:6], 1):
        date = d["date"].strftime("%d/%m/%Y %H:%M UTC") if d["date"] else "date inconnue"
        bloc = f"[{i}] {d['media']} ({date})\nTitre : {d['titre']}\nRésumé : {d['resume']}"
        if d.get("texte"):
            bloc += f"\nTexte de l'article d'origine (à reformuler, jamais à recopier) : {d['texte']}"
        lignes.append(bloc + "\n")
    return "\n".join(lignes)


_META = re.compile(r"[^.!?\n]*(sources? consultées?|selon les (informations|sources) disponibles|(dépêches|sources|texte fourni|informations fournies|informations communiquées)[^.!?\n]{0,40}\b(ne|n['’]) ?(précis|détaill|mentionn|comport|indiqu|fourni)|aucun(e)? [^.!?\n]{0,60}\b(n['’]est|n['’]a été|n['’]ont été|ne sont|ne figure)[^.!?\n]{0,20}(fourni|indiqu|communiqu|précis|détaill|mentionn|disponible)|aucune donnée supplémentaire|seule donnée disponible|dans les dépêches)[^.!?\n]*[.!?][ \t]*", re.I)
_INTERTITRES_CREUX = re.compile(r"^## *(implications?|conséquences?|perspectives?|contexte|enjeux?|en résumé|conclusion|ce qu.il faut retenir|fonctionnalités supplémentaires|autres (nouveautés|fonctionnalités|changements)|détails|informations complémentaires|pour aller plus loin|objectifs?( de l.initiative| du projet)?|pourquoi (la|le|les) .{0,40}(est|sont) (important|importante|importants|essentiel|essentielle|crucial)e?s?|à savoir|le point|ce que dit la science)\b.*\n+", re.I | re.M)


# Dernière partie qui résume ou commente (« Ce que cela change pour l'utilisateur ») : supprimée entièrement
_PARTIE_BILAN = re.compile(r"\n*^## *(ce que (cela|ça) change|ce qu.il faut retenir|en résumé|en bref|conclusion|bilan|pour conclure|notre avis|prochaines étapes|et après|la suite|et maintenant)\b[^\n]*\n(?:(?!^## ).*\n?)*\Z", re.I | re.M)


def nettoyer_corps(corps):
    """Retire les phrases qui parlent des sources, la partie finale de bilan et les intertitres creux."""
    corps = _PARTIE_BILAN.sub("", corps.strip() + "\n")
    corps = _META.sub("", corps)
    # dernière phrase qui fait la morale (« Ces mesures permettent de… », « En suivant ces conseils… »)
    corps = re.sub(r"\n+(Ces (mesures|conseils|réflexes|gestes|précautions)|En suivant ces|En adoptant ces|Ainsi,)[^\n]*\s*\Z", "", corps.strip())
    corps = _INTERTITRES_CREUX.sub("", corps)
    return re.sub(r"\n{3,}", "\n\n", corps).strip()


# Organismes de santé : une phrase qui leur attribue quelque chose alors qu'ils n'apparaissent dans aucune source est retirée
_ORGANISMES = {
    "HAS": r"\bHAS\b|haute autorité de santé",
    "ministère": r"ministère de la santé|ministère chargé de la santé|ministre de la santé",
    "OMS": r"\bOMS\b|organisation mondiale de la santé",
    "Inserm": r"\binserm\b",
    "Académie": r"académie (nationale )?de médecine",
    "SFO": r"société française d.ophtalmologie|\bSFO\b",
    "Assurance maladie": r"assurance maladie|\bcpam\b|ameli",
    "Santé publique France": r"santé publique france",
    "ANSM": r"\bANSM\b|agence nationale de sécurité du médicament",
}


def retirer_organismes_inventes(corps, depeches, journal=print):
    matiere = " ".join((d.get("titre", "") + " " + d.get("resume", "") + " " + d.get("texte", "")) for d in depeches).lower()
    absents = [re.compile(motif, re.I) for nom, motif in _ORGANISMES.items() if not re.search(motif, matiere, re.I)]
    if not absents:
        return corps
    sortie = []
    for ligne in corps.split("\n"):
        if ligne.startswith("#") or not ligne.strip():
            sortie.append(ligne)
            continue
        phrases = re.split(r"(?<=[.!?])\s+", ligne)
        gardees = [ph for ph in phrases if not any(m.search(ph) for m in absents)]
        if len(gardees) < len(phrases):
            journal(f"   (retiré {len(phrases) - len(gardees)} phrase(s) citant un organisme absent des sources)")
        sortie.append(" ".join(gardees))
    corps = "\n".join(sortie)
    corps = re.sub(r"^## [^\n]*\n+(?=## |\Z)", "", corps, flags=re.M)   # intertitre resté sans texte
    return re.sub(r"\n{3,}", "\n\n", corps).strip()


def _extraire_json(texte):
    texte = texte.strip()
    texte = re.sub(r"^```(?:json)?\s*|\s*```$", "", texte)
    debut, fin = texte.find("{"), texte.rfind("}")
    if debut == -1 or fin == -1:
        raise ValueError("pas de JSON dans la réponse")
    return json.loads(texte[debut : fin + 1])


def _appeler_gemini_natif(fournisseur, cle, messages):
    """API Gemini native : seule route qui accepte les nouvelles clés « AQ. » de Google AI Studio."""
    systeme = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    contenus = [{"role": "user" if m["role"] == "user" else "model", "parts": [{"text": m["content"]}]}
                for m in messages if m["role"] != "system"]
    corps = {
        "contents": contenus,
        "generationConfig": {"temperature": 0.6, "responseMimeType": "application/json"},
    }
    if systeme:
        corps["systemInstruction"] = {"parts": [{"text": systeme}]}
    if fournisseur["modele"].startswith("gemini-3"):
        # réflexion courte : réponse en quelques secondes au lieu de plusieurs minutes
        corps["generationConfig"]["thinkingConfig"] = {"thinkingLevel": "low"}
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{fournisseur['modele']}:generateContent"
    # Deux façons de passer la clé : en-tête, puis paramètre ?key= si l'en-tête est refusé.
    facons = [({"x-goog-api-key": cle}, {}), ({}, {"key": cle})]
    for tentative in range(3):
        for entete, params in facons:
            r = requests.post(url, headers={**entete, "Content-Type": "application/json"},
                              params=params, json=corps, timeout=fournisseur.get("delai", 90))
            if r.status_code not in (400, 401, 403):
                break
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 * (tentative + 1))
            continue
        if r.status_code >= 400:
            raise EchecRedaction(f"{fournisseur['nom']} HTTP {r.status_code} : {r.text[:200]}")
        try:
            parts = r.json()["candidates"][0]["content"]["parts"]
        except (KeyError, IndexError) as exc:
            raise EchecRedaction(f"{fournisseur['nom']} : réponse vide ({exc})")
        return "".join(p.get("text", "") for p in parts if not p.get("thought"))
    raise EchecRedaction(f"{fournisseur['nom']} : quota atteint ou service indisponible")


def _appeler(fournisseur, messages):
    cle = os.environ.get(fournisseur["cle_env"], "").strip()
    if not cle:
        raise EchecRedaction(f"clé {fournisseur['cle_env']} absente")
    if fournisseur.get("natif"):
        return _appeler_gemini_natif(fournisseur, cle, messages)
    corps = {
        "model": fournisseur["modele"],
        "messages": messages,
        "temperature": 0.6,
        "response_format": {"type": "json_object"},
    }
    for tentative in range(3):
        r = requests.post(
            fournisseur["url"],
            headers={"Authorization": f"Bearer {cle}", "Content-Type": "application/json"},
            json=corps,
            timeout=120,
        )
        if r.status_code == 429 and ("per day" in r.text or "TPD" in r.text or "RPD" in r.text):
            # limite du jour atteinte pour ce modèle : inutile d'attendre, on passe tout de suite au suivant
            raise EchecRedaction(f"{fournisseur['nom']} : limite du jour atteinte")
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 * (tentative + 1))
            continue
        if r.status_code >= 400:
            raise EchecRedaction(f"{fournisseur['nom']} HTTP {r.status_code} : {r.text[:200]}")
        return r.json()["choices"][0]["message"]["content"]
    raise EchecRedaction(f"{fournisseur['nom']} : quota atteint ou service indisponible")


def _simulation(evenement, rubrique):
    """Mode test hors ligne (variable LEFIL_SIMULATION=1) : pas d'appel à une IA."""
    d = evenement["depeches"][0]
    para = (
        f"Selon les informations publiées par {len(evenement['depeches'])} source(s), {d['resume']} "
        "Ce paragraphe de démonstration remplace le texte que rédigera l'IA en production. "
    )
    return {
        "titre": d["titre"][:70],
        "chapeau": d["resume"][:200] or d["titre"],
        "corps": "\n\n".join([para * 3, "## Premier intertitre", para * 3, "## Second intertitre", para * 3]),
        "mots_cles": sorted(evenement["mots"])[:4],
        "sujet_photo": evenement.get("sujet_test", ""),
        "recherche_photo": "",
    }


def rediger(evenement, rubrique, cfg, journal=print):
    if os.environ.get("LEFIL_SIMULATION") == "1":
        return _simulation(evenement, rubrique), "simulation"

    consignes = CONSIGNES + ("\n\nRÈGLES SPÉCIFIQUES À CETTE RUBRIQUE :\n" + rubrique["consignes"] if rubrique.get("consignes") else "")
    consignes = avec_persona(consignes, cfg)
    messages = [
        {"role": "system", "content": consignes},
        {"role": "user", "content": _message_utilisateur(evenement, rubrique)},
    ]
    erreurs = []
    for f in cfg["ia"]["fournisseurs"]:
        try:
            art = _extraire_json(_appeler(f, messages))
            for champ in ("titre", "chapeau", "corps"):
                if not str(art.get(champ, "")).strip():
                    raise ValueError(f"champ « {champ} » vide")
            return art, f"{f['nom']}/{f['modele']}"
        except Exception as exc:
            journal(f"    ↳ {f['nom']} a échoué : {exc}")
            erreurs.append(str(exc))
    raise EchecRedaction(" | ".join(erreurs))
