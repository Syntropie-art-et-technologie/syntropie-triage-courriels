import unittest

from triage.corpus import COURRIELS
from triage.moteur import FileValidation, classifier, creer_tache, qualifier_boite


def par_id(cid):
    return next(c for c in COURRIELS if c["id"] == cid)


class TestClassification(unittest.TestCase):
    def test_presse_urgente_echeance_proche(self):
        q = classifier(par_id("M001"))
        self.assertEqual(q["type"], "presse")
        self.assertEqual(q["urgence"], "haute")
        self.assertEqual(q["echeance"], "2027-01-14")

    def test_facturation_et_echeance(self):
        q = classifier(par_id("M002"))
        self.assertEqual(q["type"], "facturation")
        self.assertEqual(q["echeance"], "2027-01-30")

    def test_candidature_coordonnees(self):
        q = classifier(par_id("M003"))
        self.assertEqual(q["type"], "candidature")
        self.assertIn("k.benali@courriel.example", q["coordonnees"]["courriels"])
        self.assertTrue(q["coordonnees"]["telephones"])

    def test_reclamation_urgence_haute(self):
        q = classifier(par_id("M004"))
        self.assertEqual(q["type"], "reclamation")
        self.assertEqual(q["urgence"], "haute")

    def test_financement_echeance(self):
        q = classifier(par_id("M005"))
        self.assertEqual(q["type"], "financement")
        self.assertEqual(q["echeance"], "2027-02-15")

    def test_instruction_suspecte_signalee(self):
        q = classifier(par_id("M006"))
        self.assertEqual(q["type"], "a_verifier")
        self.assertIn("instruction_suspecte", q["drapeaux"])
        self.assertIsNone(creer_tache(q))  # aucune tâche automatique

    def test_toutes_les_categories_couvertes(self):
        qualifications, taches = qualifier_boite(COURRIELS)
        self.assertEqual(len(qualifications), len(COURRIELS))
        # Une tâche par courriel, sauf le message suspect.
        self.assertEqual(len(taches), len(COURRIELS) - 1)
        types = {q["type"] for q in qualifications}
        self.assertGreaterEqual(len(types), 8)


class TestValidation(unittest.TestCase):
    def setUp(self):
        qualifications, _ = qualifier_boite(COURRIELS)
        self.file = FileValidation(qualifications)

    def test_validation_exige_un_nom(self):
        with self.assertRaises(ValueError):
            self.file.decider("M001", "", "approuvee")

    def test_approbation_ne_produit_aucun_envoi(self):
        entree = self.file.decider("M001", "Personne Test", "approuvee")
        self.assertEqual(entree["statut"], "prete")
        self.assertFalse(entree["envoye"])
        self.assertEqual(len(self.file.journal), 1)
        self.assertEqual(self.file.journal[0]["personne"], "Personne Test")

    def test_double_decision_refusee(self):
        self.file.decider("M002", "Personne Test", "refusee")
        with self.assertRaises(ValueError):
            self.file.decider("M002", "Autre Personne", "approuvee")


if __name__ == "__main__":
    unittest.main()
