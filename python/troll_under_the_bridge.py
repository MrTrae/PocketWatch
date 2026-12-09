# Finalized Phase 2 game module
# Standardized profile progress format for RPG resource unlocks.
import json
import os
import random
import sys
import termios
import time
import tty
from typing import Dict, Any, List, Optional

try:
    from user import (
        record_game_progress,
        add_resource,
        get_resource_count,
        get_user_name,
        get_study_bank_path,
        add_favorite_game,
    )
except ImportError:
    record_game_progress = None
    add_resource = None
    get_resource_count = None
    get_user_name = None
    get_study_bank_path = None
    add_favorite_game = None

try:
    from analytics import start_game_session, record_answer, ensure_analytics_exists, load_profile, save_profile
except ImportError:
    start_game_session = None
    record_answer = None
    ensure_analytics_exists = None
    load_profile = None
    save_profile = None

GAME_KEY = "troll_under_the_bridge"
GAME_NAME = "Troll Under the Bridge"
QUESTION_FILE = "study_bank.json"
MAX_DAMAGE = 7
RESOURCE_NAME = "Chiseled Stone"

DIFFICULTY_REVEAL = {
    "easy": 0.45,
    "medium": 0.40,
    "hard": 0.25,
}

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    input("\nPress Enter to continue...")

def get_key():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        key = sys.stdin.read(1)
        if key == "\x1b":
            key += sys.stdin.read(2)
        return key
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

def get_study_bank_metadata() -> Dict[str, str]:
    try:
        path = get_study_bank_path() if get_study_bank_path else QUESTION_FILE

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

def choose_difficulty():
    while True:
        clear_screen()
        print("=" * 60)
        print("        TROLL UNDER THE BRIDGE SETUP")
        print("=" * 60)
        print("1. Easy   - More letters revealed")
        print("2. Medium - Balanced challenge")
        print("3. Hard   - Fewer letters revealed")
        print("4. Mixed  - Random difficulty")
        print("5. Return to main menu")
        choice = input("\nSelect an option: ").strip()
        if choice == "1": return "easy"
        if choice == "2": return "medium"
        if choice == "3": return "hard"
        if choice == "4": return "mixed"
        if choice == "5": return "quit"
        print("\nInvalid selection.")
        pause()

def get_value(item, key, default=""):
    return item.get(key, default) if isinstance(item, dict) else getattr(item, key, default)

def normalize_question(item):
    if item is None:
        return None

    # Standardized vocabulary_bank schema:
    #   term       -> hidden bridge word
    #   definition -> clue
    # Older question-bank fields remain supported as fallbacks.
    answer = str(
        get_value(item, "term")
        or get_value(item, "answer")
        or ""
    ).strip().upper()

    # Ansible configuration section names may be written with surrounding
    # square brackets, such as [defaults]. Keep those brackets in the study
    # guide, but do not make the brackets part of Troll's hidden bridge word.
    if len(answer) >= 2 and answer.startswith("[") and answer.endswith("]"):
        answer = answer[1:-1].strip()

    clue = str(
        get_value(item, "definition")
        or get_value(item, "hint")
        or get_value(item, "question")
        or get_value(item, "prompt")
        or get_value(item, "explanation")
        or ""
    ).strip()

    difficulty = str(get_value(item, "difficulty", "medium")).lower()

    if difficulty not in DIFFICULTY_REVEAL:
        difficulty = "medium"

    if not answer or not clue:
        return None

    return {
        "id": str(get_value(item, "id", "")),
        "topic": str(get_value(item, "topic", "General")),
        "answer": answer,
        "clue": clue,
        "difficulty": difficulty,
    }

def get_starting_revealed_letters(answer, reveal_percent):
    unique_letters = sorted(set(char for char in answer if char.isalpha()))
    if not unique_letters:
        return set()
    reveal_count = max(1, int(len(unique_letters) * reveal_percent))
    return set(random.sample(unique_letters, min(reveal_count, len(unique_letters))))

def build_display(answer, guessed_letters, selected_index=None):
    """Render the word consistently without placing brackets around the cursor."""
    display = []
    for char in answer:
        if char == " ":
            display.append("   ")
        elif not char.isalpha():
            display.append(char)
        elif char in guessed_letters:
            display.append(char)
        else:
            display.append("_")
    return " ".join(display)

def render_bridge_meter(damage):
    return f"[{'#' * (MAX_DAMAGE - damage)}{'-' * damage}]"

def render_game(player_name, question, guessed_letters, wrong_letters, selected_index, damage, game_difficulty=None, stone_eligible=True):
    clear_screen()
    print("=" * 75)
    print("                TROLL UNDER THE BRIDGE")
    print("               Word Repair Edition")
    print("=" * 75)
    print(f"Player         : {player_name}")
    print(f"Topic          : {question['topic']}")
    shown_difficulty = (game_difficulty or question["difficulty"]).upper()
    print(f"Game Difficulty: {shown_difficulty}")
    print(f"Study Difficulty: {question['difficulty'].upper()}")
    print(f"Stone Eligible : {'YES' if stone_eligible else 'NO'}")
    print(f"Bridge Damage  : {damage}/{MAX_DAMAGE} {render_bridge_meter(damage)}")
    print(f"Wrong Letters  : {' '.join(wrong_letters) if wrong_letters else 'None'}")
    print("-" * 75)
    print("\nClue:")
    print(question["clue"])
    print("\nBridge Word:")
    print(build_display(question["answer"], guessed_letters, selected_index))
    print("\nControls: ← / → Move | Letter Guess | Q Quit")
    print("=" * 75)

