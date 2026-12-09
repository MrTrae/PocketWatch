import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(__file__).resolve().parent
BASE_PROFILES_DIR = BASE_DIR / "profiles"
BACKUP_PROFILES_DIR = BASE_PROFILES_DIR / "backups"
ACTIVE_PROFILE_FILE = BASE_PROFILES_DIR / "_active_profile.json"

DEFAULT_USER_NAME = "PLAYER"
DEFAULT_STUDY_BANK = "study_bank.json"

JACK_BEAN = "Jack Bean"
RABBITS_FOOT = "Rabbit's Foot"
CHISELED_STONE = "Chiseled Stone"


def _ensure_profiles_dir() -> None:
    BASE_PROFILES_DIR.mkdir(parents=True, exist_ok=True)
    BACKUP_PROFILES_DIR.mkdir(parents=True, exist_ok=True)


def _sanitize_username(user_name: str) -> str:
    cleaned = (user_name or "").strip().upper()
    return cleaned or DEFAULT_USER_NAME


def _profile_path(user_name: str) -> Path:
    safe_name = _sanitize_username(user_name).replace(" ", "_")
    return BASE_PROFILES_DIR / f"{safe_name}.json"


def _read_json_file(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def _backup_profile_file(path: Path) -> None:
    if not path.exists() or path.name == "_active_profile.json":
        return

    _ensure_profiles_dir()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"{path.stem}_{timestamp}.json"
    backup_path = BACKUP_PROFILES_DIR / backup_name

    try:
        shutil.copy2(path, backup_path)
    except OSError:
        pass


def _write_json_file(path: Path, data: Dict[str, Any], make_backup: bool = True) -> None:
    _ensure_profiles_dir()

    if make_backup:
        _backup_profile_file(path)

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def _get_active_user_name() -> str:
    active_data = _read_json_file(ACTIVE_PROFILE_FILE)
    active_name = str(active_data.get("active_user", "")).strip()
    return _sanitize_username(active_name)


def _set_active_user_name(user_name: str) -> None:
    _write_json_file(
        ACTIVE_PROFILE_FILE,
        {"active_user": _sanitize_username(user_name)},
        make_backup=False,
    )


def _default_profile(selected_user: str) -> Dict[str, Any]:
    return {
        "user_name": selected_user,
        "study_bank_path": str(BASE_DIR / DEFAULT_STUDY_BANK),
        "recent_study_banks": [],
        "favorite_games": [],
        "games_played": [],
        "game_progress": {},
        "session_history": [],
        "personal_bests": {},
        "analytics": {
            "by_topic": {},
            "by_difficulty": {},
        },
        "resources": [],
        "resource_inventory": {},
        "login_history": [],
        "last_login": None,
        "created_on": datetime.now().isoformat(),
        "last_updated": datetime.now().isoformat(),
    }


def _upgrade_profile(profile: Dict[str, Any], selected_user: str) -> Dict[str, Any]:
    defaults = _default_profile(selected_user)

    for key, value in defaults.items():
        if key not in profile:
            profile[key] = value

    profile["user_name"] = _sanitize_username(str(profile.get("user_name", selected_user)))

    if not isinstance(profile.get("recent_study_banks"), list):
        profile["recent_study_banks"] = []

    if not isinstance(profile.get("favorite_games"), list):
        profile["favorite_games"] = []

    if not isinstance(profile.get("games_played"), list):
        profile["games_played"] = []

    if not isinstance(profile.get("game_progress"), dict):
        profile["game_progress"] = {}

    if not isinstance(profile.get("session_history"), list):
        profile["session_history"] = []

    if not isinstance(profile.get("personal_bests"), dict):
        profile["personal_bests"] = {}

    if not isinstance(profile.get("analytics"), dict):
        profile["analytics"] = {"by_topic": {}, "by_difficulty": {}}

    if not isinstance(profile["analytics"].get("by_topic"), dict):
        profile["analytics"]["by_topic"] = {}

    if not isinstance(profile["analytics"].get("by_difficulty"), dict):
        profile["analytics"]["by_difficulty"] = {}

    if not isinstance(profile.get("resource_inventory"), dict):
        profile["resource_inventory"] = {}

    if not isinstance(profile.get("resources"), list):
        profile["resources"] = []

    profile["last_updated"] = datetime.now().isoformat()
    return profile


def load_profile(user_name: str | None = None) -> Dict[str, Any]:
    _ensure_profiles_dir()

    selected_user = _sanitize_username(user_name) if user_name else _get_active_user_name()
    profile_file = _profile_path(selected_user)

    profile = _read_json_file(profile_file)

    if not profile:
        profile = _default_profile(selected_user)

    profile = _upgrade_profile(profile, selected_user)
    _write_json_file(profile_file, profile)

    return profile


def save_profile(profile: Dict[str, Any], user_name: str | None = None) -> None:
    _ensure_profiles_dir()

    selected_user = _sanitize_username(
        user_name or str(profile.get("user_name", DEFAULT_USER_NAME))
    )

    profile["user_name"] = selected_user
    profile["last_updated"] = datetime.now().isoformat()

    profile_file = _profile_path(selected_user)
    _write_json_file(profile_file, profile)


def get_user_name(default: str = DEFAULT_USER_NAME) -> str:
    active_name = _get_active_user_name()

    if not active_name:
        return _sanitize_username(default)

    profile = load_profile(active_name)
    user_name = str(profile.get("user_name", "")).strip()
    return user_name or _sanitize_username(default)


def set_user_name(user_name: str) -> str:
    cleaned_name = _sanitize_username(user_name)
    _set_active_user_name(cleaned_name)

    profile = load_profile(cleaned_name)
    profile["user_name"] = cleaned_name
    save_profile(profile, cleaned_name)

    return cleaned_name


def validate_study_bank_path(path: str) -> bool:
    if not path:
        return False

    study_path = Path(path)

    if not study_path.is_absolute():
        study_path = BASE_DIR / study_path

    return study_path.exists() and study_path.is_file() and study_path.suffix == ".json"


def get_study_bank_path(default: str = DEFAULT_STUDY_BANK) -> str:
    profile = load_profile()
    study_bank_path = str(profile.get("study_bank_path", "")).strip()

    if study_bank_path and validate_study_bank_path(study_bank_path):
        return study_bank_path

    fallback = str(BASE_DIR / default)
    profile["study_bank_path"] = fallback
    save_profile(profile)

    return fallback


def set_study_bank_path(path: str) -> str:
    cleaned_path = path.strip() or str(BASE_DIR / DEFAULT_STUDY_BANK)

    if not Path(cleaned_path).is_absolute():
        cleaned_path = str(BASE_DIR / cleaned_path)

    profile = load_profile()
    profile["study_bank_path"] = cleaned_path

    recent = profile.get("recent_study_banks", [])
    if not isinstance(recent, list):
        recent = []

    if cleaned_path in recent:
        recent.remove(cleaned_path)

    recent.insert(0, cleaned_path)
    profile["recent_study_banks"] = recent[:10]

    save_profile(profile)
    return cleaned_path


def get_recent_study_banks() -> List[str]:
    profile = load_profile()
    recent = profile.get("recent_study_banks", [])
    return recent if isinstance(recent, list) else []


def log_login_time() -> None:
    profile = load_profile()
    timestamp = datetime.now().isoformat()

    profile["last_login"] = timestamp

    login_history = profile.get("login_history", [])
    if not isinstance(login_history, list):
        login_history = []

    login_history.append(timestamp)
    profile["login_history"] = login_history

    save_profile(profile)


def record_game_progress(game_key: str, progress: Dict[str, Any]) -> None:
    profile = load_profile()

    game_progress = profile.get("game_progress", {})
    if not isinstance(game_progress, dict):
        game_progress = {}

    progress["recorded_at"] = datetime.now().isoformat()
    game_progress[game_key] = progress
    profile["game_progress"] = game_progress

    session_history = profile.get("session_history", [])
    if not isinstance(session_history, list):
        session_history = []

    session_history.append(
        {
            "game_key": game_key,
            "recorded_at": progress["recorded_at"],
            "progress": progress,
        }
    )

    profile["session_history"] = session_history[-100:]

    played = profile.get("games_played", [])
    if not isinstance(played, list):
        played = []

    if game_key not in played:
        played.append(game_key)

    profile["games_played"] = played

    save_profile(profile)


def get_game_progress(game_key: str) -> Dict[str, Any]:
    profile = load_profile()
    game_progress = profile.get("game_progress", {})

    if not isinstance(game_progress, dict):
        return {}

    result = game_progress.get(game_key, {})
    return result if isinstance(result, dict) else {}


def get_session_history(game_key: str | None = None) -> List[Dict[str, Any]]:
    profile = load_profile()
    history = profile.get("session_history", [])

    if not isinstance(history, list):
        return []

    if game_key is None:
        return history

    return [entry for entry in history if entry.get("game_key") == game_key]


def update_personal_best(best_key: str, value: int | float) -> bool:
    profile = load_profile()

    personal_bests = profile.get("personal_bests", {})
    if not isinstance(personal_bests, dict):
        personal_bests = {}

    current_best = personal_bests.get(best_key)

    if current_best is None or value > current_best:
        personal_bests[best_key] = value
        profile["personal_bests"] = personal_bests
        save_profile(profile)
        return True

    return False


def get_personal_best(best_key: str, default: int | float = 0) -> int | float:
    profile = load_profile()
    personal_bests = profile.get("personal_bests", {})

    if not isinstance(personal_bests, dict):
        return default

    return personal_bests.get(best_key, default)


def record_answer_stat(
    topic: str,
    difficulty: str,
    correct: bool,
) -> None:
    profile = load_profile()

    analytics = profile.get("analytics", {})
    if not isinstance(analytics, dict):
        analytics = {"by_topic": {}, "by_difficulty": {}}

    by_topic = analytics.get("by_topic", {})
    by_difficulty = analytics.get("by_difficulty", {})

    topic_key = topic or "General"
    difficulty_key = difficulty or "medium"

    if topic_key not in by_topic:
        by_topic[topic_key] = {"correct": 0, "incorrect": 0}

    if difficulty_key not in by_difficulty:
        by_difficulty[difficulty_key] = {"correct": 0, "incorrect": 0}

    result_key = "correct" if correct else "incorrect"

    by_topic[topic_key][result_key] += 1
    by_difficulty[difficulty_key][result_key] += 1

    analytics["by_topic"] = by_topic
    analytics["by_difficulty"] = by_difficulty
    profile["analytics"] = analytics

    save_profile(profile)


def get_analytics() -> Dict[str, Any]:
    profile = load_profile()
    analytics = profile.get("analytics", {})
    return analytics if isinstance(analytics, dict) else {}


def add_favorite_game(game_key: str) -> None:
    profile = load_profile()

    favorite_games = profile.get("favorite_games", [])
    if not isinstance(favorite_games, list):
        favorite_games = []

    if game_key not in favorite_games:
        favorite_games.append(game_key)

    profile["favorite_games"] = favorite_games
    save_profile(profile)


def get_favorite_games() -> List[str]:
    profile = load_profile()
    favorite_games = profile.get("favorite_games", [])
    return favorite_games if isinstance(favorite_games, list) else []


def get_games_played() -> List[str]:
    profile = load_profile()
    games_played = profile.get("games_played", [])
    return games_played if isinstance(games_played, list) else []


def get_resources_acquired() -> List[str]:
    profile = load_profile()
    resources = profile.get("resources", [])
    return resources if isinstance(resources, list) else []


def get_resource_inventory() -> Dict[str, int]:
    profile = load_profile()
    inventory = profile.get("resource_inventory", {})

    if not isinstance(inventory, dict):
        return {}

    cleaned_inventory: Dict[str, int] = {}

    for key, value in inventory.items():
        try:
            cleaned_inventory[str(key)] = int(value)
        except (TypeError, ValueError):
            cleaned_inventory[str(key)] = 0

    return cleaned_inventory


def add_resource(resource_name: str, amount: int = 1) -> int:
    cleaned_name = resource_name.strip()

    if not cleaned_name:
        return 0

    safe_amount = max(0, int(amount))
    profile = load_profile()

    resources = profile.get("resources", [])
    if not isinstance(resources, list):
        resources = []

    if cleaned_name not in resources:
        resources.append(cleaned_name)

    profile["resources"] = resources

    inventory = profile.get("resource_inventory", {})
    if not isinstance(inventory, dict):
        inventory = {}

    try:
        current_total = int(inventory.get(cleaned_name, 0))
    except (TypeError, ValueError):
        current_total = 0

    new_total = current_total + safe_amount
    inventory[cleaned_name] = new_total

    profile["resource_inventory"] = inventory
    save_profile(profile)

    return new_total


def get_resource_count(resource_name: str) -> int:
    inventory = get_resource_inventory()
    return int(inventory.get(resource_name, 0))


def record_resource_acquired(resource: str) -> int:
    return add_resource(resource, 1)


def award_jack_bean(amount: int = 1) -> int:
    return add_resource(JACK_BEAN, amount)


def get_jack_bean_count() -> int:
    return get_resource_count(JACK_BEAN)


def award_rabbits_foot(amount: int = 1) -> int:
    return add_resource(RABBITS_FOOT, amount)


def get_rabbits_foot_count() -> int:
    return get_resource_count(RABBITS_FOOT)


def award_chiseled_stone(amount: int = 1) -> int:
    return add_resource(CHISELED_STONE, amount)


def get_chiseled_stone_count() -> int:
    return get_resource_count(CHISELED_STONE)


def list_profiles() -> List[str]:
    _ensure_profiles_dir()
    profiles: List[str] = []

    for file in BASE_PROFILES_DIR.glob("*.json"):
        if file.name == "_active_profile.json":
            continue

        profiles.append(file.stem.replace("_", " ").upper())

    return sorted(profiles)


def select_or_create_profile() -> str:
    _ensure_profiles_dir()
    profiles = list_profiles()

    if not profiles:
        print("No profiles found.")
        name = input("Enter your name: ").strip()
        if not name:
            name = DEFAULT_USER_NAME

        selected = set_user_name(name)
        log_login_time()
        return selected

    print("\n===== PROFILE SELECTION =====")

    for index, name in enumerate(profiles, start=1):
        print(f"{index}. {name}")

    print("N. New Profile")

    choice = input("Select an option: ").strip()

    if choice.lower() == "n":
        name = input("Enter new name: ").strip()
        if not name:
            name = DEFAULT_USER_NAME

        selected = set_user_name(name)
        log_login_time()
        return selected

    if choice.isdigit():
        selected_index = int(choice)

        if 1 <= selected_index <= len(profiles):
            selected = set_user_name(profiles[selected_index - 1])
            log_login_time()
            return selected

    print("Invalid selection. Using current or default profile.")
    current_name = get_user_name()
    selected = set_user_name(current_name)
    log_login_time()
    return selected


def show_profile_summary() -> None:
    profile = load_profile()
    inventory = get_resource_inventory()

    print("\n===== PROFILE SUMMARY =====")
    print(f"User          : {profile.get('user_name', DEFAULT_USER_NAME)}")
    print(f"Last Login    : {profile.get('last_login', 'Never')}")
    print(f"Study Bank    : {profile.get('study_bank_path', 'None')}")

    print("\nRewards:")
    print(f"Jack Beans      : {inventory.get(JACK_BEAN, 0)}")
    print(f"Rabbit's Feet   : {inventory.get(RABBITS_FOOT, 0)}")
    print(f"Chiseled Stones : {inventory.get(CHISELED_STONE, 0)}")

    personal_bests = profile.get("personal_bests", {})
    if isinstance(personal_bests, dict) and personal_bests:
        print("\nPersonal Bests:")
        for key, value in personal_bests.items():
            print(f"{key}: {value}")

    print("=" * 30)