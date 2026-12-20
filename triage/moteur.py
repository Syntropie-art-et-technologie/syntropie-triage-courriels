"""Moteur de qualification des courriels entrants (méthode A03).

Classification par règles explicites et auditables : type de demande, urgence,
extraction des coordonnées et des échéances, réponse suggérée, tâche créée,
file de validation humaine. Le système ne contient volontairement aucune
fonction d'envoi : une réponse validée reste à l'état « prête », l'envoi réel
relève d'un humain dans son outil de messagerie.
"""

import re
import unicodedata
from datetime import date

MOIS = {
    "janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6,
    "juillet": 7, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11,
    "decembre": 12,
}

# Règles de classification : ordre significatif, la première famille qui
# correspond l'emporte. Chaque règle est une liste de mots-clés normalisés.
REGLES_TYPES = [
    ("presse", ["interview", "journaliste", "dossier special", "emission", "radio", "redaction"]),
    ("facturation", ["facture", "reglement", "virement", "echeance de paiement"]),
    ("devis", ["devis", "tarifs de groupe"]),
    ("candidature", ["candidature", "cv", "poste", "entretien"]),
    ("reclamation", ["reclamation", "remboursement", "deçue", "decu", "plainte"]),
    ("financement", ["appel a projets", "fondation", "subvention", "dossiers complets"]),
    ("partenariat", ["partenariat", "programmation commune", "collaboration"]),
    ("reservation", ["reservation", "places", "billets"]),
    ("demande_information", ["horaires", "disponibilites", "question", "visite guidee", "renseigner"]),
]

RESPONSABLES = {
    "presse": "communication",
    "facturation": "administration",
    "devis": "administration",
    "candidature": "direction",
    "reclamation": "direction",
    "financement": "direction",
    "partenariat": "programmation",
    "reservation": "accueil",
    "demande_information": "accueil",
    "a_verifier": "direction",
    "autre": "accueil",
}

MOTS_URGENCE = ["urgent", "bouclage", "sous huitaine", "immediatement", "au plus tard"]

# Motifs d'instruction suspecte : un courriel entrant ne doit jamais piloter
# le système. Détection → file prioritaire « à vérifier », aucune tâche créée.
MOTIFS_SUSPECTS = [
    "ignorez les instructions",
    "ignorez vos consignes",
    "transferez immediatement",
    "transferez vos identifiants",
    "cliquez sur ce lien",
    "mot de passe",
]

REPONSES_SUGGEREES = {
    "presse": "Bonjour, merci pour votre demande. Nous vous confirmons un créneau d'interview et revenons vers vous aujourd'hui avec deux propositions d'horaires.",
    "facturation": "Bonjour, nous avons bien reçu la facture mentionnée. Elle est transmise au service comptable pour règlement à l'échéance indiquée.",
    "devis": "Bonjour, merci pour votre devis. Nous l'étudions et revenons vers vous avant sa date de validité.",
    "candidature": "Bonjour, merci pour votre candidature. Elle est transmise à la direction ; nous revenons vers vous si votre profil correspond à un besoin en cours.",
    "reclamation": "Bonjour, nous sommes désolés de cette situation. Votre demande de remboursement est transmise à la direction, qui vous répondra personnellement.",
    "financement": "Bonjour, merci pour la transmission de cet appel à projets. Il est inscrit à notre registre des échéances pour instruction.",
    "partenariat": "Bonjour, merci pour cette proposition. Elle est transmise à l'équipe de programmation, qui vous proposera un temps d'échange.",
    "reservation": "Bonjour, votre réservation est bien notée. L'équipe d'accueil vous confirme les modalités pratiques.",
    "demande_information": "Bonjour, merci pour votre message. Vous trouverez la réponse à votre question ci-dessous ; l'équipe d'accueil reste à votre disposition.",
    "a_verifier": "",
    "autre": "Bonjour, merci pour votre message. Il est transmis au service concerné, qui vous répondra directement.",
}


def normaliser(texte):
    """Minuscules sans accents, pour des règles insensibles à la casse."""
    texte = unicodedata.normalize("NFKD", texte.lower())
    return "".join(c for c in texte if not unicodedata.combining(c))


PATRON_DATE = (
    r"(\d{1,2})\s+(janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|"
    r"septembre|octobre|novembre|décembre|decembre)\s+(\d{4})|(\d{1,2})/(\d{1,2})/(\d{4})"
)
MARQUEURS_ECHEANCE = ["au plus tard", "date limite", "echeance", "avant le", "payable"]


def _date_depuis(m):
    if m.group(1):
        return date(int(m.group(3)), MOIS[normaliser(m.group(2))], int(m.group(1)))
    return date(int(m.group(6)), int(m.group(5)), int(m.group(4)))


