import json
import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

try:
    from user import (
        select_or_create_profile,
        get_study_bank_path,
        show_profile_summary,
    )
except ImportError as exc:
    print("Unable to import required profile functions from user.py")
    print(f"Details: {exc}")
    sys.exit(1)

try:
    from analytics import analytics_menu
except ImportError:
    analytics_menu = None

try:
    from jack_and_the_beanstalk_game import play_jack_game
except ImportError as exc:
    print(f"Jack and the Beanstalk import failed: {exc}")
    play_jack_game = None

try:
    from tortoise_and_hare_game import play_tortoise_game
except ImportError as exc:
    print(f"Tortoise Game import failed: {exc}")
    play_tortoise_game = None

try:
    from troll_under_the_bridge import play_bridge_builder
except ImportError as exc:
    print(f"Troll Game import failed: {exc}")
    play_bridge_builder = None

try:
    from study_bank_builder import builder_menu
except ImportError:
    builder_menu = None


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nPress Enter to continue...")


def load_bank():
    try:
        path = get_study_bank_path()
    except Exception:
        path = os.path.join(CURRENT_DIR, "study_bank.json")

    if not path:
        path = os.path.join(CURRENT_DIR, "study_bank.json")

    if not os.path.isabs(path):
        path = os.path.join(CURRENT_DIR, path)

    if not os.path.exists(path):
        print(f"Study bank not found: {path}")
        return []

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError) as exc:
        print(f"Could not load study bank: {exc}")
        return []

    if isinstance(data, dict):
        study_items = data.get("vocabulary_bank", [])
        if isinstance(study_items, list):
            return study_items

    return []


def display_active_study_bank():
    try:
        active_path = get_study_bank_path()
    except Exception:
        active_path = "study_bank.json"

    print(f"Active Study Bank: {active_path}")


def show_menu():
    print("\n===== MAIN MENU =====")
    print("1. Jack and the Beanstalk")
    print("2. Tortoise and the Hare")
    print("3. Troll Under the Bridge")
    print("4. Study Bank Builder")
    print("5. Select New User")
    print("6. Profile Summary")
    print("7. View Analytics")
    print("8. Reload Study Bank")
    print("9. Quit")


def launch_game(choice, bank, current_user):
    if choice == "1":
        if play_jack_game is None:
            print("Jack and the Beanstalk game could not be loaded.")
            pause()
            return
        play_jack_game(bank, current_user)

    elif choice == "2":
        if play_tortoise_game is None:
            print("Tortoise and the Hare game could not be loaded.")
            pause()
            return
        play_tortoise_game(bank, current_user)

    elif choice == "3":
        if play_bridge_builder is None:
            print("Troll Under the Bridge game could not be loaded.")
            pause()
            return
        play_bridge_builder(bank, current_user)

    else:
        print("Invalid selection.")
        pause()


def select_user_and_reload_bank():
    current_user = select_or_create_profile()
    clear_screen()
    show_profile_summary()
    pause()
    bank = load_bank()
    return current_user, bank


def main():
    clear_screen()
    print("=" * 60)
    print("       WELCOME TO THE STUDY GAME PLATFORM")
    print("=" * 60)

    current_user, bank = select_user_and_reload_bank()

    if not bank:
        print("\nNo study items were found in the active study bank.")
        print("Use Study Bank Builder to create or activate a valid study guide.")
        pause()

    while True:
        clear_screen()

        print("=" * 60)
        print("              STUDY GAME PLATFORM")
        print("=" * 60)
        print(f"Current User: {current_user}")
        display_active_study_bank()

        show_menu()
        choice = input("\nSelect an option: ").strip()

        if choice in ["1", "2", "3"]:
            if not bank:
                print("\nNo active study bank loaded.")
                print("Please create or activate one in Study Bank Builder.")
                pause()
                continue

            launch_game(choice, bank, current_user)

            while True:
                print("\nWhat would you like to do next?")
                print("1. Return to Main Menu")
                print("2. Select New User")
                print("3. Reload Study Bank")
                print("4. Profile Summary")
                print("5. View Analytics")
                print("6. Quit")

                post_choice = input("\nSelect an option: ").strip()

                if post_choice == "1":
                    bank = load_bank()
                    break

                elif post_choice == "2":
                    current_user, bank = select_user_and_reload_bank()
                    break

                elif post_choice == "3":
                    bank = load_bank()
                    print("\nStudy bank reloaded.")
                    pause()
                    break

                elif post_choice == "4":
                    clear_screen()
                    show_profile_summary()
                    pause()

                elif post_choice == "5":
                    clear_screen()
                    if analytics_menu is None:
                        print("\nAnalytics could not be loaded.")
                        print("Make sure analytics.py exists in the same folder.")
                        pause()
                    else:
                        analytics_menu(current_user)

                elif post_choice == "6":
                    print("\nGoodbye.")
                    return

                else:
                    print("Invalid selection.")

        elif choice == "4":
            if builder_menu is None:
                print("\nStudy Bank Builder could not be loaded.")
                pause()
            else:
                builder_menu()
                bank = load_bank()

        elif choice == "5":
            current_user, bank = select_user_and_reload_bank()

        elif choice == "6":
            clear_screen()
            show_profile_summary()
            pause()

        elif choice == "7":
            clear_screen()
            if analytics_menu is None:
                print("\nAnalytics could not be loaded.")
                print("Make sure analytics.py exists in the same folder.")
                pause()
            else:
                analytics_menu(current_user)

        elif choice == "8":
            bank = load_bank()
            print("\nStudy bank reloaded.")
            pause()

        elif choice == "9":
            print("\nGoodbye.")
            break

        else:
            print("\nInvalid selection. Please try again.")
            pause()


if __name__ == "__main__":
    main()