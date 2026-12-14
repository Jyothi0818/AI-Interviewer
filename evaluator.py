
import re
from functools import lru_cache

from sentence_transformers import SentenceTransformer, util


# Load the language model only once
@lru_cache(maxsize=1)
def load_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu"
    )


# Accept alternative words and phrases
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
    original_answer = answer.strip()
    answer = normalize(original_answer)

    keywords = question.get("keywords", [])

    matched = []
    missing = []

    # Step 1: Keyword matching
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

    keyword_score = (
        (len(matched) / len(keywords)) * 10
        if keywords else None
    )

    # Step 2: Semantic similarity
    sample_answer = question.get("sample", "").strip()
    semantic_score = None

    if original_answer and sample_answer:
        model = load_model()

        embeddings = model.encode(
            [original_answer, sample_answer],
            convert_to_tensor=True
        )

        similarity = util.cos_sim(
            embeddings[0],
            embeddings[1]
        ).item()

        # Convert similarity into a 0-10 score
        semantic_score = max(
            0,
            min(10, ((similarity - 0.25) / 0.50) * 10)
        )

    # Step 3: Calculate combined score
    if keyword_score is not None and semantic_score is not None:
        score = (0.30 * keyword_score) + (0.70 * semantic_score)

    elif semantic_score is not None:
        score = semantic_score

    elif keyword_score is not None:
        score = keyword_score

    else:
        score = 0

    score = round(score, 1)

    # Step 4: Generate feedback
    if not original_answer:
        feedback = "No answer provided."

    elif score >= 8:
        feedback = (
            "Excellent answer! Your response is highly relevant "
            "and covers the important concepts."
        )

    elif score >= 6:
        feedback = (
            "Good answer! Your explanation is relevant. "
            "Add a few more important points to improve it."
        )

    elif score >= 4:
        feedback = (
            "Partially correct. Your answer contains some relevant "
            "ideas, but needs more explanation."
        )

    else:
        feedback = (
            "Your answer needs improvement. Review the topic "
            "and try explaining it in more detail."
        )

    return {
        "score": score,
        "matched": matched,
        "missing": missing,
        "feedback": feedback,
        "keyword_score": round(keyword_score, 1) if keyword_score is not None else None,
        "semantic_score": round(semantic_score, 1) if semantic_score is not None else None,
    }
