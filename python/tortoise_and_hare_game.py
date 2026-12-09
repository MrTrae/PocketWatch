
from __future__ import annotations

import json
import os
import random
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from user import (
    add_favorite_game,
    award_rabbits_foot,
    get_rabbits_foot_count,
    get_user_name,
    get_study_bank_path,
    record_game_progress,
)

try:
    from user import update_personal_best
except ImportError:
    update_personal_best = None

try:
    from analytics import start_game_session, record_answer
except ImportError:
    start_game_session = None
    record_answer = None

QUESTION_FILE = "study_bank.json"
GAME_KEY = "tortoise_and_hare"
GAME_NAME = "Tortoise and the Hare"
TRACK_LENGTH = 50
VALID_MINUTES = [1, 3, 5, 10]
HARE_REST_PERCENT = 0.20
HARE_REST_START_PERCENT = 0.40


@dataclass
class Question:
    id: str
    topic: str
    term: str
    prompt: str
    choices: List[str]
    answer: str
    explanation: str
    difficulty: str = "easy"


CORRECT_EVENTS = [
    "The tortoise takes a steady step forward.",
    "You keep your rhythm and gain ground.",
    "Your focus pushes the tortoise ahead.",
]

INCORRECT_EVENTS = [
    "The tortoise pauses to study the trail.",
    "The path gets tricky, but the lesson is still useful.",
    "You lose momentum, but the explanation helps you recover.",
]

HARE_CORRECT_DIALOGUE = [
    "Harris says: You're giving me a real challenge!",
    "Harris says: That was quick thinking!",
    "Harris says: You're learning faster than I expected!",
]

HARE_INCORRECT_DIALOGUE = [
    "Harris says: Stay focused, you can still catch up!",
    "Harris says: That one was tricky, but now you know it.",
    "Harris says: Slow and steady still has a chance.",
]


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def pause() -> None:
    input("\nPress Enter to continue...")


def calculate_accuracy(correct: int, total: int) -> float:
    if total <= 0:
        return 0.0
    return round((correct / total) * 100, 2)


def get_active_study_bank_label() -> str:
    """Return the active study bank path/label currently attached to the player profile."""
    try:
        return get_study_bank_path()
    except Exception:
        return QUESTION_FILE


def calculate_rpg_unlock_points(correct: int, resource_amount: int, race_completed: bool) -> int:
    """Shared RPG progression value for future dungeon/item/interaction unlocks."""
    base_points = correct * 10
    resource_bonus = resource_amount * 25
    completion_bonus = 50 if race_completed else 0
    return base_points + resource_bonus + completion_bonus


def normalize_choices(raw_choices: Any, answer: str) -> List[str]:
    choices = raw_choices if isinstance(raw_choices, list) else []
    cleaned_choices = [str(choice).strip() for choice in choices if str(choice).strip()]

    if answer and answer not in cleaned_choices:
        cleaned_choices.append(answer)

    while len(cleaned_choices) < 4:
        cleaned_choices.append(f"Option {len(cleaned_choices) + 1}")

    cleaned_choices = cleaned_choices[:4]
    random.shuffle(cleaned_choices)
    return cleaned_choices


def dict_to_question(item: Dict[str, Any]) -> Optional[Question]:
    if not isinstance(item, dict):
        return None

    term = str(item.get("term", "")).strip()

    # Standardized vocabulary_bank schema:
    #   term        -> prompt
    #   definition  -> correct answer
    #   distractors -> wrong choices
    # Older fields are still supported as fallbacks.
    answer = str(
        item.get("definition")
        or item.get("answer")
        or ""
    ).strip()

    if item.get("question") or item.get("prompt"):
        prompt = str(
            item.get("question")
            or item.get("prompt")
            or ""
        ).strip()
    elif term:
        prompt = f"Which of the following best describes {term}?"
    else:
        prompt = ""

    if not answer or not prompt:
        return None

    raw_choices = item.get("distractors", [])
    if not isinstance(raw_choices, list) or not raw_choices:
        raw_choices = item.get("choices", [])

    explanation = str(
        item.get("explanation")
        or item.get("hint")
        or item.get("definition", "")
    ).strip()

    return Question(
        id=str(item.get("id", f"q{random.randint(1000, 9999)}")),
        topic=str(item.get("topic", "General")),
        term=term,
        prompt=prompt,
        choices=normalize_choices(raw_choices, answer),
        answer=answer,
        explanation=explanation,
        difficulty=str(item.get("difficulty", "easy")).lower(),
    )


def load_study_bank(file_name: str = QUESTION_FILE) -> List[Question]:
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

    return convert_dicts_to_questions(raw_items)


def convert_dicts_to_questions(bank_dicts: List[Dict[str, Any]]) -> List[Question]:
    questions: List[Question] = []

    for item in bank_dicts:
        question = dict_to_question(item)
        if question is not None:
            questions.append(question)

    return questions


