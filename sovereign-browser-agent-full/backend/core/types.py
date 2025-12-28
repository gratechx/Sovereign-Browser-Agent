
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class PageSnapshot:
    url: str
    interactive_elements: List[Dict[str, Any]]
    dom_hash: str
