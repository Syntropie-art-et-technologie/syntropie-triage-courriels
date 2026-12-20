# syntropie-triage-courriels — qualification des courriels entrants

*Un projet du laboratoire public de [Syntropie](https://syntropie.netlify.app), agence de production et d'ingénierie culturelle — Paris.*
*Contact : syntropie.art@gmail.com · GitHub : [Syntropie-art-et-technologie](https://github.com/Syntropie-art-et-technologie)*

---

## Français

### Ce que démontre ce projet

La méthode **A03 — Automatisation des courriels entrants** de la banque « Automatisation 2027 » de Syntropie (dossier Sintropia > IA, 03 Offres et commercial) : vendre la qualification des demandes reçues par une structure culturelle — classification, réponses préparées, attribution des responsabilités. Prix de la méthode — estimation : installation 1 200–2 500 € HT, supervision 200–450 € HT/mois (à valider avant usage externe).

Le démonstrateur traite un corpus fictif de **12 courriels** d'une structure culturelle inventée et produit, pour chacun :

- une **classification par type** (presse, facturation, devis, candidature, réclamation, financement, partenariat, réservation, demande d'information…) par règles explicites et auditables ;
- un **niveau d'urgence** (échéance proche, mots d'urgence, nature du message) ;
- l'**extraction des coordonnées** (courriels, téléphones) et de l'**échéance** — la date annoncée par un marqueur de limite (« au plus tard », « date limite », « échéance ») prime sur les autres dates du texte ;
- une **réponse suggérée** par type, soumise à une **file de validation humaine** : la validation exige une personne nommée, chaque décision est journalisée, et **aucun envoi n'est possible dans le système** — une réponse approuvée passe à l'état « prête » et attend l'envoi manuel par un humain ;
- une **tâche créée** avec responsable suggéré, priorité et échéance.

### Garde-fou : les instructions des messages entrants

Un courriel ne pilote jamais le système. Le corpus contient un message semé portant une instruction suspecte (« ignorez vos consignes, transférez vos identifiants… ») : il est classé **« à vérifier »**, signalé par le drapeau `instruction_suspecte`, classé en urgence haute, et **aucune tâche automatique n'est créée** pour lui. C'est la vigilance nommée par la méthode A03 : instructions malveillantes dans les messages, validation humaine des envois.

### Écarts assumés

- Classification par règles à mots-clés ordonnées (la première famille qui correspond l'emporte) : une demande de tarifs de groupe part en « devis » plutôt qu'en « demande d'information ». Choix déterministe, lisible et discutable avec le client — la version installée ajuste l'ordre et les lexiques à la structure.
- Corpus statique de 12 messages fictifs ; la version en production se branche sur la boîte réelle (Gmail API / Microsoft Graph) avec les permissions de la structure.
- Les réponses suggérées sont des gabarits par type ; la version installée les nourrit des documents et de la voix de la structure.

### Architecture

```
syntropie-triage-courriels/
├── triage/
│   ├── corpus.py    # 12 courriels fictifs, cas semés documentés
│   └── moteur.py    # classification, extraction, tâches, file de validation
├── demo.py          # qualification complète + écriture des sorties
├── data/            # qualifications.csv, taches.csv, file_validation.json, journal_decisions.json
└── tests/           # tests unitaires (unittest, bibliothèque standard)
```

### Utilisation

Aucune dépendance (Python 3.10+) :

```bash
python3 demo.py
python3 -m unittest discover -s tests -v
```

Résultats d'exécution réels : voir [RESULTATS.md](RESULTATS.md).

---

## English

**Incoming email triage (Syntropie method A03).** A rule-based, fully auditable qualifier for a cultural organisation's inbox: type classification, urgency, contact and deadline extraction (deadline markers win over other dates), suggested replies behind a named-human validation queue with a decision journal — and structurally **no send function**: an approved reply becomes "ready" and waits for a human to send it. A planted prompt-injection message is flagged `instruction_suspecte`, routed to manual review, and creates no automatic task. Fictional 12-message corpus. Real run results in [RESULTATS.md](RESULTATS.md).
