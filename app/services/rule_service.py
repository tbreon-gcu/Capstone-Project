import json
from pathlib import Path

from app.services.file_service import BASE_DIR

RULES_DIR = BASE_DIR / "config" / "rules"
RULES_DIR.mkdir(parents=True, exist_ok=True)


def list_programs() -> list[str]:
    return sorted(path.stem for path in RULES_DIR.glob("*.json"))


def load_program_rules(program: str | None) -> list[dict]:
    if not program:
        return []

    path = RULES_DIR / f"{program}.json"
    if not path.exists():
        raise ValueError(f"Rules file not found for program '{program}'")

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid rules JSON for program '{program}': {exc}") from exc

    rules = payload.get("rules")
    if not isinstance(rules, list):
        raise ValueError(f"Rules file for program '{program}' must include a 'rules' list")

    for idx, rule in enumerate(rules, start=1):
        if "column" not in rule or "pattern" not in rule:
            raise ValueError(
                f"Invalid rule #{idx} for program '{program}': both 'column' and 'pattern' are required"
            )
    return rules