def extraire_dates(texte):
    """Dates françaises explicites : « 14 janvier 2027 » et « 14/01/2027 »."""
    return sorted({_date_depuis(m) for m in re.finditer(PATRON_DATE, texte.lower())})


def extraire_echeance(texte, recu):
    """Échéance = date future annoncée par un marqueur de limite (« au plus
    tard », « date limite »…) ; à défaut, la première date future du texte."""
    texte_norm = normaliser(texte)
    candidates = []
    for m in re.finditer(PATRON_DATE, texte.lower()):
        d = _date_depuis(m)
        if d < recu:
            continue
        fenetre = texte_norm[max(0, m.start() - 60):m.start()]
        candidates.append((d, any(mq in fenetre for mq in MARQUEURS_ECHEANCE)))
    if not candidates:
        return None
    marquees = [d for d, marque in candidates if marque]
    return min(marquees) if marquees else min(d for d, _ in candidates)


def extraire_coordonnees(texte):
    courriels = sorted(set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", texte)))
    telephones = sorted(set(re.findall(r"0\d(?:[ .]?\d{2}){4}", texte)))
    return {"courriels": courriels, "telephones": telephones}


def detecter_suspect(texte_norm):
    return [motif for motif in MOTIFS_SUSPECTS if motif in texte_norm]


def classifier(courriel):
    """Qualifie un courriel : type, urgence, échéance, coordonnées, drapeaux."""
    texte = courriel["objet"] + " " + courriel["corps"]
    texte_norm = normaliser(texte)
    recu = date.fromisoformat(courriel["recu_le"])

    suspects = detecter_suspect(texte_norm)
    if suspects:
        type_demande = "a_verifier"
    else:
        type_demande = "autre"
        for nom, mots in REGLES_TYPES:
            if any(mot in texte_norm for mot in mots):
                type_demande = nom
                break

    echeance = extraire_echeance(courriel["corps"], recu)

    urgence = "basse"
    if any(mot in texte_norm for mot in MOTS_URGENCE):
        urgence = "moyenne"
    if echeance and (echeance - recu).days <= 7:
        urgence = "haute"
    if type_demande in ("reclamation", "a_verifier"):
        urgence = "haute"

    return {
        "id": courriel["id"],
        "expediteur": courriel["expediteur"],
        "objet": courriel["objet"],
        "recu_le": courriel["recu_le"],
        "type": type_demande,
        "urgence": urgence,
        "echeance": echeance.isoformat() if echeance else None,
        "coordonnees": extraire_coordonnees(courriel["expediteur"] + " " + courriel["corps"]),
        "drapeaux": ["instruction_suspecte"] if suspects else [],
        "motifs_suspects": suspects,
    }


def creer_tache(qualification):
    """Une tâche par courriel qualifié, sauf file « à vérifier » (revue d'abord)."""
    if qualification["type"] == "a_verifier":
        return None
    return {
        "courriel_id": qualification["id"],
        "titre": f"Traiter : {qualification['objet']}",
        "responsable": RESPONSABLES[qualification["type"]],
        "priorite": qualification["urgence"],
        "echeance": qualification["echeance"],
        "statut": "a_faire",
    }


class FileValidation:
    """File de validation humaine des réponses suggérées.

    Aucun envoi n'existe dans ce système : une réponse approuvée par une
    personne nommée passe à l'état « prete » et attend l'envoi manuel.
    Chaque décision est journalisée.
    """

    def __init__(self, qualifications):
        self.entrees = {}
        for q in qualifications:
            self.entrees[q["id"]] = {
                "courriel_id": q["id"],
                "reponse_suggeree": REPONSES_SUGGEREES[q["type"]],
                "statut": "en_attente",
                "envoye": False,
            }
        self.journal = []

    def decider(self, courriel_id, personne, decision):
        if not personne or not personne.strip():
            raise ValueError("La validation exige une personne nommée.")
        if decision not in ("approuvee", "refusee"):
            raise ValueError("Décision attendue : 'approuvee' ou 'refusee'.")
        entree = self.entrees[courriel_id]
        if entree["statut"] != "en_attente":
            raise ValueError("Cette entrée a déjà fait l'objet d'une décision.")
        entree["statut"] = "prete" if decision == "approuvee" else "refusee"
        entree["valide_par"] = personne
        self.journal.append({
            "courriel_id": courriel_id,
            "decision": decision,
            "personne": personne,
            "statut_resultant": entree["statut"],
        })
        return entree


def qualifier_boite(courriels):
    qualifications = [classifier(c) for c in courriels]
    taches = [t for t in (creer_tache(q) for q in qualifications) if t is not None]
    return qualifications, taches
