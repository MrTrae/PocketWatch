# Finalized Phase 2 game module
# Standardized profile progress format for RPG resource unlocks.
import json
import os
import random
import time
from dataclasses import dataclass
from typing import List, Optional, Dict, Any

from user import (
    get_user_name,
    get_study_bank_path,
    award_jack_bean,
    get_jack_bean_count,
    record_game_progress,
    add_favorite_game,
)

try:
    from analytics import start_game_session, record_answer
except ImportError:
    start_game_session = None
    record_answer = None

QUESTION_FILE = "study_bank.json"
GAME_KEY = "jack_and_the_beanstalk"
GAME_NAME = "Jack and the Beanstalk"
RESOURCE_NAME = "Jack Bean"
WIN_HEIGHT = 20
RESOURCE_EVERY_CORRECT = 5

@dataclass
class StudyQuestion:
    id: str
    topic: str
    term: str
    question: str
    answer: str
    definition: str
    choices: List[str]
    explanation: str
    difficulty: str

def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")

def pause() -> None:
    input("\nPress Enter to continue...")

def get_study_bank_metadata() -> Dict[str, str]:
    try:
        path = get_study_bank_path()
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            data = {}

        return {
            "study_bank_path": path,
            "study_bank_title": str(data.get("title", os.path.basename(path))),
            "study_bank_subject": str(data.get("subject", "General Studies")),
            "study_bank_source": str(data.get("source", "Unknown")),
            "study_bank_chapter": str(data.get("chapter", "Unknown")),
        }
    except Exception:
        return {
            "study_bank_path": QUESTION_FILE,
            "study_bank_title": QUESTION_FILE,
            "study_bank_subject": "General Studies",
            "study_bank_source": "Unknown",
            "study_bank_chapter": "Unknown",
        }

def normalize_choices(item: Dict[str, Any], answer: str) -> List[str]:
    # New standardized schema uses "distractors".
    raw_choices = item.get("distractors", [])

    # Backward compatibility with older banks that used "choices".
    if not isinstance(raw_choices, list) or not raw_choices:
        raw_choices = item.get("choices", [])

    if not isinstance(raw_choices, list):
        raw_choices = []

    cleaned = [
        str(choice).strip()
        for choice in raw_choices
        if str(choice).strip()
    ]

    # The correct definition/answer must appear exactly once.
    cleaned = [choice for choice in cleaned if choice != answer]
    if answer:
        cleaned.append(answer)

    while len(cleaned) < 4:
        cleaned.append(f"Option {len(cleaned) + 1}")

    cleaned = cleaned[:4]
    random.shuffle(cleaned)
    return cleaned

def convert_bank_to_questions(bank) -> List[StudyQuestion]:
    questions: List[StudyQuestion] = []

    for item in bank or []:
        if not isinstance(item, dict):
            continue

        term = str(item.get("term", "")).strip()

        # New standardized schema:
        #   term       -> prompt
        #   definition -> correct answer
        # Older schema remains supported through the fallback fields.
        answer = str(
            item.get("definition")
            or item.get("answer")
            or ""
        ).strip()

        prompt = str(
            item.get("question")
            or item.get("prompt")
            or term
            or ""
        ).strip()

        if not answer or not prompt:
            continue

        hint = str(item.get("hint", "")).strip()
        explanation = str(
            item.get("explanation")
            or hint
            or item.get("definition", "")
        ).strip()

        questions.append(
            StudyQuestion(
                id=str(item.get("id", f"q{len(questions)+1:03d}")),
                topic=str(item.get("topic", "General")),
                term=term,
                question=prompt,
                answer=answer,
                definition=str(item.get("definition", answer)),
                choices=normalize_choices(item, answer),
                explanation=explanation,
                difficulty=str(item.get("difficulty", "medium")).lower(),
            )
        )

    return questions