def word_complete(answer, guessed_letters):
    return all(not char.isalpha() or char in guessed_letters for char in answer)

def choose_next_letter_index(answer, guessed_letters, current_index, direction):
    index = current_index
    while True:
        index += direction
        if index < 0: index = len(answer) - 1
        elif index >= len(answer): index = 0
        if answer[index].isalpha() and answer[index] not in guessed_letters:
            return index
        if index == current_index:
            return current_index

def get_first_hidden_letter_index(answer, guessed_letters):
    for index, char in enumerate(answer):
        if char.isalpha() and char not in guessed_letters:
            return index
    return 0

def get_next_required_letter(answer, guessed_letters):
    """Return the leftmost answer letter that has not yet been revealed."""
    for char in answer:
        if char.isalpha() and char not in guessed_letters:
            return char
    return None

def save_standard_progress(player_name: str, run_stats: Dict[str, Any]) -> None:
    if not record_game_progress:
        return
    total_attempted = run_stats.get("questions_attempted", 0)
    correct = run_stats.get("correct", 0)
    accuracy = round((correct / total_attempted) * 100, 2) if total_attempted else 0.0
    resource_total = get_resource_count(RESOURCE_NAME) if get_resource_count else 0
    progress = {
        "schema_version": "2.0",
        "player_name": player_name,
        "game_key": GAME_KEY,
        "game_name": GAME_NAME,
        **get_study_bank_metadata(),
        "questions_attempted": total_attempted,
        "correct": correct,
        "incorrect": run_stats.get("incorrect", 0),
        "accuracy_percent": accuracy,
        "primary_topic": run_stats.get("last_topic", "General"),
        "topics_seen": sorted(run_stats.get("topics_seen", [])),
        "resource_earned": RESOURCE_NAME,
        "resource_amount_earned_this_run": run_stats.get("resources_earned", 0),
        "resource_total": resource_total,
        "rpg_unlock_points": run_stats.get("resources_earned", 0) * 10,
        "rpg_unlock_tags": ["stone", "bridge", "dungeon", "repair"],
        "game_specific": {
            "selected_difficulty": run_stats.get("selected_difficulty", "mixed"),
            "last_question_difficulty": run_stats.get("last_question_difficulty", "medium"),
            "last_damage_taken": run_stats.get("last_damage_taken", 0),
            "last_wrong_letters": run_stats.get("last_wrong_letters", []),
            "bridges_repaired": run_stats.get("bridges_repaired", 0),
            "bridges_collapsed": run_stats.get("bridges_collapsed", 0),
        },
        "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    try:
        record_game_progress(GAME_KEY, progress)
    except Exception as exc:
        print(f"\nProgress save failed: {exc}")

def play_round(question, player_name, game_difficulty=None):
    round_difficulty = game_difficulty or question["difficulty"]
    if round_difficulty == "mixed":
        round_difficulty = random.choice(["easy", "medium", "hard"])

    reveal_percent = DIFFICULTY_REVEAL.get(round_difficulty, 0.40)
    guessed_letters = get_starting_revealed_letters(question["answer"], reveal_percent)
    wrong_letters: List[str] = []
    damage = 0
    selected_index = get_first_hidden_letter_index(question["answer"], guessed_letters)

    # Starting revealed letters are neutral. Chiseled Stone eligibility is based
    # only on the player's NEW correct guesses being made from left to right.
    stone_eligible = True

    while damage < MAX_DAMAGE:
        render_game(
            player_name,
            question,
            guessed_letters,
            wrong_letters,
            selected_index,
            damage,
            round_difficulty,
            stone_eligible,
        )

        if word_complete(question["answer"], guessed_letters):
            print("\nBridge repaired successfully!")
            print(f"Correct Answer: {question['answer']}")

            stone_awarded = False
            if stone_eligible and add_resource:
                try:
                    total = add_resource(RESOURCE_NAME, 1)
                    stone_awarded = True
                    print(f"\nReward Earned: {RESOURCE_NAME}")
                    print("All new correct letters were guessed in chronological order.")
                    print(f"Total {RESOURCE_NAME}s: {total}")
                except Exception as exc:
                    print(f"\nReward could not be saved: {exc}")
            elif not stone_eligible:
                print(
                    f"\nBridge repaired, but no {RESOURCE_NAME} was earned "
                    "because a new answer letter was guessed out of chronological order."
                )

            if record_answer:
                try:
                    record_answer(
                        username=player_name,
                        game_name=GAME_NAME,
                        topic=question["topic"],
                        is_correct=True,
                    )
                except Exception as exc:
                    print(f"\nAnalytics answer record failed: {exc}")

            return True, damage, wrong_letters, stone_awarded

        key = get_key()

        if key.lower() == "q":
            print("\nYou leave the bridge unfinished.")
            return False, damage, wrong_letters, False

        if key == "\x1b[D":
            selected_index = choose_next_letter_index(
                question["answer"], guessed_letters, selected_index, -1
            )
        elif key == "\x1b[C":
            selected_index = choose_next_letter_index(
                question["answer"], guessed_letters, selected_index, 1
            )
        elif key.isalpha() and len(key) == 1:
            letter = key.upper()

            # Guessing an already shown/revealed letter is neutral:
            # no damage and no loss of Chiseled Stone eligibility.
            if letter in guessed_letters:
                continue

            if letter in wrong_letters:
                continue

            if letter in question["answer"]:
                required_letter = get_next_required_letter(
                    question["answer"], guessed_letters
                )

                # A correct letter that skips ahead breaks chronological eligibility.
                if required_letter is not None and letter != required_letter:
                    stone_eligible = False

                # Guessing a letter reveals every occurrence of that letter.
                guessed_letters.add(letter)
                selected_index = get_first_hidden_letter_index(
                    question["answer"], guessed_letters
                )
            else:
                # Wrong letters damage the bridge, but they do not alter the
                # chronological sequence of the actual answer letters.
                wrong_letters.append(letter)
                damage += 1

    render_game(
        player_name,
        question,
        guessed_letters,
        wrong_letters,
        selected_index,
        damage,
        round_difficulty,
        stone_eligible,
    )
    print("\nThe bridge has collapsed!")
    print(f"Correct Answer: {question['answer']}")

    if record_answer:
        try:
            record_answer(
                username=player_name,
                game_name=GAME_NAME,
                topic=question["topic"],
                is_correct=False,
            )
        except Exception as exc:
            print(f"\nAnalytics answer record failed: {exc}")

    return False, damage, wrong_letters, False

def filter_questions_by_difficulty(questions, selected_difficulty):
    """All study items remain available; selected difficulty controls game mechanics."""
    return questions[:]

def run_bridge_round(player_name, selected_difficulty, available_questions, run_stats):
    question = random.choice(available_questions)
    success, damage, wrong_letters, stone_awarded = play_round(
        question,
        player_name,
        selected_difficulty,
    )
    run_stats["questions_attempted"] += 1
    run_stats["topics_seen"].add(question["topic"])
    run_stats["last_topic"] = question["topic"]
    run_stats["selected_difficulty"] = selected_difficulty
    run_stats["last_question_difficulty"] = question["difficulty"]
    run_stats["last_damage_taken"] = damage
    run_stats["last_wrong_letters"] = wrong_letters

    if success:
        run_stats["correct"] += 1
        run_stats["bridges_repaired"] += 1
        if stone_awarded:
            run_stats["resources_earned"] += 1
    else:
        run_stats["incorrect"] += 1
        run_stats["bridges_collapsed"] += 1

    save_standard_progress(player_name, run_stats)

def play_bridge_builder(bank=None, player_name="Player"):
    if not player_name or player_name == "Player":
        try:
            player_name = get_user_name() if get_user_name else "Player"
        except Exception:
            player_name = "Player"
    all_questions = []
    for item in bank or []:
        question = normalize_question(item)
        if question:
            all_questions.append(question)
    if not all_questions:
        print("No valid bridge-builder questions available.")
        pause()
        return
    if add_favorite_game:
        try:
            add_favorite_game(GAME_KEY)
        except Exception:
            pass
    if start_game_session:
        try:
            start_game_session(player_name, GAME_NAME)
        except Exception as exc:
            print(f"Analytics session could not start: {exc}")
    run_stats = {
        "questions_attempted": 0,
        "correct": 0,
        "incorrect": 0,
        "resources_earned": 0,
        "topics_seen": set(),
        "last_topic": "General",
        "selected_difficulty": "mixed",
        "last_question_difficulty": "medium",
        "last_damage_taken": 0,
        "last_wrong_letters": [],
        "bridges_repaired": 0,
        "bridges_collapsed": 0,
    }
    while True:
        selected_difficulty = choose_difficulty()
        if selected_difficulty == "quit":
            save_standard_progress(player_name, run_stats)
            print("\nReturning to main menu.")
            return
        available_questions = filter_questions_by_difficulty(
            all_questions, selected_difficulty
        )

        # Keep playing the selected difficulty for as many rounds as the player wants.
        while True:
            run_bridge_round(
                player_name,
                selected_difficulty,
                available_questions,
                run_stats,
            )

            print("\nWould you like to repair another bridge?")
            print("1. Play same difficulty again")
            print("2. Choose new difficulty")
            print("3. Return to main menu")

            next_choice = input("\nSelect an option: ").strip()

            if next_choice == "1":
                continue
            elif next_choice == "2":
                break
            elif next_choice == "3":
                save_standard_progress(player_name, run_stats)
                print("\nReturning to main menu.")
                return
            else:
                print("\nInvalid selection. Please choose 1-3.")
                pause()

def main():
    print("Launch this game through main_platform.py.")

if __name__ == "__main__":
    main()
