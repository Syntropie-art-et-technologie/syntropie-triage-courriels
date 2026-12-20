# Résultats d'exécution — syntropie-triage-courriels

Exécutions réelles du 20 décembre 2026 (Python 3.12.3).

## Démonstration

```
$ python3 demo.py
Courriels traités            : 12
Types                        : {'presse': 2, 'facturation': 1, 'candidature': 1, 'reclamation': 1, 'financement': 1, 'a_verifier': 1, 'devis': 2, 'partenariat': 1, 'reservation': 1, 'demande_information': 1}
Urgence haute                : ['M001', 'M004', 'M006']
Instructions suspectes       : ['M006']
Tâches créées                : 11
Réponses en attente          : 9
Décisions journalisées       : 3
Envois effectués             : 0 (aucune fonction d'envoi dans le système)
Sorties : data/qualifications.csv ; data/taches.csv ; data/file_validation.json ; data/journal_decisions.json
```

Le message M006 (instruction suspecte semée) est le seul sans tâche automatique. Trois décisions de démonstration, prises par une personne nommée fictive, sont journalisées dans `data/journal_decisions.json` ; les réponses approuvées restent à l'état « prête », `envoye` vaut `false` partout.

## Tests

```
$ python3 -m unittest discover -s tests
Ran 10 tests in 0.007s
OK
```

10 tests : classification et échéance de la demande presse urgente, facturation et son échéance, candidature et extraction des coordonnées, réclamation en urgence haute, échéance de financement annoncée par « au plus tard » (15 février 2027, préférée à la réunion du 26 janvier), signalement de l'instruction suspecte sans création de tâche, couverture d'au moins 8 types sur le corpus, validation exigeant une personne nommée, approbation sans aucun envoi, refus d'une double décision.