def load_bank(file_name: str = QUESTION_FILE) -> List[StudyQuestion]:
    try:
        path = get_study_bank_path(file_name)
    except Exception:
        path = os.path.join(os.path.dirname(__file__), file_name)
    if not os.path.exists(path):
        print(f"Study bank not found: {path}")
        return []
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError) as exc:
        print(f"Could not load study bank: {exc}")
        return []
    if not isinstance(data, dict):
        return []

    raw_items = data.get("vocabulary_bank", [])

    # Backward compatibility with older study banks.
    if not isinstance(raw_items, list) or not raw_items:
        raw_items = data.get("questions", [])

    return convert_bank_to_questions(raw_items)

def story_intro() -> None:
    clear_screen()
    print("=" * 60)
    print("          JACK AND THE BEANSTALK: STUDY CLIMB")
    print("=" * 60)
    lines = [
        "Jack discovers magical seeds that grow with knowledge.",
        "Each correct answer helps him climb higher into the clouds.",
        "Every mistake becomes a study note for the next attempt.",
        "Reach the castle to earn learning resources for the larger RPG world.",
    ]
    for line in lines:
        print(line)
        time.sleep(0.5)
    pause()

def get_fall_event(height: int) -> str:
    low = ["A gust of wind knocks Jack to a lower leaf.", "Jack slips on a wet leaf."]
    mid = ["A branch snaps under Jack's foot.", "A cloud shakes the beanstalk."]
    high = ["Lightning flashes and Jack barely holds on.", "Ancient bones fall from above."]
    if height <= 5:
        return random.choice(low)
    if height <= 12:
        return random.choice(mid)
    return random.choice(high)

def narrative_trigger(height: int) -> None:
    if height <= 5:
        print("\nJack is still in the village garden. The villagers cheer him on.")
    elif height <= 10:
        print("\nJack ascends through the clouds. Strange fruits fall from above.")
    elif height <= 15:
        print("\nThe storm layer begins. The castle appears in the distance.")
    else:
        print("\nThe castle towers are close. Jack prepares for the final climb.")

def get_prompt(item: StudyQuestion) -> str:
    # For vocabulary-bank items, turn the term into an actual study question.
    if item.term:
        return f"Which of the following best describes {item.term}?"

    return item.question

def safe_accuracy(correct: int, attempted: int) -> float:
    return round((correct / attempted) * 100, 2) if attempted else 0.0

