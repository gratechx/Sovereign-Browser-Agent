
from typing import Dict, Any, List
import hashlib

INTERACTIVE_ROLES = {'button', 'link', 'textbox', 'combobox', 'menuitem', 'checkbox', 'radio'}

class DOMDistiller:
    @staticmethod
    def distill(tree: Dict[str, Any]) -> List[Dict[str, Any]]:
        elements: List[Dict[str, Any]] = []
        def walk(node):
            if not node:
                return
            role = node.get('role')
            name = node.get('name') or ''
            if role in INTERACTIVE_ROLES:
                elements.append({'role': role, 'name': name})
            for child in node.get('children', []) or []:
                walk(child)
        walk(tree)
        return elements

    @staticmethod
    def compute_dom_hash(elements: List[Dict[str, Any]]) -> str:
        concat = '|'.join(f"{el.get('role','')}:{el.get('name','')}" for el in elements)
        return hashlib.sha256(concat.encode('utf-8')).hexdigest()
