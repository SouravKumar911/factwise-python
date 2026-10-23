
import json
from pathlib import Path

# Store all application data inside the project's db folder.
BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "db"
DB_DIR.mkdir(exist_ok=True)


def read_data(filename):
    """Read saved data from a JSON file."""
    file_path = DB_DIR / filename

    if not file_path.exists():
        return []

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_data(filename, data):
    """Save data to a JSON file."""
    file_path = DB_DIR / filename

    with file_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def parse_request(request):
    """Convert a JSON request string into a Python dictionary."""
    try:
        data = json.loads(request)
    except (json.JSONDecodeError, TypeError):
        raise ValueError("Request must be a valid JSON string.")

    if not isinstance(data, dict):
        raise ValueError("Request must contain a JSON object.")

    return data


def require_text(data, field, max_length):
    """Check that a required field contains valid text."""
    value = data.get(field)

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required.")

    value = value.strip()

    if len(value) > max_length:
        raise ValueError(
            f"{field} must not exceed {max_length} characters."
        )

    return value
