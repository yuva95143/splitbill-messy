def clean_name(value, field):
    """Return a stripped, non-blank string or raise ValueError."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(field)
    return value.strip()


def clean_people(people, field, allowed=None):
    """Validate a non-empty list of distinct names, optionally restricted to `allowed`."""
    if not isinstance(people, list) or not people:
        raise ValueError(field)
    cleaned = []
    for person in people:
        name = clean_name(person, field)
        if allowed is not None and name not in allowed:
            raise ValueError(field)
        if name in cleaned:
            raise ValueError("duplicate")
        cleaned.append(name)
    return cleaned
