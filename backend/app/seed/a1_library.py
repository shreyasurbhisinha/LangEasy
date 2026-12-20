"""Small reviewed A1 library for English, French, and German."""

from __future__ import annotations

import uuid
from typing import Any

NAMESPACE = uuid.UUID("aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee")

LANGUAGE_IDS = {
    "en": uuid.UUID("11111111-1111-4111-8111-111111111111"),
    "fr": uuid.UUID("22222222-2222-4222-8222-222222222222"),
    "de": uuid.UUID("33333333-3333-4333-8333-333333333333"),
}

LANGUAGE_NAMES = {
    "en": "English",
    "fr": "French",
    "de": "German",
}

PAIRS = (("en", "fr"), ("en", "de"), ("fr", "en"), ("fr", "de"), ("de", "en"), ("de", "fr"))

TOPICS = (
    "greetings",
    "numbers",
    "family",
    "food",
    "routine",
    "travel",
)

# Each concept has the target-language word plus glosses in all three languages.
CONCEPTS: list[dict[str, Any]] = [
    {"topic": "greetings", "pos": "interjection", "en": "hello", "fr": "bonjour", "de": "hallo"},
    {
        "topic": "greetings",
        "pos": "interjection",
        "en": "goodbye",
        "fr": "au revoir",
        "de": "tschüss",
    },
    {"topic": "greetings", "pos": "phrase", "en": "please", "fr": "s'il vous plaît", "de": "bitte"},
    {"topic": "greetings", "pos": "interjection", "en": "thank you", "fr": "merci", "de": "danke"},
    {"topic": "greetings", "pos": "adverb", "en": "yes", "fr": "oui", "de": "ja"},
    {"topic": "greetings", "pos": "adverb", "en": "no", "fr": "non", "de": "nein"},
    {
        "topic": "greetings",
        "pos": "interjection",
        "en": "sorry",
        "fr": "pardon",
        "de": "Entschuldigung",
    },
    {
        "topic": "greetings",
        "pos": "phrase",
        "en": "good morning",
        "fr": "bonjour",
        "de": "guten Morgen",
    },
    {
        "topic": "greetings",
        "pos": "phrase",
        "en": "good night",
        "fr": "bonne nuit",
        "de": "gute Nacht",
    },
    {
        "topic": "greetings",
        "pos": "interjection",
        "en": "welcome",
        "fr": "bienvenue",
        "de": "willkommen",
    },
    {"topic": "numbers", "pos": "number", "en": "one", "fr": "un", "de": "eins"},
    {"topic": "numbers", "pos": "number", "en": "two", "fr": "deux", "de": "zwei"},
    {"topic": "numbers", "pos": "number", "en": "three", "fr": "trois", "de": "drei"},
    {"topic": "numbers", "pos": "number", "en": "four", "fr": "quatre", "de": "vier"},
    {"topic": "numbers", "pos": "number", "en": "five", "fr": "cinq", "de": "fünf"},
    {"topic": "numbers", "pos": "number", "en": "six", "fr": "six", "de": "sechs"},
    {"topic": "numbers", "pos": "number", "en": "seven", "fr": "sept", "de": "sieben"},
    {"topic": "numbers", "pos": "number", "en": "eight", "fr": "huit", "de": "acht"},
    {"topic": "numbers", "pos": "number", "en": "nine", "fr": "neuf", "de": "neun"},
    {"topic": "numbers", "pos": "number", "en": "ten", "fr": "dix", "de": "zehn"},
    {"topic": "family", "pos": "noun", "en": "mother", "fr": "mère", "de": "Mutter"},
    {"topic": "family", "pos": "noun", "en": "father", "fr": "père", "de": "Vater"},
    {"topic": "family", "pos": "noun", "en": "sister", "fr": "sœur", "de": "Schwester"},
    {"topic": "family", "pos": "noun", "en": "brother", "fr": "frère", "de": "Bruder"},
    {"topic": "family", "pos": "noun", "en": "child", "fr": "enfant", "de": "Kind"},
    {"topic": "family", "pos": "noun", "en": "family", "fr": "famille", "de": "Familie"},
    {"topic": "family", "pos": "noun", "en": "friend", "fr": "ami", "de": "Freund"},
    {"topic": "family", "pos": "noun", "en": "husband", "fr": "mari", "de": "Ehemann"},
    {"topic": "family", "pos": "noun", "en": "wife", "fr": "femme", "de": "Ehefrau"},
    {"topic": "family", "pos": "noun", "en": "parents", "fr": "parents", "de": "Eltern"},
    {"topic": "food", "pos": "noun", "en": "water", "fr": "eau", "de": "Wasser"},
    {"topic": "food", "pos": "noun", "en": "bread", "fr": "pain", "de": "Brot"},
    {"topic": "food", "pos": "noun", "en": "coffee", "fr": "café", "de": "Kaffee"},
    {"topic": "food", "pos": "noun", "en": "tea", "fr": "thé", "de": "Tee"},
    {"topic": "food", "pos": "noun", "en": "milk", "fr": "lait", "de": "Milch"},
    {"topic": "food", "pos": "noun", "en": "apple", "fr": "pomme", "de": "Apfel"},
    {"topic": "food", "pos": "noun", "en": "rice", "fr": "riz", "de": "Reis"},
    {"topic": "food", "pos": "noun", "en": "cheese", "fr": "fromage", "de": "Käse"},
    {"topic": "food", "pos": "noun", "en": "breakfast", "fr": "petit-déjeuner", "de": "Frühstück"},
    {"topic": "food", "pos": "noun", "en": "dinner", "fr": "dîner", "de": "Abendessen"},
    {"topic": "routine", "pos": "verb", "en": "wake up", "fr": "se réveiller", "de": "aufwachen"},
    {"topic": "routine", "pos": "verb", "en": "eat", "fr": "manger", "de": "essen"},
    {"topic": "routine", "pos": "verb", "en": "work", "fr": "travailler", "de": "arbeiten"},
    {"topic": "routine", "pos": "verb", "en": "study", "fr": "étudier", "de": "lernen"},
    {"topic": "routine", "pos": "verb", "en": "sleep", "fr": "dormir", "de": "schlafen"},
    {"topic": "routine", "pos": "noun", "en": "home", "fr": "maison", "de": "Haus"},
    {"topic": "routine", "pos": "adverb", "en": "today", "fr": "aujourd'hui", "de": "heute"},
    {"topic": "routine", "pos": "adverb", "en": "tomorrow", "fr": "demain", "de": "morgen"},
    {"topic": "routine", "pos": "noun", "en": "morning", "fr": "matin", "de": "Morgen"},
    {"topic": "routine", "pos": "noun", "en": "evening", "fr": "soir", "de": "Abend"},
    {"topic": "travel", "pos": "noun", "en": "train", "fr": "train", "de": "Zug"},
    {"topic": "travel", "pos": "noun", "en": "bus", "fr": "bus", "de": "Bus"},
    {"topic": "travel", "pos": "noun", "en": "ticket", "fr": "billet", "de": "Fahrkarte"},
    {"topic": "travel", "pos": "noun", "en": "station", "fr": "gare", "de": "Bahnhof"},
    {"topic": "travel", "pos": "noun", "en": "hotel", "fr": "hôtel", "de": "Hotel"},
    {"topic": "travel", "pos": "noun", "en": "street", "fr": "rue", "de": "Straße"},
    {"topic": "travel", "pos": "adverb", "en": "left", "fr": "gauche", "de": "links"},
    {"topic": "travel", "pos": "adverb", "en": "right", "fr": "droite", "de": "rechts"},
    {"topic": "travel", "pos": "adverb", "en": "where", "fr": "où", "de": "wo"},
    {"topic": "travel", "pos": "noun", "en": "help", "fr": "aide", "de": "Hilfe"},
]