def normalize_bank(bank: Optional[List[Any]]) -> List[Question]:
    if not bank:
        return load_study_bank()

    if all(isinstance(item, Question) for item in bank):
        return list(bank)

    return convert_dicts_to_questions([item for item in bank if isinstance(item, dict)])


def get_quiz_length() -> int:
    while True:
        clear_screen()
        print("=" * 68)
        print("              TORTOISE AND THE HARE: SETUP")
        print("=" * 68)
        print("Choose how long you want this study race to last.")
        print("Harris the Hare is fast, but he rests during the race.")
        print()

        for index, minutes in enumerate(VALID_MINUTES, start=1):
            print(f"{index}. {minutes} minute(s)")

        choice = input("\nEnter choice (1-4): ").strip()
        if choice in ["1", "2", "3", "4"]:
            return VALID_MINUTES[int(choice) - 1]

        print("\nInvalid selection. Please choose 1-4.")
        pause()


class QuizRace:
    def __init__(self, questions: List[Question], total_minutes: int, player_name: str):
        self.questions = questions
        self.player_name = player_name
        self.total_minutes = total_minutes
        self.total_seconds = total_minutes * 60
        self.sleep_seconds = max(10, int(self.total_seconds * HARE_REST_PERCENT))
        self.sleep_start = int(self.total_seconds * HARE_REST_START_PERCENT)
        self.sleep_end = min(self.total_seconds, self.sleep_start + self.sleep_seconds)
        self.start_time = 0.0
        self.finish_time = 0.0
        self.asked_ids: List[str] = []
        self.correct_answers = 0
        self.total_answers = 0
        self.tortoise_position = 0.0
        self.rabbits_foot_earned = 0
        self.bonus_mode = False
        self.player_won_race = False
        self.streak = 0
        self.last_topic = "General"
        self.last_difficulty = "easy"

    def elapsed_time(self) -> float:
        if self.start_time <= 0:
            return 0.0
        return min(time.time() - self.start_time, self.total_seconds)

    def hare_progress(self, elapsed: float) -> float:
        if elapsed <= self.sleep_start:
            moving_time = elapsed
        elif elapsed <= self.sleep_end:
            moving_time = self.sleep_start
        else:
            moving_time = elapsed - self.sleep_seconds

        effective_race_time = max(1.0, self.total_seconds - self.sleep_seconds)
        return max(0.0, min(1.0, moving_time / effective_race_time))

    def tortoise_progress(self) -> float:
        return max(0.0, min(1.0, self.tortoise_position / TRACK_LENGTH))

    def choose_question(self) -> Optional[Question]:
        remaining = [question for question in self.questions if question.id not in self.asked_ids]

        if not remaining:
            self.asked_ids = []
            remaining = self.questions[:]

        return random.choice(remaining) if remaining else None

    def render_track(self) -> None:
        elapsed = self.elapsed_time()
        hare_pos = int(self.hare_progress(elapsed) * TRACK_LENGTH)
        tortoise_pos = int(self.tortoise_progress() * TRACK_LENGTH)

        hare_track = ["-"] * (TRACK_LENGTH + 1)
        tortoise_track = ["-"] * (TRACK_LENGTH + 1)
        hare_track[min(hare_pos, TRACK_LENGTH)] = "H"
        tortoise_track[min(tortoise_pos, TRACK_LENGTH)] = "T"

        remaining_time = max(0, int(self.total_seconds - elapsed))
        minutes = remaining_time // 60
        seconds = remaining_time % 60

        hare_status = "RUNNING"
        if self.sleep_start <= elapsed <= self.sleep_end:
            hare_status = "SLEEPING"
        if self.bonus_mode:
            hare_status = "BONUS MODE"

        print("=" * 68)
        print("              TORTOISE AND THE HARE: QUIZ RACE")
        print("=" * 68)
        print(f"Player       : {self.player_name}")
        print(f"Time Left    : {minutes:02d}:{seconds:02d}")
        print(f"Hare Mode    : {hare_status}")
        print(f"Score        : {self.correct_answers}/{self.total_answers}")
        print(f"Accuracy     : {calculate_accuracy(self.correct_answers, self.total_answers)}%")
        print(f"Rabbit's Feet: {get_rabbits_foot_count()}")
        print("-" * 68)
        print("Finish       : " + " " * TRACK_LENGTH + "🏁")
        print("Hare         : " + "".join(hare_track))
        print("Tortoise     : " + "".join(tortoise_track))
        print("-" * 68)

        if self.bonus_mode:
            print("The Tortoise has finished! Keep answering until Harris crosses the finish line.")
        elif hare_status == "SLEEPING":
            print("Harris is asleep. This is your chance to catch up.")
        else:
            print("Harris is moving fast. Stay steady and answer accurately.")
        print()

    def check_for_bonus_unlock(self) -> None:
        elapsed = self.elapsed_time()
        if not self.bonus_mode and self.tortoise_progress() >= 1.0 and self.hare_progress(elapsed) < 1.0:
            self.bonus_mode = True
            self.player_won_race = True
            print("\nOvertime unlocked! The Tortoise has finished, but Harris is still racing.")
            print("Each correct overtime answer earns 1 Rabbit's Foot. Wrong answers earn 0.")

    def record_learning_answer(self, question: Question, is_correct: bool) -> None:
        if record_answer is None:
            return

        try:
            record_answer(
                username=self.player_name,
                game_name=GAME_NAME,
                topic=question.topic,
                is_correct=is_correct,
            )
        except Exception as exc:
            print(f"\nAnalytics answer record failed: {exc}")

    def build_progress_payload(self) -> Dict[str, Any]:
        elapsed = round(self.elapsed_time(), 2)
        accuracy = calculate_accuracy(self.correct_answers, self.total_answers)
        race_completed = self.tortoise_progress() >= 1.0
        hare_finished = self.hare_progress(self.elapsed_time()) >= 1.0

        rpg_unlock_points = calculate_rpg_unlock_points(
            correct=self.correct_answers,
            resource_amount=self.rabbits_foot_earned,
            race_completed=race_completed,
        )

        return {
            "player_name": self.player_name,
            "game_key": GAME_KEY,
            "game_name": GAME_NAME,
            "study_bank_used": get_active_study_bank_label(),
            "questions_attempted": self.total_answers,
            "correct_answers": self.correct_answers,
            "incorrect_answers": max(0, self.total_answers - self.correct_answers),
            "accuracy_percent": accuracy,
            "last_topic": self.last_topic,
            "last_difficulty": self.last_difficulty,
            "tortoise_position": round(self.tortoise_position, 2),
            "tortoise_progress": round(self.tortoise_progress(), 2),
            "hare_progress": round(self.hare_progress(self.elapsed_time()), 2),
            "race_completed": race_completed,
            "hare_finished": hare_finished,
            "player_won_race": self.player_won_race or (race_completed and not hare_finished),
            "bonus_mode": self.bonus_mode,
            "rabbit_feet_earned_this_run": self.rabbits_foot_earned,
            "rabbit_feet_total": get_rabbits_foot_count(),
            "rpg_resource_earned": "Rabbit's Foot" if self.rabbits_foot_earned else None,
            "rpg_resource_type": "Rabbit's Foot",
            "rpg_resource_amount": self.rabbits_foot_earned,
            "rpg_unlock_points": rpg_unlock_points,
            "rpg_unlock_tags": ["speed_trial", "forest_path", "hare_challenge"],
            "quiz_length_minutes": self.total_minutes,
            "elapsed_seconds": elapsed,
        }

    def save_progress(self) -> None:
        try:
            record_game_progress(GAME_KEY, self.build_progress_payload())
        except Exception as exc:
            print(f"\nProgress save failed: {exc}")

    def update_bests(self) -> None:
        if update_personal_best is None:
            return

        try:
            update_personal_best("tortoise_best_correct", self.correct_answers)
            update_personal_best("tortoise_best_accuracy", calculate_accuracy(self.correct_answers, self.total_answers))
            update_personal_best("tortoise_best_rabbit_feet", self.rabbits_foot_earned)
        except Exception as exc:
            print(f"\nPersonal best update failed: {exc}")

    def award_overtime_reward(self) -> None:
        try:
            new_total = award_rabbits_foot()
            self.rabbits_foot_earned += 1
            print("\nOvertime Reward! Correct answer = +1 Rabbit's Foot.")
            print(f"Total Rabbit's Feet: {new_total}")
        except Exception as exc:
            print(f"\nRabbit's Foot reward failed: {exc}")

    def apply_answer(self, question: Question, chosen_text: Optional[str]) -> None:
        self.total_answers += 1
        self.asked_ids.append(question.id)
        self.last_topic = question.topic
        self.last_difficulty = question.difficulty

        is_correct = chosen_text == question.answer

        if is_correct:
            self.correct_answers += 1
            self.tortoise_position = min(TRACK_LENGTH, self.tortoise_position + 5)
            self.streak += 1
            print("\n" + random.choice(CORRECT_EVENTS))

            if self.streak > 1 and random.random() < 0.5:
                print(random.choice(HARE_CORRECT_DIALOGUE))

            # Rabbit's Feet are only earned after the Tortoise has already
            # crossed the finish line and Harris is still racing.
            if self.bonus_mode:
                self.award_overtime_reward()
        else:
            self.streak = 0
            print("\n" + random.choice(INCORRECT_EVENTS))
            print(f"Correct answer: {question.answer}")

            if self.bonus_mode:
                print("Overtime Reward: +0 Rabbit's Foot.")

            if random.random() < 0.5:
                print(random.choice(HARE_INCORRECT_DIALOGUE))

        if question.explanation:
            print(f"Explanation: {question.explanation}")

        self.record_learning_answer(question, is_correct)
        self.check_for_bonus_unlock()
        self.save_progress()

    def run(self) -> None:
        if not self.questions:
            print("No valid questions were found for this race.")
            pause()
            return

        self.start_time = time.time()
        self.finish_time = self.start_time + self.total_seconds

        try:
            add_favorite_game(GAME_KEY)
        except Exception as exc:
            print(f"Favorite game update failed: {exc}")

        if start_game_session is not None:
            try:
                start_game_session(self.player_name, GAME_NAME)
            except Exception as exc:
                print(f"Analytics session could not start: {exc}")

        while self.elapsed_time() < self.total_seconds and not self.bonus_mode:
            clear_screen()
            self.render_track()

            question = self.choose_question()
            if question is None:
                print("No questions were available in the study bank.")
                break

            print(f"Topic: {question.topic}")
            if question.term:
                print(f"Term : {question.term}")
            print(f"Question: {question.prompt}\n")

            for index, choice in enumerate(question.choices, start=1):
                print(f"{index}. {choice}")

            answer = input("\nChoose 1-4, type the answer, or Q to quit: ").strip()
            if answer.lower() == "q":
                print("\nRace ended early.")
                break

            selected = ""
            if answer.isdigit():
                choice_index = int(answer) - 1
                if 0 <= choice_index < len(question.choices):
                    selected = question.choices[choice_index]
            else:
                selected = answer

            self.apply_answer(question, selected)
            pause()

            if self.tortoise_progress() >= 1.0:
                self.check_for_bonus_unlock()
                if not self.bonus_mode:
                    break

        # Overtime continues after the Tortoise finishes until Harris reaches the finish line.
        while self.bonus_mode and self.hare_progress(self.elapsed_time()) < 1.0:
            clear_screen()
            self.render_track()

            question = self.choose_question()
            if question is None:
                break

            print(f"Overtime Question - Topic: {question.topic}")
            print(f"Question: {question.prompt}\n")
            for index, choice in enumerate(question.choices, start=1):
                print(f"{index}. {choice}")

            answer = input("\nChoose 1-4, type the answer, or Q to quit: ").strip()
            if answer.lower() == "q":
                break

            selected = ""
            if answer.isdigit():
                choice_index = int(answer) - 1
                if 0 <= choice_index < len(question.choices):
                    selected = question.choices[choice_index]
            else:
                selected = answer

            self.apply_answer(question, selected)

            if self.hare_progress(self.elapsed_time()) >= 1.0:
                print("\nHarris has crossed the finish line. The race is complete.")
                pause()
                break

            pause()

        self.player_won_race = self.player_won_race or self.tortoise_progress() >= 1.0
        self.save_progress()
        self.update_bests()
        self.show_final_summary()

    def show_final_summary(self) -> None:
        clear_screen()
        print("=" * 68)
        print("              TORTOISE AND THE HARE: RESULTS")
        print("=" * 68)

        if self.player_won_race:
            print("The tortoise wins! Your consistency beat Harris the Hare.")
        else:
            print("Harris won this race, but your study progress was still recorded.")

        print()
        print(f"Questions Attempted : {self.total_answers}")
        print(f"Correct Answers     : {self.correct_answers}")
        print(f"Incorrect Answers   : {max(0, self.total_answers - self.correct_answers)}")
        print(f"Accuracy            : {calculate_accuracy(self.correct_answers, self.total_answers)}%")
        print(f"Rabbit's Feet Earned: {self.rabbits_foot_earned}")
        print(f"Rabbit's Feet Total : {get_rabbits_foot_count()}")
        print(f"RPG Unlock Points   : {calculate_rpg_unlock_points(self.correct_answers, self.rabbits_foot_earned, self.player_won_race)}")
        print(f"Study Bank Used     : {get_active_study_bank_label()}")
        print(f"Tortoise Progress   : {round(self.tortoise_progress() * 100, 1)}%")
        print("=" * 68)
        pause()


def play_tortoise_game(bank: Optional[List[Any]] = None, current_user: Optional[str] = None) -> None:
    player_name = current_user or get_user_name() or "PLAYER"
    questions = normalize_bank(bank)

    if not questions:
        print("No valid Tortoise and Hare questions were found.")
        pause()
        return

    total_minutes = get_quiz_length()
    race = QuizRace(questions, total_minutes, player_name)
    race.run()


def main() -> None:
    play_tortoise_game()


if __name__ == "__main__":
    main()
