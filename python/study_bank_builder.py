import json
import os
from datetime import date
from pathlib import Path

try:
    from user import set_study_bank_path, get_user_name
except ImportError:
    set_study_bank_path = None
    get_user_name = None


BASE_DIR = Path(__file__).resolve().parent
STUDY_BANKS_DIR = BASE_DIR / "study_banks"


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nPress Enter to continue...")


def ensure_study_banks_dir():
    STUDY_BANKS_DIR.mkdir(parents=True, exist_ok=True)


def builder_menu():
    while True:
        clear_screen()
        print("=" * 60)
        print("             STUDY BANK BUILDER")
        print("=" * 60)
        print("1. Create New Study Bank")
        print("2. Load / Activate Study Bank")
        print("3. Preview Study Bank")
        print("4. Return to Main Menu")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            result = create_new_study_bank()
            if result == "main_menu":
                return

        elif choice == "2":
            load_existing_study_bank()

        elif choice == "3":
            preview_study_bank()

        elif choice == "4":
            return

        else:
            print("\nInvalid selection.")
            pause()


def create_new_study_bank():
    while True:
        clear_screen()
        print("=" * 60)
        print("           CREATE NEW STUDY BANK")
        print("=" * 60)
        print("1. Import Study Material")
        print("2. Create Manual Study Guide")
        print("3. Back")
        print("4. Main Menu")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            import_study_material()

        elif choice == "2":
            create_manual_study_guide()

        elif choice == "3":
            return "back"

        elif choice == "4":
            return "main_menu"

        else:
            print("\nInvalid selection.")
            pause()


def get_bank_files():
    ensure_study_banks_dir()
    return sorted(STUDY_BANKS_DIR.glob("*.json"))


def choose_bank_file():
    files = get_bank_files()

    if not files:
        print("\nNo study banks found.")
        pause()
        return None

    print("\nAvailable Study Banks:")
    for index, file in enumerate(files, start=1):
        print(f"{index}. {file.name}")

    choice = input("\nSelect a study bank: ").strip()

    if not choice.isdigit():
        print("\nInvalid selection.")
        pause()
        return None

    selected_index = int(choice)

    if selected_index < 1 or selected_index > len(files):
        print("\nInvalid selection.")
        pause()
        return None

    return files[selected_index - 1]


def save_study_bank(data, filename):
    ensure_study_banks_dir()

    filename = filename.strip().replace(" ", "_")

    if not filename:
        filename = "study_bank"

    if not filename.endswith(".json"):
        filename += ".json"

    path = STUDY_BANKS_DIR / filename

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

    print(f"\nStudy bank saved: {path}")

    if set_study_bank_path:
        choice = input("\nMake this the active study bank now? (y/n): ").strip().lower()
        if choice == "y":
            set_study_bank_path(str(path))
            player = get_user_name() if get_user_name else "Current User"
            print(f"\nActive study bank updated for {player}.")

    pause()
    return path


def build_study_item(item_number):
    print("\n" + "-" * 60)
    print(f"Study Item #{item_number}")
    print("-" * 60)

    topic = input("Topic: ").strip() or "General"
    term = input("Term / vocabulary word: ").strip()
    definition = input("Definition / correct answer: ").strip()
    hint = input("Hint: ").strip()

    print("\nDifficulty:")
    print("1. Easy")
    print("2. Medium")
    print("3. Hard")

    difficulty_choice = input("Select difficulty: ").strip()

    if difficulty_choice == "1":
        difficulty = "easy"
    elif difficulty_choice == "3":
        difficulty = "hard"
    else:
        difficulty = "medium"

    distractors = []

    print("\nEnter 3 wrong definitions / distractors.")
    for i in range(3):
        wrong_choice = input(f"Distractor #{i + 1}: ").strip()
        if wrong_choice:
            distractors.append(wrong_choice)

    while len(distractors) < 3:
        distractors.append(f"Incorrect option {len(distractors) + 1}")

    tags_input = input("Tags separated by commas: ").strip()
    tags = [tag.strip() for tag in tags_input.split(",") if tag.strip()]

    return {
        "term": term,
        "definition": definition,
        "distractors": distractors[:3],
        "hint": hint,
        "topic": topic,
        "difficulty": difficulty,
        "tags": tags,
    }

