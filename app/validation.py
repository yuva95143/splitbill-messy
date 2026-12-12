from app.exceptions import InvalidInput


def clean_name(value, field):
    """Return a stripped, non-blank string or raise InvalidInput."""
    if not isinstance(value, str) or not value.strip():
        raise InvalidInput(field)
    return value.strip()


def clean_people(people, field, allowed=None):
    """Validate a non-empty list of distinct names, optionally restricted to `allowed`."""
    if not isinstance(people, list) or not people:
        raise InvalidInput(field)
    cleaned = []
    for person in people:
        name = clean_name(person, field)
        if allowed is not None and name not in allowed:
            raise InvalidInput(field)
        if name in cleaned:
            raise InvalidInput("duplicate")
        cleaned.append(name)
    return cleaned
