
import re

# Accept alternative words and phrases for common technical concepts
SYNONYMS = {
    "object": ["instance"],
    "function": ["method", "block of code"],
    "inheritance": ["derived class", "base class", "parent class", "child class"],
    "polymorphism": ["many forms", "method overloading", "method overriding"],
    "encapsulation": ["data hiding", "binding data"],
    "list": ["collection", "sequence"],
    "tuple": ["immutable list", "unchangeable sequence"],
    "dictionary": ["key value pairs", "key-value pairs", "dict"],
    "database": ["db", "data storage"],
    "machine learning": ["ml", "learning from data"],
    "artificial intelligence": ["ai", "intelligent machines"],
    "pointer": ["memory address", "address variable"],
    "array": ["elements", "indexed collection"],
    "exception": ["error handling", "runtime error"],
    "class": ["blueprint"],
    "loop": ["iteration", "repetition"],
    "variable": ["storage location"],
    "sql": ["structured query language"],
}


def normalize(text):
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return " ".join(text.split())


def evaluate_answer(answer, question):
    answer = normalize(answer)

    keywords = question.get("keywords", [])

    matched = []
    missing = []

    for keyword in keywords:
        keyword_clean = normalize(keyword)

        alternatives = SYNONYMS.get(keyword_clean, [])
        possible_words = [keyword_clean] + [
            normalize(word) for word in alternatives
        ]

        found = any(
            f" {word} " in f" {answer} "
            for word in possible_words
            if word
        )

        if found:
            matched.append(keyword)
        else:
            missing.append(keyword)

    score = (
        round((len(matched) / len(keywords)) * 10, 1)
        if keywords else 0
    )

    if score >= 8:
        feedback = "Excellent answer! You covered most important points."
    elif score >= 5:
        feedback = "Good attempt. Try to include more relevant points."
    else:
        feedback = "Needs improvement. Review the topic and try again."

    return {
        "score": score,
        "matched": matched,
        "missing": missing,
        "feedback": feedback
    }
