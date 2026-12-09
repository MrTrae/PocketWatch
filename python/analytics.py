"""
analytics.py

Tracks player learning statistics across all games.
This file can be imported by game files and main_platform.py.

Purpose:
- Record correct and incorrect answers
- Track accuracy
- Track topic performance
- Track game sessions
- Display user analytics from a menu option
"""

import json
import os
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROFILES_DIR = os.path.join(BASE_DIR, "profiles")


def get_profile_path(username):
    username = username.upper()
    return os.path.join(PROFILES_DIR, f"{username}.json")


def load_profile(username):
    profile_path = get_profile_path(username)

    if not os.path.exists(profile_path):
        print(f"No profile found for {username}.")
        return None

    with open(profile_path, "r") as file:
        return json.load(file)


def save_profile(username, profile_data):
    profile_path = get_profile_path(username)

    with open(profile_path, "w") as file:
        json.dump(profile_data, file, indent=4)


def ensure_analytics_exists(profile_data):
    if "analytics" not in profile_data:
        profile_data["analytics"] = {
            "total_questions_attempted": 0,
            "total_correct": 0,
            "total_incorrect": 0,
            "accuracy_percent": 0,
            "games_played": {},
            "topics": {},
            "sessions": [],
            "last_updated": None
        }

    return profile_data


def start_game_session(username, game_name):
    profile_data = load_profile(username)

    if profile_data is None:
        return

    profile_data = ensure_analytics_exists(profile_data)

    session = {
        "game_name": game_name,
        "start_time": datetime.now().isoformat(timespec="seconds")
    }

    profile_data["analytics"]["sessions"].append(session)

    if game_name not in profile_data["analytics"]["games_played"]:
        profile_data["analytics"]["games_played"][game_name] = {
            "sessions_played": 0,
            "questions_attempted": 0,
            "correct": 0,
            "incorrect": 0,
            "accuracy_percent": 0
        }

    profile_data["analytics"]["games_played"][game_name]["sessions_played"] += 1
    profile_data["analytics"]["last_updated"] = datetime.now().isoformat(timespec="seconds")

    save_profile(username, profile_data)


def record_answer(username, game_name, topic, is_correct):
    profile_data = load_profile(username)

    if profile_data is None:
        return

    profile_data = ensure_analytics_exists(profile_data)

    analytics = profile_data["analytics"]

    analytics["total_questions_attempted"] += 1

    if is_correct:
        analytics["total_correct"] += 1
    else:
        analytics["total_incorrect"] += 1

    if analytics["total_questions_attempted"] > 0:
        analytics["accuracy_percent"] = round(
            (analytics["total_correct"] / analytics["total_questions_attempted"]) * 100, 2
        )

    if game_name not in analytics["games_played"]:
        analytics["games_played"][game_name] = {
            "sessions_played": 0,
            "questions_attempted": 0,
            "correct": 0,
            "incorrect": 0,
            "accuracy_percent": 0
        }

    game_stats = analytics["games_played"][game_name]
    game_stats["questions_attempted"] += 1

    if is_correct:
        game_stats["correct"] += 1
    else:
        game_stats["incorrect"] += 1

    game_stats["accuracy_percent"] = round(
        (game_stats["correct"] / game_stats["questions_attempted"]) * 100, 2
    )

    if topic not in analytics["topics"]:
        analytics["topics"][topic] = {
            "questions_attempted": 0,
            "correct": 0,
            "incorrect": 0,
            "accuracy_percent": 0,
            "mastery_level": "Not Started"
        }

    topic_stats = analytics["topics"][topic]
    topic_stats["questions_attempted"] += 1

    if is_correct:
        topic_stats["correct"] += 1
    else:
        topic_stats["incorrect"] += 1

    topic_stats["accuracy_percent"] = round(
        (topic_stats["correct"] / topic_stats["questions_attempted"]) * 100, 2
    )

    topic_stats["mastery_level"] = calculate_mastery_level(topic_stats["accuracy_percent"])

    analytics["last_updated"] = datetime.now().isoformat(timespec="seconds")

    save_profile(username, profile_data)


def calculate_mastery_level(accuracy):
    if accuracy >= 90:
        return "Mastered"
    elif accuracy >= 75:
        return "Strong"
    elif accuracy >= 60:
        return "Developing"
    elif accuracy >= 1:
        return "Needs Review"
    else:
        return "Not Started"


def display_user_analytics(username):
    profile_data = load_profile(username)

    if profile_data is None:
        return

    profile_data = ensure_analytics_exists(profile_data)
    analytics = profile_data["analytics"]

    print("\n========== PLAYER ANALYTICS ==========")
    print(f"Player: {username.upper()}")
    print(f"Total Questions Attempted: {analytics['total_questions_attempted']}")
    print(f"Total Correct: {analytics['total_correct']}")
    print(f"Total Incorrect: {analytics['total_incorrect']}")
    print(f"Overall Accuracy: {analytics['accuracy_percent']}%")
    print(f"Last Updated: {analytics['last_updated']}")
    print("======================================")

    print("\n--- Game Performance ---")
    if analytics["games_played"]:
        for game, stats in analytics["games_played"].items():
            print(f"\nGame: {game}")
            print(f"Sessions Played: {stats['sessions_played']}")
            print(f"Questions Attempted: {stats['questions_attempted']}")
            print(f"Correct: {stats['correct']}")
            print(f"Incorrect: {stats['incorrect']}")
            print(f"Accuracy: {stats['accuracy_percent']}%")
    else:
        print("No game data recorded yet.")

    print("\n--- Topic Performance ---")
    if analytics["topics"]:
        for topic, stats in analytics["topics"].items():
            print(f"\nTopic: {topic}")
            print(f"Questions Attempted: {stats['questions_attempted']}")
            print(f"Correct: {stats['correct']}")
            print(f"Incorrect: {stats['incorrect']}")
            print(f"Accuracy: {stats['accuracy_percent']}%")
            print(f"Mastery Level: {stats['mastery_level']}")
    else:
        print("No topic data recorded yet.")

    print("\n======================================\n")


def analytics_menu(username):
    while True:
        print("\n===== ANALYTICS MENU =====")
        print("1. View My Stats")
        print("2. Back")

        choice = input("Select an option: ")

        if choice == "1":
            display_user_analytics(username)
        elif choice == "2":
            break
        else:
            print("Invalid option. Please try again.")