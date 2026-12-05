"""Hat eine Frage ein Thema? (Spec 005, AK-25.3; plan.md Abschnitt 4)

Ohne LLM, mit Regeln wie in Spec 003: Aus der Frage fallen die erkannte Person (Name und
Funktion), die erkannte Zeitangabe, Zahlen, Fragewörter, Verben des Sagens, Funktionswörter,
Rat und Gremium sowie Wörter wie «Thema» weg. Bleibt kein inhaltliches Wort mit mindestens drei
Buchstaben, hat die Frage kein Thema: «Was sagte Tamara Funiciello 2025?» ja,
«Was sagte Funiciello 2025 zum Stalking?» nein.

Im Zweifel hat eine Frage ein Thema: Dann läuft sie wie bisher durch Suche und LLM (plan.md,
Abschnitt 10). Eine Frage mit einem Inhaltswort wird so nie zur Themenliste.
"""

from parlrag.query.detect import Detection
from parlrag.query.person import ARTICLES, ATTRIBUTION_WORDS, PARTICLES, SPEECH_STEMS
from parlrag.query.time import FRENCH_SESSIONS, GERMAN_SESSIONS, MONTHS, YEAR_PREPOSITIONS
from parlrag.query.tokens import FUNCTION_WORDS, normalize, tokenize

MIN_CONTENT_LENGTH = 3

# Normalisiert (ohne Akzente, kleingeschrieben). Wörter, die nichts über das Thema sagen.
FILLER_WORDS = frozenset(
    {
        # Deutsch: Fragewörter, Pronomen, Hilfsverben, Präpositionen, Partikel
        "was",
        "wer",
        "wie",
        "wo",
        "wann",
        "warum",
        "weshalb",
        "wieso",
        "wozu",
        "woruber",
        "worum",
        "wovon",
        "welche",
        "welcher",
        "welches",
        "welchen",
        "welchem",
        "hat",
        "haben",
        "hatte",
        "hatten",
        "ist",
        "sind",
        "war",
        "waren",
        "wurde",
        "wurden",
        "wird",
        "werden",
        "sich",
        "er",
        "sie",
        "es",
        "ihr",
        "ihre",
        "ihren",
        "ihrem",
        "ihrer",
        "sein",
        "seine",
        "seinen",
        "seinem",
        "seiner",
        "im",
        "in",
        "am",
        "an",
        "zu",
        "zum",
        "zur",
        "vom",
        "von",
        "mit",
        "fur",
        "auf",
        "bei",
        "uber",
        "und",
        "oder",
        "auch",
        "noch",
        "schon",
        "denn",
        "so",
        "da",
        "dort",
        "hier",
        "alles",
        "etwas",
        "insgesamt",
        "eigentlich",
        "bisher",
        "damals",
        "jeweils",
        "zuletzt",
        "meisten",
        "meist",
        "haufigsten",
        "oft",
        "jahr",
        "jahre",
        "jahren",
        "monat",
        "session",
        "sessionen",
        # Deutsch: Rat, Gremium, Art der Wortmeldung
        "rat",
        "parlament",
        "plenum",
        "bundesversammlung",
        "thema",
        "themen",
        "geschaft",
        "geschafte",
        "geschaften",
        "vorlage",
        "vorlagen",
        "debatte",
        "debatten",
        "votum",
        "voten",
        "rede",
        "reden",
        "wortmeldung",
        "wortmeldungen",
        # Französisch
        "que",
        "qu",
        "qui",
        "quoi",
        "quel",
        "quelle",
        "quels",
        "quelles",
        "lequel",
        "lesquels",
        "comment",
        "pourquoi",
        "quand",
        "ou",
        "il",
        "elle",
        "ils",
        "elles",
        "on",
        "t",
        "s",
        "ce",
        "cet",
        "cette",
        "ces",
        "son",
        "sa",
        "ses",
        "leur",
        "leurs",
        "est",
        "sont",
        "ete",
        "etait",
        "avait",
        "ont",
        "fait",
        "a",
        "d",
        "de",
        "des",
        "du",
        "en",
        "dans",
        "pour",
        "par",
        "avec",
        "sur",
        "lors",
        "et",
        "tout",
        "tous",
        "plus",
        "souvent",
        "jusqu",
        "ici",
        "annee",
        "annees",
        "mois",
        "conseil",
        "parlement",
        "assemblee",
        "pleniere",
        "sujet",
        "sujets",
        "theme",
        "themes",
        "objet",
        "objets",
        "debat",
        "debats",
        "intervention",
        "interventions",
        "discours",
    }
)

# Weitere Verben des Sprechens als Wortanfang (zu SPEECH_STEMS aus der Personenerkennung).
EXTRA_SPEECH_STEMS = (
    "sprech",
    "spricht",
    "redet",
    "geredet",
    "aussert",
    "aeussert",
    "aussern",
    "aeussern",
    "aussprach",
    "parl",
    "interven",
    "exprim",
    "prononc",
)

NO_TOPIC_WORDS = (
    FILLER_WORDS
    | FUNCTION_WORDS
    | ARTICLES
    | ATTRIBUTION_WORDS
    | PARTICLES
    | YEAR_PREPOSITIONS
    | frozenset(MONTHS)
    | frozenset(GERMAN_SESSIONS)
    | frozenset(FRENCH_SESSIONS)
)
NO_TOPIC_STEMS = SPEECH_STEMS + EXTRA_SPEECH_STEMS


def content_words(
    question: str, detection: Detection, speaker_name: str | None = None
) -> list[str]:
    """Inhaltswörter der Frage (wie geschrieben), nach dem Entfernen von Person und Zeitraum.

    `speaker_name`: gesetzte Person («Nachname Vorname»); ihre Namenswörter zählen auch dann
    nicht als Thema, wenn die Erkennung aus war."""
    tokens = tokenize(question)
    skip: set[int] = set()
    for start, end in detection.person_spans:
        skip.update(range(start, end))
    if detection.period is not None:
        skip.update(range(detection.period.start, detection.period.end))
    name_words = {normalize(word) for word in (speaker_name or "").split()}
    words = []
    for i, token in enumerate(tokens):
        norm = token.norm
        if i in skip or token.is_number or norm in name_words:
            continue
        # «est-elle», «a-t-il»: ein Wort mit Bindestrich zählt nur, wenn ein Teil Inhalt ist.
        if all(_no_topic(part) for part in norm.split("-")):
            continue
        words.append(token.text)
    return words


def _no_topic(norm: str) -> bool:
    return (
        len(norm) < MIN_CONTENT_LENGTH or norm in NO_TOPIC_WORDS or norm.startswith(NO_TOPIC_STEMS)
    )


def has_topic(question: str, detection: Detection, speaker_name: str | None = None) -> bool:
    return bool(content_words(question, detection, speaker_name))
