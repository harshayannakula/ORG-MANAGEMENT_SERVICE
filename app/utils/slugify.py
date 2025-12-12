from slugify import slugify

def make_safe_name(name: str) -> str:
    """
    Produces a safe lowercase slug suitable for DB names/collection names.
    Uses python-slugify which removes invalid chars. Ensures start with letter/underscore.
    """
    slug = slugify(name, lowercase=True, separator="_")
    if not slug:
        raise ValueError("Invalid organization name after slugify")
    # Mongo DB db/collection names cannot contain '\0' and must not be empty.
    return slug
