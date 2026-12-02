"""Loads the proverb dataset and provides search and filtering."""

import json
import random
import unicodedata
from collections import Counter
from pathlib import Path

from .models import Proverb, TagCount

DATA_FILE = Path(__file__).parent / "data" / "proverbs.json"

_ASCII_FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def normalize(text: str) -> str:
    """Lowercase with Turkish rules and remove diacritics.

    This lets users search without a Turkish keyboard: "sukut" matches "sükût".
    """
    text = unicodedata.normalize("NFC", text)
    text = text.replace("I", "ı").replace("İ", "i").lower()
    return text.translate(_ASCII_FOLD)


class ProverbRepository:
    def __init__(self, proverbs: list[Proverb]):
        self._proverbs = proverbs
        self._by_id = {p.id: p for p in proverbs}
        self._search_index = {
            p.id: normalize(" ".join(filter(None, [p.turkish, p.literal, p.english_equivalent, p.meaning])))
            for p in proverbs
        }

    @classmethod
    def from_file(cls, path: Path = DATA_FILE) -> "ProverbRepository":
        with path.open(encoding="utf-8") as f:
            return cls([Proverb(**item) for item in json.load(f)])

    def get(self, proverb_id: int) -> Proverb | None:
        return self._by_id.get(proverb_id)

    def search(
        self,
        query: str | None = None,
        tag: str | None = None,
        has_equivalent: bool | None = None,
    ) -> list[Proverb]:
        results = self._proverbs
        if query:
            terms = normalize(query).split()
            results = [p for p in results if all(t in self._search_index[p.id] for t in terms)]
        if tag:
            results = [p for p in results if tag.lower() in p.tags]
        if has_equivalent is not None:
            results = [p for p in results if (p.english_equivalent is not None) == has_equivalent]
        return results

    def random(self, tag: str | None = None) -> Proverb | None:
        candidates = self.search(tag=tag)
        return random.choice(candidates) if candidates else None

    def tags(self) -> list[TagCount]:
        counts = Counter(tag for p in self._proverbs for tag in p.tags)
        return [TagCount(tag=t, count=c) for t, c in sorted(counts.items())]
