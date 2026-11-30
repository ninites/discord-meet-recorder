"""Phrases que Whisper invente sur du silence ou du bruit.

Whisper a appris sur des vidéos sous-titrées : face à un passage sans parole, il « complète » souvent
avec une fin de vidéo YouTube ou un crédit de sous-titrage. Le filtre de silence de faster-whisper
(no_speech_threshold / log_prob_threshold) ne les attrape pas toutes, car Whisper les produit avec
assurance. On les retire donc d'après leur texte.

La liste ne vise que des tournures qui n'ont rien à faire dans une réunion de travail : un « Merci. »
ou un « OK. » isolé est presque toujours une vraie intervention et reste.
"""

from __future__ import annotations

import re
import unicodedata

_PATTERNS = [
    # Fins de vidéo
    r"merci d'avoir regard[ée]",
    r"merci (à tous )?d'avoir (suivi|écouté) cette vid[ée]o",
    r"(j'esp[èe]re que |si )vous avez (apprécié|aimé) cette vid[ée]o",
    r"à (la prochaine|bientôt|très vite) pour (une|un) (nouvelle|nouveau) vid[ée]o",
    r"abonne[zr]?[- ](vous|toi)",
    r"vous abonner",
    r"(laissez|mettez) un (like|pouce|commentaire)",
    r"activez? la (cloche|clochette)",
    r"(notre|ma|la) cha[îi]ne youtube",
    # Crédits de sous-titrage
    r"sous-titr",
    r"\bst ?'? ?501\b",
    r"amara\.org",
    r"soustitreur",
    # Équivalents anglais, Whisper bascule parfois de langue sur du silence
    r"thanks? (you )?for watching",
    r"please subscribe",
    r"subscribe to (my|our|the) channel",
    r"subtitles by",
]
_REGEX = re.compile("|".join(f"(?:{p})" for p in _PATTERNS), re.IGNORECASE)


def normalize(text: str) -> str:
    return text.replace("’", "'").replace("ʼ", "'").lower()


def is_hallucination(text: str) -> bool:
    return bool(_REGEX.search(normalize(text)))


def _words(text: str) -> list[str]:
    text = unicodedata.normalize("NFD", normalize(text))
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", text).split()


# Au-delà de cette part de mots venus du prompt, la ligne est un recopiage du prompt.
PROMPT_ECHO_RATIO = 0.8
PROMPT_ECHO_MIN_WORDS = 3


def is_prompt_echo(text: str, prompt: str | None) -> bool:
    """Vrai si la ligne n'est qu'un morceau du prompt de vocabulaire (WHISPER_INITIAL_PROMPT).

    Sur un bruit ou un son très court, Whisper recopie volontiers son prompt : avec
    « Réunion de l'équipe tech Placeloop : Laël, Guillermo… », il écrivait « Réunion de l'équipe
    Placeloop » à la place d'un « mmh ». Une vraie phrase de plusieurs mots n'est presque jamais faite
    uniquement des mots du prompt.
    """
    if not prompt:
        return False
    words = _words(text)
    if len(words) < PROMPT_ECHO_MIN_WORDS:
        return False
    vocabulary = set(_words(prompt))
    return sum(w in vocabulary for w in words) / len(words) >= PROMPT_ECHO_RATIO