TOPIC_COPY = {
    "en": {
        "greetings": {
            "title": "Greetings",
            "intro": "Learn the first words you need to meet someone and be polite.",
            "grammar_title": "Hello and goodbye",
            "grammar": "Use a greeting when you arrive and a goodbye when you leave. Add please and thank you to sound polite.",
            "practice": "Greet a classmate, say thank you, and then say goodbye.",
            "summary": "You can now greet someone, thank them, and leave politely.",
        },
        "numbers": {
            "title": "Numbers 1 to 10",
            "intro": "Count from one to ten so you can talk about time, prices, and quantities.",
            "grammar_title": "Counting",
            "grammar": "Say each number clearly. These ten numbers appear in times, phone numbers, and simple prices.",
            "practice": "Count aloud from one to ten, then count back from ten to one.",
            "summary": "You can now count from one to ten.",
        },
        "family": {
            "title": "Family",
            "intro": "Learn the words for close family members and friends.",
            "grammar_title": "Talking about people",
            "grammar": "Use these nouns after a simple phrase such as this is my mother or this is my friend.",
            "practice": "Name three people in a family and one friend.",
            "summary": "You can now name common family members.",
        },
        "food": {
            "title": "Food and drink",
            "intro": "Learn everyday food and drink words for a short cafe or home conversation.",
            "grammar_title": "Ordering simply",
            "grammar": "Ask for a drink or food item and add please. Water, coffee, tea, and bread are common A1 words.",
            "practice": "Ask for water and bread, then say thank you.",
            "summary": "You can now name basic food and drinks.",
        },
        "routine": {
            "title": "Daily routine",
            "intro": "Learn verbs and time words for a simple day.",
            "grammar_title": "A short day",
            "grammar": "Put a time word with a verb: today I work, tomorrow I study, in the morning I wake up.",
            "practice": "Describe your morning with two verbs from this lesson.",
            "summary": "You can now talk about a simple daily routine.",
        },
        "travel": {
            "title": "Getting around",
            "intro": "Learn the words you need for a station, a ticket, and asking for help.",
            "grammar_title": "Asking where",
            "grammar": "Use where with a place word: where is the station, where is the hotel.",
            "practice": "Ask where the station is and say that you need help.",
            "summary": "You can now ask for a place and a ticket.",
        },
    },
    "fr": {
        "greetings": {
            "title": "Les salutations",
            "intro": "Apprenez les premiers mots pour rencontrer quelqu'un et rester poli.",
            "grammar_title": "Bonjour et au revoir",
            "grammar": "Utilisez une salutation en arrivant et un au revoir en partant. Ajoutez s'il vous plaît et merci.",
            "practice": "Saluez un camarade, dites merci, puis dites au revoir.",
            "summary": "Vous pouvez maintenant saluer, remercier et partir poliment.",
        },
        "numbers": {
            "title": "Les nombres de 1 à 10",
            "intro": "Comptez de un à dix pour parler de l'heure, des prix et des quantités.",
            "grammar_title": "Compter",
            "grammar": "Dites chaque nombre clairement. Ces dix nombres apparaissent dans l'heure et les prix simples.",
            "practice": "Comptez à voix haute de un à dix, puis de dix à un.",
            "summary": "Vous pouvez maintenant compter de un à dix.",
        },
        "family": {
            "title": "La famille",
            "intro": "Apprenez les mots pour la famille proche et les amis.",
            "grammar_title": "Parler des personnes",
            "grammar": "Utilisez ces noms après une phrase simple comme voici ma mère ou voici mon ami.",
            "practice": "Nommez trois personnes d'une famille et un ami.",
            "summary": "Vous pouvez maintenant nommer les membres courants de la famille.",
        },
        "food": {
            "title": "Nourriture et boissons",
            "intro": "Apprenez des mots du quotidien pour un café ou un repas simple.",
            "grammar_title": "Commander simplement",
            "grammar": "Demandez une boisson ou un aliment et ajoutez s'il vous plaît.",
            "practice": "Demandez de l'eau et du pain, puis dites merci.",
            "summary": "Vous pouvez maintenant nommer des aliments et des boissons de base.",
        },
        "routine": {
            "title": "La routine quotidienne",
            "intro": "Apprenez des verbes et des mots de temps pour une journée simple.",
            "grammar_title": "Une journée courte",
            "grammar": "Associez un mot de temps et un verbe : aujourd'hui je travaille, demain j'étudie.",
            "practice": "Décrivez votre matin avec deux verbes de cette leçon.",
            "summary": "Vous pouvez maintenant parler d'une routine simple.",
        },
        "travel": {
            "title": "Se déplacer",
            "intro": "Apprenez les mots utiles pour une gare, un billet et demander de l'aide.",
            "grammar_title": "Demander où",
            "grammar": "Utilisez où avec un lieu : où est la gare, où est l'hôtel.",
            "practice": "Demandez où est la gare et dites que vous avez besoin d'aide.",
            "summary": "Vous pouvez maintenant demander un lieu et un billet.",
        },
    },
    "de": {
        "greetings": {
            "title": "Begrüßungen",
            "intro": "Lernen Sie die ersten Wörter, um jemanden zu treffen und höflich zu sein.",
            "grammar_title": "Hallo und Tschüss",
            "grammar": "Nutzen Sie eine Begrüßung beim Kommen und einen Abschied beim Gehen. Ergänzen Sie bitte und danke.",
            "practice": "Begrüßen Sie eine Person, sagen Sie danke und dann tschüss.",
            "summary": "Sie können jetzt grüßen, danken und höflich gehen.",
        },
        "numbers": {
            "title": "Zahlen von 1 bis 10",
            "intro": "Zählen Sie von eins bis zehn für Uhrzeit, Preise und Mengen.",
            "grammar_title": "Zählen",
            "grammar": "Sagen Sie jede Zahl klar. Diese zehn Zahlen kommen bei Uhrzeiten und einfachen Preisen vor.",
            "practice": "Zählen Sie laut von eins bis zehn und dann zurück.",
            "summary": "Sie können jetzt von eins bis zehn zählen.",
        },
        "family": {
            "title": "Familie",
            "intro": "Lernen Sie Wörter für nahe Familie und Freunde.",
            "grammar_title": "Über Personen sprechen",
            "grammar": "Nutzen Sie diese Nomen nach einem einfachen Satz wie das ist meine Mutter.",
            "practice": "Nennen Sie drei Familienmitglieder und einen Freund.",
            "summary": "Sie können jetzt häufige Familienmitglieder nennen.",
        },
        "food": {
            "title": "Essen und Trinken",
            "intro": "Lernen Sie Alltagswörter für ein Café oder eine einfache Mahlzeit.",
            "grammar_title": "Einfach bestellen",
            "grammar": "Bitten Sie um ein Getränk oder Essen und ergänzen Sie bitte.",
            "practice": "Bitten Sie um Wasser und Brot und sagen Sie dann danke.",
            "summary": "Sie können jetzt einfache Speisen und Getränke nennen.",
        },
        "routine": {
            "title": "Tagesablauf",
            "intro": "Lernen Sie Verben und Zeitwörter für einen einfachen Tag.",
            "grammar_title": "Ein kurzer Tag",
            "grammar": "Verbinden Sie ein Zeitwort mit einem Verb: heute arbeite ich, morgen lerne ich.",
            "practice": "Beschreiben Sie Ihren Morgen mit zwei Verben aus dieser Lektion.",
            "summary": "Sie können jetzt über einen einfachen Tagesablauf sprechen.",
        },
        "travel": {
            "title": "Unterwegs",
            "intro": "Lernen Sie Wörter für Bahnhof, Fahrkarte und Hilfe.",
            "grammar_title": "Nach dem Weg fragen",
            "grammar": "Nutzen Sie wo mit einem Ort: wo ist der Bahnhof, wo ist das Hotel.",
            "practice": "Fragen Sie, wo der Bahnhof ist, und sagen Sie, dass Sie Hilfe brauchen.",
            "summary": "Sie können jetzt nach einem Ort und einer Fahrkarte fragen.",
        },
    },
}


