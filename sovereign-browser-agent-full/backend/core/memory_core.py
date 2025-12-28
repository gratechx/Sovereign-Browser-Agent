
import aiosqlite
import json
from typing import List, Dict, Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS conversation_memory (
    id INTEGER PRIMARY KEY,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    user_command TEXT,
    system_response TEXT,
    browser_state TEXT
);

CREATE TABLE IF NOT EXISTS learned_selectors (
    id INTEGER PRIMARY KEY,
    url_pattern TEXT,
    element_description TEXT,
    selector TEXT,
    success_count INTEGER DEFAULT 0,
    last_used DATETIME
);

CREATE TABLE IF NOT EXISTS task_workflows (
    id INTEGER PRIMARY KEY,
    task_name TEXT,
    steps TEXT,
    success_rate REAL
);
"""

class MemoryCore:
    def __init__(self, db_path: str = 'memory.sqlite'):
        self.db_path = db_path

    async def init(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.executescript(SCHEMA)
            await db.commit()

    async def store(self, action: Dict[str, Any], result: Dict[str, Any]):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO conversation_memory (user_command, system_response, browser_state) VALUES (?, ?, ?)",
                (json.dumps(action), json.dumps(result.get('output')), json.dumps(result.get('state')))
            )
            await db.commit()

    async def retrieve(self, query: str) -> List[Dict[str, Any]]:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT id, user_command, system_response FROM conversation_memory ORDER BY timestamp DESC LIMIT 10")
            rows = await cursor.fetchall()
        scored = []
        for r in rows:
            try:
                cmd = json.loads(r[1])
            except Exception:
                cmd = r[1]
            score = 1.0 if query.lower() in str(cmd).lower() else 0.0
            scored.append({'id': r[0], 'user_command': cmd, 'system_response': r[2], 'score': score})
        return sorted(scored, key=lambda x: x['score'], reverse=True)
