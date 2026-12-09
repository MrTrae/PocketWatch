#!/usr/bin/env python3
"""
Local study bank generator for the Jack&Bean project.

Usage:
    python3 generate_study_bank.py --input-file chapter1.txt
    python3 generate_study_bank.py --paste
    python3 generate_study_bank.py --input-file notes.txt --output study_bank.json

Environment:
    OPENAI_API_KEY must be set before running.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

from openai import OpenAI


MODEL_NAME = "gpt-5.4"


SCHEMA_DESCRIPTION = {
    "type": "object",
    "required": ["study_set", "questions"],
    "properties": {
        "study_set": {
            "type": "object",
            "required": ["title", "subject", "source", "created_by", "created_on", "version"],
            "properties": {
                "title": {"type": "string"},
                "subject": {"type": "string"},
                "source": {"type": "string"},
                "created_by": {"type": "string"},
                "created_on": {"type": "string"},
                "version": {"type": "string"},
            },
        },
        "questions": {
            "type": "array",
            "minItems": 3,
            "items": {
                "type": "object",
                "required": [
                    "id",
                    "topic",
                    "term",
                    "question",
                    "answer",
                    "definition",
                    "choices",
                    "explanation",
                    "difficulty",
                    "tags",
                ],
                "properties": {
                    "id": {"type": "string"},
                    "topic": {"type": "string"},
                    "term": {"type": "string"},
                    "question": {"type": "string"},
                    "answer": {"type": "string"},
                    "definition": {"type": "string"},
                    "choices": {
                        "type": "array",
                        "minItems": 4,
                        "maxItems": 4,
                        "items": {"type": "string"},
                    },
                    "explanation": {"type": "string"},
                    "difficulty": {"type": "string"},
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                    },
                },
            },
        },
    },
}


SYSTEM_PROMPT = """
You are generating a study bank JSON file for an educational game platform.

Return ONLY valid JSON.
Do not include markdown.
Do not include commentary.

The JSON must follow this structure:
{
  "study_set": {
    "title": "string",
    "subject": "string",
    "source": "string",
    "created_by": "AI Generator",
    "created_on": "YYYY-MM-DD",
    "version": "1.0"
  },
  "questions": [
    {
      "id": "q001",
      "topic": "string",
      "term": "string",
      "question": "string",
      "answer": "string",
      "definition": "string",
      "choices": ["string", "string", "string", "string"],
      "explanation": "string",
      "difficulty": "easy|medium|hard",
      "tags": ["string", "string"]
    }
  ]
}

Rules:
- Generate exactly the number of questions requested.
- Every question must have 4 answer choices.
- The correct answer must appear exactly once in choices.
- Choices must be plausible distractors.
- Use clear academic phrasing.
- Keep IDs sequential: q001, q002, q003...
- If the material is vocabulary-heavy, populate both "term" and "question".
- If the material is concept-heavy, "term" can be empty but "question" must still be present.
- "definition" can match "answer" when appropriate.
- "difficulty" must be only easy, medium, or hard.
- "created_by" must be "AI Generator".
- "version" must be "1.0".
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a study_bank.json from local study material.")
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument("--input-file", type=str, help="Path to a UTF-8 text file containing study material.")
    source_group.add_argument("--paste", action="store_true", help="Paste study material directly into the terminal.")
    parser.add_argument("--output", type=str, default="study_bank.json", help="Output JSON filename.")
    parser.add_argument("--title", type=str, default="Generated Study Set", help="Title for the study set.")
    parser.add_argument("--subject", type=str, default="General Studies", help="Subject for the study set.")
    parser.add_argument("--source", type=str, default="Local Material", help="Source label for the study set.")
    parser.add_argument("--questions", type=int, default=10, help="Number of questions to generate.")
    return parser.parse_args()


def read_input_text(args: argparse.Namespace) -> str:
    if args.input_file:
        path = Path(args.input_file)
        if not path.exists():
            raise FileNotFoundError(f"Input file not found: {path}")
        return path.read_text(encoding="utf-8")

    print("Paste your study material below. Press Ctrl-D (Linux/macOS) when finished:\n")
    return sys.stdin.read()


def extract_json_object(text: str) -> dict[str, Any]:
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("The model response did not contain a valid JSON object.")

    return json.loads(match.group(0))


def validate_study_bank(data: dict[str, Any], expected_question_count: int) -> None:
    if not isinstance(data, dict):
        raise ValueError("Output must be a JSON object.")

    study_set = data.get("study_set")
    questions = data.get("questions")

    if not isinstance(study_set, dict):
        raise ValueError("Missing or invalid 'study_set'.")
    if not isinstance(questions, list):
        raise ValueError("Missing or invalid 'questions'.")
    if len(questions) != expected_question_count:
        raise ValueError(
            f"Expected {expected_question_count} questions, but got {len(questions)}."
        )

    required_study_fields = {"title", "subject", "source", "created_by", "created_on", "version"}
    missing_study_fields = required_study_fields - set(study_set.keys())
    if missing_study_fields:
        raise ValueError(f"Missing study_set fields: {sorted(missing_study_fields)}")

    for index, item in enumerate(questions, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Question #{index} is not an object.")

        required_question_fields = {
            "id", "topic", "term", "question", "answer", "definition",
            "choices", "explanation", "difficulty", "tags"
        }
        missing_fields = required_question_fields - set(item.keys())
        if missing_fields:
            raise ValueError(f"Question #{index} is missing fields: {sorted(missing_fields)}")

        choices = item["choices"]
        if not isinstance(choices, list) or len(choices) != 4:
            raise ValueError(f"Question #{index} must have exactly 4 choices.")
        if item["answer"] not in choices:
            raise ValueError(f"Question #{index} answer must appear in choices.")
        if item["difficulty"] not in {"easy", "medium", "hard"}:
            raise ValueError(f"Question #{index} has invalid difficulty: {item['difficulty']}")
        if not isinstance(item["tags"], list):
            raise ValueError(f"Question #{index} tags must be a list.")


def generate_study_bank(
    source_text: str,
    title: str,
    subject: str,
    source_label: str,
    question_count: int,
) -> dict[str, Any]:
    client = OpenAI()

    user_prompt = f"""
Create a study bank from the material below.

Metadata:
- title: {title}
- subject: {subject}
- source: {source_label}
- created_on: {date.today().isoformat()}
- question_count: {question_count}

Study material:
\"\"\"
{source_text}
\"\"\"
"""

    response = client.responses.create(
        model=MODEL_NAME,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    output_text = response.output_text
    data = extract_json_object(output_text)

    # Enforce metadata locally
    if isinstance(data.get("study_set"), dict):
        data["study_set"]["title"] = title
        data["study_set"]["subject"] = subject
        data["study_set"]["source"] = source_label
        data["study_set"]["created_by"] = "AI Generator"
        data["study_set"]["created_on"] = date.today().isoformat()
        data["study_set"]["version"] = "1.0"

    validate_study_bank(data, question_count)
    return data


def main() -> int:
    args = parse_args()

    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY is not set.")
        print('Export it first, for example: export OPENAI_API_KEY="your_api_key_here"')
        return 1

    try:
        source_text = read_input_text(args)
        if not source_text.strip():
            raise ValueError("No study material was provided.")

        data = generate_study_bank(
            source_text=source_text,
            title=args.title,
            subject=args.subject,
            source_label=args.source,
            question_count=args.questions,
        )

        output_path = Path(args.output)
        output_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

        print(f"Study bank created successfully: {output_path.resolve()}")
        print(f"Questions generated: {len(data['questions'])}")
        return 0

    except Exception as exc:
        print(f"ERROR: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
