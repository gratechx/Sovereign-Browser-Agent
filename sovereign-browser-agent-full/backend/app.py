
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .core.browser_controller import BrowserController
from .core.memory_core import MemoryCore
from .core.reasoning_engine import ReasoningEngine
from .config import FRONTEND_ORIGIN

app = FastAPI(title="Sovereign Browser Automation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN] if FRONTEND_ORIGIN != '*' else ['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

browser = BrowserController()
memory = MemoryCore()
engine = ReasoningEngine(browser, memory)

@app.on_event('startup')
async def startup():
    await browser.launch()
    await memory.init()

@app.on_event('shutdown')
async def shutdown():
    await browser.close()

@app.post('/command')
async def command(payload: dict):
    cmd = payload.get('command', '')
    result = await engine.execute_mission(cmd)
    return JSONResponse(result)

@app.get('/status')
async def status():
    snap = await browser.get_page_snapshot()
    return JSONResponse(snap.__dict__)