def create_manual_study_guide():
    clear_screen()
    print("=" * 60)
    print("          CREATE MANUAL STUDY GUIDE")
    print("=" * 60)

    title = input("Study guide title: ").strip() or "Untitled Study Guide"
    subject = input("Subject: ").strip() or "General Studies"

    chapter_input = input("Chapter number (optional): ").strip()
    try:
        chapter = int(chapter_input) if chapter_input else None
    except ValueError:
        chapter = None

    source = input("Source (optional): ").strip()
    filename = input("File name: ").strip() or title.lower().replace(" ", "_")

    study_bank = {
        "title": title,
        "chapter": chapter,
        "subject": subject,
        "vocabulary_bank": [],
    }

    if source:
        study_bank["source"] = source

    while True:
        add_item = input("\nAdd a study item now? (y/n): ").strip().lower()

        if add_item == "y":
            item = build_study_item(len(study_bank["vocabulary_bank"]) + 1)
            study_bank["vocabulary_bank"].append(item)

        elif add_item == "n":
            break

        else:
            print("Invalid selection.")

    save_study_bank(study_bank, filename)

def import_study_material():
    while True:
        clear_screen()
        print("=" * 60)
        print("             IMPORT STUDY MATERIAL")
        print("=" * 60)
        print("1. Import .txt File")
        print("2. Paste Study Notes")
        print("3. Back")
        print("4. Main Menu")
        print()
        print("Future Support:")
        print("- PDF files")
        print("- Word documents")
        print("- PowerPoint files")
        print("- AI-generated questions")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            import_txt_file()

        elif choice == "2":
            paste_study_notes()

        elif choice == "3":
            return "back"

        elif choice == "4":
            return "main_menu"

        else:
            print("\nInvalid selection.")
            pause()


def import_txt_file():
    clear_screen()
    print("=" * 60)
    print("              IMPORT .TXT FILE")
    print("=" * 60)

    file_path = input("Enter full path to .txt file: ").strip()

    if not file_path:
        print("\nNo file path entered.")
        pause()
        return

    path = Path(file_path)

    if not path.exists():
        print("\nFile not found.")
        pause()
        return

    if path.suffix.lower() != ".txt":
        print("\nOnly .txt files are supported in this Skeleton Model.")
        pause()
        return

    try:
        source_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"\nCould not read file: {exc}")
        pause()
        return

    create_questions_from_source(
        source_text=source_text,
        default_title=path.stem,
        default_source=str(path),
    )


def paste_study_notes():
    clear_screen()
    print("=" * 60)
    print("              PASTE STUDY NOTES")
    print("=" * 60)
    print("Paste your study material below.")
    print("Type DONE on its own line when finished.\n")

    notes = []

    while True:
        line = input()
        if line.strip().upper() == "DONE":
            break
        notes.append(line)

    source_text = "\n".join(notes).strip()

    if not source_text:
        print("\nNo study material entered.")
        pause()
        return

    create_questions_from_source(
        source_text=source_text,
        default_title="Pasted Study Guide",
        default_source="Pasted Notes",
    )


def create_questions_from_source(source_text, default_title, default_source):
    clear_screen()
    print("=" * 60)
    print("          BUILD STUDY BANK FROM SOURCE")
    print("=" * 60)

    title = input(f"Study guide title [{default_title}]: ").strip() or default_title
    subject = input("Subject: ").strip() or "General Studies"

    chapter_input = input("Chapter number (optional): ").strip()
    try:
        chapter = int(chapter_input) if chapter_input else None
    except ValueError:
        chapter = None

    source = input(f"Source [{default_source}]: ").strip() or default_source
    filename = input("Output file name: ").strip() or title.lower().replace(" ", "_")

    study_bank = {
        "title": title,
        "chapter": chapter,
        "subject": subject,
        "source": source,
        "raw_notes": source_text,
        "vocabulary_bank": [],
    }

    print("\nSource material saved inside the study bank.")
    print("Now create study items from the material.")

    while True:
        add_item = input("\nAdd a study item? (y/n): ").strip().lower()

        if add_item == "y":
            item = build_study_item(len(study_bank["vocabulary_bank"]) + 1)
            study_bank["vocabulary_bank"].append(item)

        elif add_item == "n":
            break

        else:
            print("Invalid selection.")

    save_study_bank(study_bank, filename)

