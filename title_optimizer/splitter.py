"""Logic to split an over-long Amazon product title into
'Nome dell'articolo' (<=75 chars) and 'Caratteristiche principali
articolo' (<=125 chars), following Amazon's July 27 title update."""

import re

NAME_MAX_LEN = 75
FEATURES_MAX_LEN = 125

# Splits a title into delimiter-separated segments without losing words.
_SEGMENT_SPLIT_RE = re.compile(r"\s+[-–—]\s+|\s*\|\s*|,\s*")


def _truncate_at_word(text: str, max_len: int) -> str:
    text = text.strip()
    if len(text) <= max_len:
        return text
    cut = text[:max_len]
    last_space = cut.rfind(" ")
    if last_space > 0:
        cut = cut[:last_space]
    return cut.rstrip(" ,-–—|")


def split_title(title: str, name_max_len: int = NAME_MAX_LEN,
                 features_max_len: int = FEATURES_MAX_LEN):
    """Split `title` into (nome_articolo, caratteristiche_principali).

    If the title already fits within `name_max_len`, it is returned
    unchanged and the features string is empty.
    """
    title = (title or "").strip()
    if len(title) <= name_max_len:
        return title, ""

    segments = [s for s in _SEGMENT_SPLIT_RE.split(title) if s.strip()]
    segments = [s.strip() for s in segments]

    name_parts = []
    consumed = 0
    for seg in segments:
        candidate = ", ".join(name_parts + [seg])
        if len(candidate) <= name_max_len:
            name_parts.append(seg)
            consumed += 1
        else:
            break

    if name_parts:
        name = ", ".join(name_parts)
        remaining_segments = segments[consumed:]
    else:
        # Even the first segment alone is longer than the limit.
        name = _truncate_at_word(segments[0], name_max_len)
        remaining_segments = segments[1:]

    features = _truncate_at_word(", ".join(remaining_segments), features_max_len)
    return name, features
