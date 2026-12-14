import re
from typing import Any, Mapping

PLACEHOLDER_PATTERN = re.compile(r"\b(TODO|TBD|FIXME|LOREM IPSUM)\b", re.IGNORECASE)


def _scan_placeholders(value: Any, path: str, errors: list[str]) -> None:
    if isinstance(value, str):
        if PLACEHOLDER_PATTERN.search(value):
            errors.append(f"Placeholder no permitido en '{path}': {value!r}")
    elif isinstance(value, list):
        for idx, item in enumerate(value):
            _scan_placeholders(item, f"{path}[{idx}]", errors)
    elif isinstance(value, Mapping):
        for key, val in value.items():
            _scan_placeholders(val, f"{path}.{key}", errors)


def validate_cv_data(data: Mapping[str, Any]) -> list[str]:
    """Validate required fields and ensure no placeholders leak into CV outputs."""
    errors: list[str] = []

    basics = data.get("basics")
    if not isinstance(basics, Mapping):
        return ["Falta la sección obligatoria 'basics'."]

    required_basics = ("name", "title", "location", "phone", "email", "github", "summary")
    for field in required_basics:
        if not str(basics.get(field, "")).strip():
            errors.append(f"El campo obligatorio 'basics.{field}' está vacío.")

    if not data.get("education"):
        errors.append("Debe incluir al menos un registro en 'education'.")
    if not data.get("projects"):
        errors.append("Debe incluir al menos un proyecto en 'projects'.")
    if not data.get("skills"):
        errors.append("Debe incluir al menos una categoría en 'skills'.")

    _scan_placeholders(data, "cv", errors)
    return errors