def load_existing_study_bank():
    clear_screen()
    print("=" * 60)
    print("        LOAD / ACTIVATE STUDY BANK")
    print("=" * 60)

    selected_file = choose_bank_file()

    if not selected_file:
        return

    try:
        with selected_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            print("\nInvalid study bank format.")
            pause()
            return

        study_items = data.get("vocabulary_bank", [])
        if not isinstance(study_items, list):
            study_items = []

        print("\nStudy Bank Selected:")
        print(f"Title       : {data.get('title', 'Unknown')}")
        print(f"Subject     : {data.get('subject', 'Unknown')}")
        print(f"Chapter     : {data.get('chapter', 'Unknown')}")
        print(f"Source      : {data.get('source', 'Unknown')}")
        print(f"Study Items : {len(study_items)}")
        print(f"Path        : {selected_file}")

        choice = input("\nMake this the active study bank? (y/n): ").strip().lower()

        if choice == "y":
            if set_study_bank_path is None:
                print("\nCould not access user profile system.")
            else:
                set_study_bank_path(str(selected_file))
                player = get_user_name() if get_user_name else "Current User"
                print(f"\nActive study bank updated for {player}.")
                print(f"Now using: {selected_file.name}")
        else:
            print("\nStudy bank loaded for review only.")

    except (json.JSONDecodeError, OSError) as exc:
        print(f"\nCould not load study bank: {exc}")

    pause()

def preview_study_bank():
    clear_screen()
    print("=" * 60)
    print("             PREVIEW STUDY BANK")
    print("=" * 60)

    selected_file = choose_bank_file()

    if not selected_file:
        return

    try:
        with selected_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            print("\nInvalid study bank format.")
            pause()
            return

        study_items = data.get("vocabulary_bank", [])
        if not isinstance(study_items, list):
            study_items = []

        clear_screen()
        print("=" * 60)
        print(f"Preview: {data.get('title', selected_file.name)}")
        print("=" * 60)
        print(f"Subject    : {data.get('subject', 'Unknown')}")
        print(f"Chapter    : {data.get('chapter', 'Unknown')}")
        print(f"Source     : {data.get('source', 'Unknown')}")
        print(f"Study Items: {len(study_items)}")

        if not study_items:
            print("\nNo vocabulary_bank study items found.")
            pause()
            return

        for index, item in enumerate(study_items, start=1):
            if not isinstance(item, dict):
                continue

            print("\n" + "-" * 60)
            print(f"Study Item #{index}")
            print(f"Topic      : {item.get('topic', 'General')}")
            print(f"Term       : {item.get('term', '')}")
            print(f"Definition : {item.get('definition', '')}")
            print(f"Hint       : {item.get('hint', '')}")
            print(f"Difficulty : {item.get('difficulty', 'medium')}")

            distractors = item.get("distractors", [])
            if isinstance(distractors, list) and distractors:
                print("Distractors :")
                for distractor in distractors:
                    print(f"  - {distractor}")

            tags = item.get("tags", [])
            if isinstance(tags, list) and tags:
                print(f"Tags       : {', '.join(str(tag) for tag in tags)}")

            if index % 3 == 0:
                pause()
                clear_screen()

        pause()

    except (json.JSONDecodeError, OSError) as exc:
        print(f"\nCould not preview study bank: {exc}")
        pause()


if __name__ == "__main__":
    builder_menu()