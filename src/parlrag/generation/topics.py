"""Antworttext zur Themenliste einer Person (Spec 005, plan.md Abschnitt 6).

Für alte Clients, die nur `answer` lesen: ein Satz in der Sprache der Frage und die Themen als
Liste in Textform. Neue Clients lesen die Themen strukturiert (`topics`). Ohne LLM.
"""

from parlrag.generation.answer import GeneratedAnswer, long_date
from parlrag.query.topics import Topic, TopicList
from parlrag.retrieval.filters import SearchFilters
from parlrag.retrieval.fulltext import detect_query_language


def display_name(name: str) -> str:
    """«Funiciello Tamara» → «Tamara Funiciello»: das letzte Wort ist der Vorname, wie in der
    Erkennung (Spec 003)."""
    words = name.split()
    if len(words) < 2:
        return name
    return " ".join([words[-1], *words[:-1]])


def period_phrase(filters: SearchFilters, language: str) -> str:
    """«2025», «vom 1. März 2022 bis 31. März 2022», «seit …», «bis …» bzw. französisch;
    leer ohne Zeitraum."""
    start, end = filters.date_from, filters.date_to
    fr = language == "fr"
    if start is None and end is None:
        return ""
    if (
        start is not None
        and end is not None
        and (start.month, start.day, end.month, end.day) == (1, 1, 12, 31)
        and start.year == end.year
    ):
        return f"en {start.year}" if fr else str(start.year)
    if start is not None and end is not None:
        if fr:
            return f"du {long_date(start, language)} au {long_date(end, language)}"
        return f"vom {long_date(start, language)} bis {long_date(end, language)}"
    if start is not None:
        return (
            f"depuis le {long_date(start, language)}"
            if fr
            else f"seit {long_date(start, language)}"
        )
    assert end is not None
    return f"jusqu'au {long_date(end, language)}" if fr else f"bis {long_date(end, language)}"


def _of(name: str) -> str:
    """Französisch «de» vor einem Namen, elidiert vor Vokal: «d'Alain Berset»."""
    vowel = name[:1].lower() in "aeiouyàâäéèêëîïôöùûü"
    return f"d'{name}" if vowel else f"de {name}"


def _count(n: int, singular: str, plural: str) -> str:
    return f"{n} {singular if n == 1 else plural}"


def _dates(topic: Topic) -> str:
    first, last = topic.first_date, topic.last_date
    short = "{0.day}.{0.month}.{0.year}"
    if first == last:
        return short.format(first)
    return f"{short.format(first)}–{short.format(last)}"  # noqa: RUF001


def _line(topic: Topic, language: str) -> str:
    votes = (
        _count(topic.votes, "intervention", "interventions")
        if language == "fr"
        else _count(topic.votes, "Votum", "Voten")
    )
    councils = "/".join(topic.councils)
    details = ", ".join(
        part for part in (topic.business_number, councils, votes, _dates(topic)) if part
    )
    return f"- {topic.title} ({details})"


def topics_text(topics: TopicList, filters: SearchFilters, language: str) -> str:
    name = display_name(topics.speaker)
    period = period_phrase(filters, language)
    fr = language == "fr"
    if not topics.topics:
        span = topics.speaker_span
        if span is None:
            return (
                f"Le corpus ne contient aucune intervention {_of(name)}."
                if fr
                else f"Im Korpus gibt es keine Voten von {name}."
            )
        dates = (long_date(span.first, language), long_date(span.last, language))
        if fr:
            missing = f"{name} n'a pas pris la parole {period}".rstrip() + "."
            return (
                f"{missing} Les interventions {_of(name)} dans le corpus vont du {dates[0]} "
                f"au {dates[1]}."
            )
        where = f" {period}" if period else ""
        return (
            f"{name} hat{where} nicht gesprochen. Die Voten von {name} im Korpus reichen vom "
            f"{dates[0]} bis {dates[1]}."
        )
    shown = len(topics.topics)
    if fr:
        intro = (
            f"{name} a pris la parole {period} sur " if period else f"{name} a pris la parole sur "
        )
        intro += (
            f"{_count(topics.total_topics, 'sujet', 'sujets')} "
            f"({_count(topics.total_votes, 'intervention', 'interventions')})."
        )
        lead = "Les plus fréquents :" if shown < topics.total_topics else "Les sujets :"
    else:
        where = f" {period}" if period else ""
        intro = (
            f"{name} sprach{where} zu {_count(topics.total_topics, 'Thema', 'Themen')} "
            f"({_count(topics.total_votes, 'Votum', 'Voten')})."
        )
        lead = "Die häufigsten:" if shown < topics.total_topics else "Die Themen:"
    lines = [_line(topic, language) for topic in topics.topics]
    return "\n".join([f"{intro} {lead}", "", *lines])


def topics_answer(
    question: str, topics: TopicList, filters: SearchFilters, prompt_version: str
) -> GeneratedAnswer:
    """Antwort mit der Themenliste: keine Quellen, kein LLM-Aufruf, keine Ablehnung."""
    language = detect_query_language(question) or "de"
    return GeneratedAnswer(
        answer=topics_text(topics, filters, language),
        insufficient_context=False,
        sources=[],
        context=[],
        usage=None,
        attempts=0,
        prompt_version=prompt_version,
    )
