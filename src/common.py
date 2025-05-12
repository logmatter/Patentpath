from dataclasses import dataclass
from typing import Dict

@dataclass
class Doc:
    id: str
    title: str
    date: str
    url: str
    text: str  # abstract + optional claims
    meta: Dict
