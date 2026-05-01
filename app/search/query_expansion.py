import re
from typing import Dict, List

SYNONYM_MAP: Dict[str, List[str]] = {
    "contract": ["agreement", "deal"],
    "review": ["assessment", "evaluation"],
    "workflow": ["process", "procedure"],
    "onboarding": ["orientation", "induction"],
    "policy": ["guideline", "rule"],
    "document": ["file", "record"],
    "search": ["find", "lookup"],
    "example": ["sample", "illustration"],
    "approval": ["authorization", "acceptance"],
}

WORD_PATTERN = re.compile(r"\b[\w'-]+\b")


class QueryExpander:
    def __init__(self, synonym_map: Dict[str, List[str]] | None = None):
        self.synonym_map = synonym_map or SYNONYM_MAP

    def expand_query(self, query: str) -> str:
        tokens = self.WORD_PATTERN.findall(query.lower())
        expanded_tokens: List[str] = []

        for token in tokens:
            expanded_tokens.append(token)
            synonyms = self.synonym_map.get(token)
            if synonyms:
                expanded_tokens.extend(synonyms)

        expanded_query = " ".join(expanded_tokens).strip()
        return expanded_query if expanded_query else query

    @property
    def WORD_PATTERN(self):
        return WORD_PATTERN
