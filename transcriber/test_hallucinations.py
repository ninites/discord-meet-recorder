import unittest

from hallucinations import is_hallucination, is_prompt_echo


class HallucinationsTest(unittest.TestCase):
    def test_phrases_inventees_relevees_dans_nos_meets(self):
        for text in [
            "Merci d'avoir regardé cette vidéo.",
            "Merci d’avoir regardé cette vidéo !",
            "J'espère que vous avez apprécié cette vidéo.",
            "Sous-titrage ST'501",
            "S'il vous plaît, abonnez-vous à la chaîne, abonnez-vous à notre chaîne.",
            "Sous-titres réalisés par la communauté d'Amara.org",
            "Thank you for watching!",
        ]:
            with self.subTest(text=text):
                self.assertTrue(is_hallucination(text))

    def test_vraies_interventions_gardees(self):
        for text in [
            "Merci.",
            "OK.",
            "Mmh.",
            "Oui, mais il met des dates, j'ai vu un transcript tout à l'heure, regarde.",
            "Après, j'ai regardé le coin d'André et j'ai vu qu'il y a Romain et Guillermo",
            "Je sais pas, je vais pas regarder, tiens.",
            "Merci Claude pour les travaux.",
            "Tu peux regarder la vidéo de la démo que j'ai envoyée ?",
            "On s'abonne à quel topic Kafka ?",
        ]:
            with self.subTest(text=text):
                self.assertFalse(is_hallucination(text))



class PromptEchoTest(unittest.TestCase):
    PROMPT = (
        "Réunion de l équipe tech Placeloop : Laël, Guillermo, Romain, Hugo, Fathy, François, Anaïs, Mézoutte. "
        "Placeloop, Placeloop Meet Recorder, Claude, Mattermost, Teamsupport, Jira, Proxmox, Docker, staging, prod."
    )

    def test_morceaux_du_prompt_recopies(self):
        # Relevés dans nos transcriptions entre le 20 et le 30/11.
        for text in [
            "Réunion de l équipe Placeloop",
            "Réunion de l'équipe Placeloop.",
            "Réunion de l'équipe.",
            "Placeloop, Placeloop, Placeloop Meet",
            "Réunion de la équipe Placeloop, Laël, Guillermo, Romain, Hugo, Fathy, Mézoutte.",
        ]:
            with self.subTest(text=text):
                self.assertTrue(is_prompt_echo(text, self.PROMPT))

    def test_vraies_phrases_gardees(self):
        for text in [
            "Ok, bon, de toute façon, on fait un passage aux Teamsupport.",
            "Le ES5 est trop vieux pour la faille.",
            "Guillermo, tu peux regarder la PR sur Jira ?",
            "Mm-hmm.",
            "OK.",
        ]:
            with self.subTest(text=text):
                self.assertFalse(is_prompt_echo(text, self.PROMPT))

    def test_sans_prompt(self):
        self.assertFalse(is_prompt_echo("Réunion de l équipe Placeloop", None))
        self.assertFalse(is_prompt_echo("Réunion de l équipe Placeloop", ""))


if __name__ == "__main__":
    unittest.main()