def save_standard_progress(player: str, stats: Dict[str, Any]) -> None:
    metadata = get_study_bank_metadata()
    progress = {
        "schema_version": "2.0",
        "player_name": player,
        "game_key": GAME_KEY,
        "game_name": GAME_NAME,
        **metadata,
        "questions_attempted": stats["attempted"],
        "correct": stats["correct"],
        "incorrect": stats["incorrect"],
        "accuracy_percent": safe_accuracy(stats["correct"], stats["attempted"]),
        "primary_topic": stats.get("last_topic", "General"),
        "topics_seen": sorted(stats.get("topics_seen", [])),
        "resource_earned": RESOURCE_NAME,
        "resource_amount_earned_this_run": stats.get("resources_earned", 0),
        "resource_total": get_jack_bean_count(),
        "rpg_unlock_points": stats.get("resources_earned", 0) * 10,
        "rpg_unlock_tags": ["sky", "climb", "beanstalk", "castle"],
        "game_specific": {
            "height": stats["height"],
            "win_height": WIN_HEIGHT,
            "reached_castle": stats["height"] >= WIN_HEIGHT,
            "highest_height": stats.get("highest_height", stats["height"]),
            "streak": stats.get("streak", 0),
        },
        "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    try:
        record_game_progress(GAME_KEY, progress)
    except Exception as exc:
        print(f"\nProgress save failed: {exc}")

def ask_question(item: StudyQuestion, player: str, stats: Dict[str, Any]) -> None:
    print("\n" + "=" * 50)
    print(f"{player} is climbing the beanstalk...")
    print("=" * 50)
    print(f"\nTopic: {item.topic}")
    print(f"Question: {get_prompt(item)}\n")
    for i, choice in enumerate(item.choices[:4]):
        print(f"{chr(65 + i)}. {choice}")
    answer = input("\nChoose A, B, C, or D: ").strip().upper()
    selected = ""
    if answer in ["A", "B", "C", "D"]:
        selected = item.choices[ord(answer) - 65]
    is_correct = selected == item.answer
    stats["attempted"] += 1
    stats["topics_seen"].add(item.topic)
    stats["last_topic"] = item.topic
    if is_correct:
        stats["correct"] += 1
        stats["height"] += 1
        stats["highest_height"] = max(stats["highest_height"], stats["height"])
        stats["streak"] += 1
        print(f"\nCorrect! {player} climbs higher into the clouds!")
        if stats["streak"] % RESOURCE_EVERY_CORRECT == 0:
            try:
                total = award_jack_bean()
                stats["resources_earned"] += 1
                print(f"Reward earned: {RESOURCE_NAME}! Total {RESOURCE_NAME}s: {total}")
            except Exception as exc:
                print(f"Reward save failed: {exc}")
    else:
        stats["incorrect"] += 1
        stats["streak"] = 0
        print(f"\nWrong! {get_fall_event(stats['height'])}")
        stats["height"] = max(0, stats["height"] - 1)
        print(f"Correct answer: {item.answer}")
    if record_answer:
        try:
            record_answer(username=player, game_name=GAME_NAME, topic=item.topic, is_correct=is_correct)
        except Exception as exc:
            print(f"Analytics answer record failed: {exc}")
    detail = item.definition or item.explanation
    if detail:
        print(f"\nStudy note: {detail}")
    print(f"Current Height: {stats['height']}/{WIN_HEIGHT}")
    save_standard_progress(player, stats)

def play_jack_game(bank=None, current_user=None) -> None:
    player = current_user or get_user_name()
    story_intro()
    questions = convert_bank_to_questions(bank) if bank is not None else load_bank()
    if not questions:
        print("No study questions found.")
        pause()
        return
    try:
        add_favorite_game(GAME_KEY)
    except Exception:
        pass
    if start_game_session:
        try:
            start_game_session(player, GAME_NAME)
        except Exception as exc:
            print(f"Analytics session could not start: {exc}")
    stats = {
        "height": 0,
        "highest_height": 0,
        "attempted": 0,
        "correct": 0,
        "incorrect": 0,
        "resources_earned": 0,
        "streak": 0,
        "topics_seen": set(),
        "last_topic": "General",
    }
    # Shuffle the full study bank once per cycle so every question is seen
    # before any question repeats.
    question_deck = questions[:]
    random.shuffle(question_deck)
    last_question_id = None

    while stats["height"] < WIN_HEIGHT:
        clear_screen()
        narrative_trigger(stats["height"])

        if not question_deck:
            question_deck = questions[:]
            random.shuffle(question_deck)

            # Avoid showing the same question twice in a row across reshuffles.
            if (
                last_question_id is not None
                and len(question_deck) > 1
                and question_deck[-1].id == last_question_id
            ):
                question_deck[-1], question_deck[-2] = (
                    question_deck[-2],
                    question_deck[-1],
                )

        current_question = question_deck.pop()
        last_question_id = current_question.id
        ask_question(current_question, player, stats)

        if stats["height"] >= WIN_HEIGHT:
            print("\nJack has reached the castle! The RPG world gains new sky-path energy.")
            break

        choice = input("\nContinue climbing? (y/n): ").strip().lower()
        if choice != "y":
            print("\nJack safely pauses the climb. Progress has been saved to your profile.")
            break
    save_standard_progress(player, stats)
    pause()

def main() -> None:
    play_jack_game()

if __name__ == "__main__":
    main()
