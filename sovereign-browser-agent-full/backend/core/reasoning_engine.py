
from typing import Dict, Any

class ReasoningEngine:
    def __init__(self, browser, memory):
        self.browser = browser
        self.memory = memory

    async def verify_element_exists(self, selector: Dict[str, Any], page_state: Dict[str, Any]) -> bool:
        for el in page_state['interactive_elements']:
            if selector.get('type') == 'role':
                if el.get('role') == selector.get('role') and (not selector.get('name') or el.get('name') == selector.get('name')):
                    return True
        return False

    def verify_state_change(self, old_state: Dict[str, Any], new_state: Dict[str, Any]) -> bool:
        return (old_state.get('url') != new_state.get('url')) or (old_state.get('dom_hash') != new_state.get('dom_hash'))

    async def generate_plan(self, command: str, page_state: Dict[str, Any], past_experience: Any) -> Dict[str, Any]:
        cmd = command.lower().strip()
        actions = []
        notes = []
        if cmd.startswith('open '):
            url = cmd.split('open ', 1)[1].strip()
            if not url.startswith('http'):
                url = f'https://{url}'
            actions.append({'type': 'open_tab', 'value': url})
            notes.append(f"Planned: open new tab to {url}")
        if 'sign in' in cmd or 'login' in cmd:
            actions.append({'type': 'click', 'selector': {'type': 'role', 'role': 'button', 'name': 'Sign in'}})
            notes.append("Planned: click Sign in button if present")
        return {'actions': actions, 'notes': notes}

    async def execute_mission(self, user_command: str):
        similar_tasks = await self.memory.retrieve(user_command)
        page_snapshot = await self.browser.get_page_snapshot()
        plan = await self.generate_plan(user_command, page_snapshot.__dict__, similar_tasks)
        page_state = page_snapshot.__dict__
        for step in plan['actions']:
            if step.get('type') != 'open_tab' and not await self.verify_element_exists(step['selector'], page_state):
                return {"error": f"Element {step.get('selector')} not found. Halting."}
            result = await self.browser.execute_action(step)
            new_state = await self.browser.get_page_snapshot()
            if not self.verify_state_change(page_state, new_state.__dict__):
                return {"error": "Action did not change page state. Halting."}
            await self.memory.store(step, result)
            page_state = new_state.__dict__
        return {"success": True, "final_state": page_state, "notes": plan.get('notes', [])}
