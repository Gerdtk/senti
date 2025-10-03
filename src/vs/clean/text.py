import re
import unicodedata
from typing import Iterable, List

_MULTISPACE = re.compile(r"\s+")


def strip_accents(s: str) -> str:
    return "".join(
        ch for ch in unicodedata.normalize("NFKD", s)
        if not unicodedata.combinig(ch)
    )

def normalize_text(s: str, *, lower=True, rm_accents=True, rm_punct=False) -> str:
    if s is None:
        return ""
    t = s.strip()
    if lower:
        t = t.lower()
    if rm_punct:
        t = re.sub(r"[^0-9a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\s]", " ", t)
    t = _MULTISPACE.sub("", t).strip()
    return t
def normalize_batch(text: Iterable[str], **kwargs) -> List[str]:
    return [normalize_text(t, **kwargs) for t in text]
