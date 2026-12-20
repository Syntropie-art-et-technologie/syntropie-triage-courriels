"""Démonstration : qualification complète de la boîte fictive.

Écrit dans data/ : qualifications.csv, taches.csv, file_validation.json,
journal_decisions.json. Une décision de démonstration est prise par une
personne nommée (fictive) pour montrer le journal ; aucun envoi n'a lieu.
"""

import csv
import json
import os

from triage.corpus import COURRIELS
from triage.moteur import FileValidation, qualifier_boite

ICI = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ICI, "data")


def main():
    os.makedirs(DATA, exist_ok=True)
    qualifications, taches = qualifier_boite(COURRIELS)

    with open(os.path.join(DATA, "qualifications.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "type", "urgence", "echeance", "drapeaux"])
        for q in qualifications:
            w.writerow([q["id"], q["type"], q["urgence"], q["echeance"] or "",
                        ";".join(q["drapeaux"])])

    with open(os.path.join(DATA, "taches.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["courriel_id", "responsable", "priorite", "echeance", "statut"])
        for t in taches:
            w.writerow([t["courriel_id"], t["responsable"], t["priorite"],
                        t["echeance"] or "", t["statut"]])

    file_validation = FileValidation(qualifications)
    # Décisions de démonstration, prises par une personne nommée (fictive).
    file_validation.decider("M001", "Hélène Roux (démo)", "approuvee")
    file_validation.decider("M004", "Hélène Roux (démo)", "approuvee")
    file_validation.decider("M010", "Hélène Roux (démo)", "refusee")

    with open(os.path.join(DATA, "file_validation.json"), "w", encoding="utf-8") as f:
        json.dump(file_validation.entrees, f, ensure_ascii=False, indent=2)
    with open(os.path.join(DATA, "journal_decisions.json"), "w", encoding="utf-8") as f:
        json.dump(file_validation.journal, f, ensure_ascii=False, indent=2)

    par_type = {}
    for q in qualifications:
        par_type[q["type"]] = par_type.get(q["type"], 0) + 1
    urgentes = [q["id"] for q in qualifications if q["urgence"] == "haute"]
    suspects = [q["id"] for q in qualifications if q["drapeaux"]]

    print(f"Courriels traités            : {len(qualifications)}")
    print(f"Types                        : {par_type}")
    print(f"Urgence haute                : {urgentes}")
    print(f"Instructions suspectes       : {suspects}")
    print(f"Tâches créées                : {len(taches)}")
    print(f"Réponses en attente          : "
          f"{sum(1 for e in file_validation.entrees.values() if e['statut'] == 'en_attente')}")
    print(f"Décisions journalisées       : {len(file_validation.journal)}")
    print("Envois effectués             : 0 (aucune fonction d'envoi dans le système)")
    print("Sorties : data/qualifications.csv ; data/taches.csv ; "
          "data/file_validation.json ; data/journal_decisions.json")


if __name__ == "__main__":
    main()
