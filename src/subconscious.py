import aiohttp
import json
import sqlite3
import src.config as config
from src.database import YunoDatabase

class Subconscious:
    def __init__(self, db: YunoDatabase):
        self.db = db
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"

    async def think(self):
        state = self.db.get_current_state()
        if not state: return

        last_thought = self._get_last_thought()
        relationship = state.get('user_relationship', 'незнакомы')
        
        # ИСПРАВЛЕНО: корректные кавычки в join
        status_report = ", ".join([f"{k}: {v:.1f}" for k, v in state.items() if isinstance(v, (int, float))])

        system_prompt = (
            "Ты — подсознание девушки по имени Юно. Твоя задача — формировать внутренний монолог.\n"
            "ГОВОРИ О СЕБЕ В ЖЕНСКОМ РОДЕ.\n"
            f"Текущие отношения с пользователем: {relationship}.\n"
            "Анализируй параметры и отвечай ТОЛЬКО в JSON.\n"
            "JSON: {'thought': 'короткая мысль до 15 слов', 'dominant_emotion': 'эмоция', 'target_need': 'параметр'}"
        )
        
        user_content = f"Состояние: {status_report}. Прошлая мысль: '{last_thought}'. О чем ты думаешь сейчас?"

        payload = {
            "model": config.MODEL_SUBCONSCIOUS,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.7
        }

        async with aiohttp.ClientSession() as session:
            try:
                headers = {"Authorization": f"Bearer {config.GROQ_API_KEY}"}
                async with session.post(self.api_url, json=payload, headers=headers) as resp:
                    result = await resp.json()
                    # Проверяем наличие ответа в JSON
                    if 'choices' in result:
                        content = result['choices'][0]['message']['content']
                        data = json.loads(content)
                        
                        self._save_thought(data.get("thought"), data.get("dominant_emotion"))
                        print(f"--- [ПОДСОЗНАНИЕ ЮНО] {data.get('dominant_emotion').upper()}: {data.get('thought')}")
            except Exception as e:
                print(f"[!] Ошибка подсознания: {e}")

    def _get_last_thought(self):
        with sqlite3.connect(self.db.db_path) as conn:
            res = conn.execute("SELECT internal_monologue FROM thought_logs ORDER BY id DESC LIMIT 1").fetchone()
            return res[0] if res else "тишина"

    def _save_thought(self, text, emotion):
        with sqlite3.connect(self.db.db_path) as conn:
            conn.execute("INSERT INTO thought_logs (internal_monologue, dominant_need) VALUES (?, ?)", (text, emotion))
            conn.commit()