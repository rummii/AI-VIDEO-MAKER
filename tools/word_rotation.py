"""
word_rotation.py - rotate the branded word pops across videos.

Pulls the pool from branding/brand.json taglines.words (+ alt) and keeps a
persistent cursor in tools/edits/.word_rotation.json so every new cut gets a
different /// word instead of reusing ADRENALINE every time.

Taglines sourced from https://www.monitorgear.me
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "tools", "edits", ".word_rotation.json")


def pool():
    brand = json.load(open(os.path.join(ROOT, "branding", "brand.json"), encoding="utf-8"))
    words = list(brand["taglines"].get("words", []))
    for extra in brand["taglines"].get("alt", []):
        if extra not in words:
            words.append(extra)
    return words or ["ADRENALINE"]


def _load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {"last": None, "index": -1}


def _save_state(state):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def next_word(exclude=None):
    """Return the next tagline and persist the cursor. Avoids `exclude`."""
    words = pool()
    st = _load_state()
    idx = int(st.get("index", -1))
    last = st.get("last")
    for _ in range(len(words)):
        idx = (idx + 1) % len(words)
        candidate = words[idx]
        if candidate == exclude or candidate == last:
            continue
        st["index"] = idx
        st["last"] = candidate
        _save_state(st)
        return candidate
    candidate = words[0]
    st["last"] = candidate
    _save_state(st)
    return candidate


def choose_word(explicit=None):
    """Explicit override, else rotate."""
    if explicit:
        return explicit
    return next_word()


if __name__ == "__main__":
    import sys
    print(choose_word(sys.argv[1] if len(sys.argv) > 1 else None))
