"""Reconnaît une phrase d'arrêt (STOP_PHRASE) à la fin d'une prise de parole transcrite.

STOP_PHRASE peut contenir plusieurs phrases séparées par « | » : n'importe laquelle arrête le meet.
"""

from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher

# Whisper fait de petites erreurs (« Clode », mot coupé en deux) : on tolère un écart.
SIMILARITY = 0.9
# Pour repérer un recopiage de toutes les phrases (« du Claude pour les travaux. Claude, tu peux
# disposer »), on est plus large : ce contrôle ne sert qu'à rejeter une détection, jamais à arrêter.
RECITATION_SIMILARITY = 0.8
# La phrase doit arriver en fin de prise de parole, à quelques mots près (« …les travaux, à plus »),
# pour ne pas couper le meet quand quelqu'un se contente d'en parler au milieu d'une phrase.
TRAILING_WORDS = 5


def normalize(text: str) -> list[str]:
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", text).split()


def _contains(words: list[str], target: list[str], similarity: float = SIMILARITY) -> bool:
    """Vrai si `target` apparaît dans `words`, à quelques fautes de Whisper près."""
    goal = " ".join(target)
    # Fenêtres d'un mot de plus ou de moins que la phrase, pour les mots fusionnés ou coupés.
    for size in {max(1, len(target) - 1), len(target), len(target) + 1}:
        for start in range(0, max(1, len(words) - size + 1)):
            window = " ".join(words[start : start + size])
            if SequenceMatcher(None, window, goal).ratio() >= similarity:
                return True
    return False


def ends_with_stop_phrase(text: str, phrase: str) -> bool:
    target = normalize(phrase)
    if not target:
        return False
    tail = normalize(text)[-(len(target) + TRAILING_WORDS) :]
    return _contains(tail, target)

def parse_stop_phrases(value: str | None) -> list[str]:
    """« merci Claude pour les travaux | Claude, coupe l'enregistrement » → les phrases, sans les vides."""
    return [p.strip() for p in (value or "").split("|") if p.strip()]


def matching_stop_phrase(text: str, phrases: list[str]) -> str | None:
    """La première phrase d'arrêt par laquelle se termine la prise de parole, sinon None."""
    for phrase in phrases:
        if ends_with_stop_phrase(text, phrase):
            return phrase
    return None


def recites_all_stop_phrases(text: str, phrases: list[str]) -> bool:
    """Vrai si le texte contient toutes les phrases d'arrêt (au moins deux) : personne ne les dit toutes
    d'affilée, c'est la signature d'un Whisper qui recopie la liste des phrases au lieu d'écouter."""
    if len(phrases) < 2:
        return False
    words = normalize(text)
    return all(_contains(words, normalize(p), RECITATION_SIMILARITY) for p in phrases)