def stable_id(name: str) -> uuid.UUID:
    return uuid.uuid5(NAMESPACE, name)


def vocabulary_id(language_code: str, word: str, part_of_speech: str) -> uuid.UUID:
    return stable_id(f"vocab:{language_code}:{word}:{part_of_speech}")


def course_id(explanation: str, target: str, sequence: int = 1) -> uuid.UUID:
    return stable_id(f"course:{explanation}:{target}:A1:{sequence}")


def lesson_id(explanation: str, target: str, sequence: int) -> uuid.UUID:
    return stable_id(f"lesson:{explanation}:{target}:{sequence}")


UNPUBLISHED_COURSE_ID = stable_id("course:unpublished")
UNPUBLISHED_LESSON_ID = stable_id("lesson:unpublished-course")
HIDDEN_LESSON_ID = stable_id("lesson:hidden-in-published-course")


def concepts_for_topic(topic: str) -> list[dict[str, Any]]:
    return [concept for concept in CONCEPTS if concept["topic"] == topic]


def example_sentence(language: str, word: str) -> str:
    if language == "fr":
        return f"Je dis {word}."
    if language == "de":
        return f"Ich sage {word}."
    return f"I say {word}."


def build_lesson_content(
    explanation: str,
    topic: str,
    vocabulary_ids: list[str],
) -> dict[str, Any]:
    copy = TOPIC_COPY[explanation][topic]
    return {
        "schema_version": 1,
        "steps": [
            {"id": "intro", "type": "intro", "title": copy["title"], "body": copy["intro"]},
            {"id": "vocab", "type": "vocabulary", "vocabulary_ids": vocabulary_ids},
            {
                "id": "grammar",
                "type": "grammar",
                "title": copy["grammar_title"],
                "body": copy["grammar"],
                "examples": [copy["practice"]],
            },
            {"id": "practice", "type": "practice", "prompt": copy["practice"]},
            {"id": "summary", "type": "summary", "body": copy["summary"]},
        ],
    }
