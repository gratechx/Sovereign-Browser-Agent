
from typing import Dict, Any, List
from playwright.async_api import async_playwright, TimeoutError as PWTimeoutError
from .dom_distiller import DOMDistiller
from .types import PageSnapshot
from ..config import HEADLESS

class BrowserController:
    def __init__(self):
        self._pw = None
        self.browser = None
        self.context = None
        self.page = None
        self.action_history: List[Dict[str, Any]] = []

    async def launch(self):
        if self._pw is None:
            self._pw = await async_playwright().start()
            self.browser = await self._pw.chromium.launch(headless=HEADLESS)
            self.context = await self.browser.new_context()
            self.page = await self.context.new_page()

    async def close(self):
        if self.browser:
            await self.browser.close()
        if self._pw:
            await self._pw.stop()

    async def create_new_tab(self, url: str) -> PageSnapshot:
        if not self.context:
            self.context = await self.browser.new_context()
        self.page = await self.context.new_page()
        await self.page.goto(url)
        return await self.get_page_snapshot()

    async def get_page_snapshot(self) -> PageSnapshot:
        url = self.page.url if self.page else ''
        tree = await self.page.accessibility.snapshot()
        elements = DOMDistiller.distill(tree)
        dom_hash = DOMDistiller.compute_dom_hash(elements)
        return PageSnapshot(url=url, interactive_elements=elements, dom_hash=dom_hash)

    async def safe_click(self, selector: Dict[str, Any]):
        if selector.get('type') == 'role':
            locator = self.page.get_by_role(selector['role'], name=selector.get('name'))
        else:
            locator = self.page.locator(selector['value'])
        try:
            await locator.wait_for(state='visible', timeout=5000)
        except PWTimeoutError:
            raise RuntimeError(f"Element not visible: {selector}")
        await locator.click()

    async def safe_type(self, selector: Dict[str, Any], text: str):
        if selector.get('type') == 'role':
            locator = self.page.get_by_role(selector['role'], name=selector.get('name'))
        else:
            locator = self.page.locator(selector['value'])
        try:
            await locator.wait_for(state='visible', timeout=5000)
        except PWTimeoutError:
            raise RuntimeError(f"Element not visible: {selector}")
        await locator.fill(text)

    async def execute_action(self, action: Dict[str, Any]) -> Dict[str, Any]:
        t = action.get('type')
        if t == 'open_tab':
            snapshot = await self.create_new_tab(action['value'])
            return {'status': 'ok', 'state': snapshot.__dict__, 'output': f"Opened {action['value']}"}
        elif t == 'click':
            await self.safe_click(action['selector'])
            return {'status': 'ok', 'state': (await self.get_page_snapshot()).__dict__, 'output': 'Clicked'}
        elif t == 'type':
            await self.safe_type(action['selector'], action['value'])
            return {'status': 'ok', 'state': (await self.get_page_snapshot()).__dict__, 'output': f"Typed {action['value']}"}
        else:
            return {'status': 'error', 'state': (await self.get_page_snapshot()).__dict__, 'output': f"Unknown action: {t}"}
