"""The questions that measure the assistant. They must keep pointing to passages that exist."""

import json
from pathlib import Path
from typing import Any

from app.seed import DATA, PASSAGES

QUESTIONS: list[dict[str, Any]] = json.loads(
    (Path(__file__).parent / "assistant_questions.json").read_text(encoding="utf-8")
)


def test_every_expected_passage_exists() -> None:
    destinations = PASSAGES.validate_json((DATA / "passages.json").read_bytes())
    existing = {f"{slug}/{topic}" for slug, topics in destinations.items() for topic in topics}
    expected = {passage for question in QUESTIONS for passage in question["passages"]}
    assert expected <= existing


def test_a_quarter_of_the_questions_have_no_answer() -> None:
    assert [question["id"] for question in QUESTIONS] == list(range(1, 41))
    assert sum(not question["passages"] for question in QUESTIONS) == 10
