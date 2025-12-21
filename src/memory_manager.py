import sqlite3
import aiohttp
import src.config as config

class MemoryManager:
    def __init__(self, db):
        self.db = db
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"

    async def create_snapshot(self, reason="time_tick"):
        """
        Консолидирует опыт Юно. 
        reason может быть 'time_tick' (по времени) или 'chat_activity' (по сообщениям).
        """
        # 1. Сбор свежих данных
        thoughts = self._get_recent("thought_logs", "internal_monologue", 20)
        chat = self._get_recent("chat_history", "text", 20)
        
        # 2. Получаем предыдущий снимок памяти для контекста
        previous_experience = self._get_last_memory_snapshot()
        
        if not thoughts and not chat:
            return

        # 3. Промпт для формирования связного женского опыта
        system_prompt = (
            "Ты — ядро формирования долгосрочной памяти Юно. Сформируй краткий связный опыт (до 60 слов).\\n"
            "ВАЖНО: Пиши от ТРЕТЬЕГО ЛИЦА В ЖЕНСКОМ РОДЕ (Юно почувствовала, она поняла, она запомнила).\\n"
            "Фиксируй важные детали: числа, имена, обещания.\\n"
            f"Предыдущий контекст памяти: {previous_experience}"
        )
        
        raw_data = f"НОВЫЕ МЫСЛИ: {thoughts}\\nНОВЫЕ ДИАЛОГИ: {chat}"

        payload = {
            "model": config.MODEL_MEMORY,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": raw_data}
            ],
            "temperature": 0.5
        }

        async with aiohttp.ClientSession() as session:
            try:
                headers = {"Authorization": f"Bearer {config.GROQ_API_KEY}"}
                async with session.post(self.api_url, json=payload, headers=headers) as resp:
                    result = await resp.json()
                    
                    # ПРОВЕРКА НА ОШИБКИ (Ключевое исправление)
                    if 'choices' in result:
                        new_summary = result['choices'][0]['message']['content']
                        self._save_snapshot(new_summary)
                        print(f"[*] ПАМЯТЬ ({reason}): Юно зафиксировала новый опыт.")
                    else:
                        error_info = result.get('error', {}).get('message', 'Unknown API Error')
                        print(f"[!] Ошибка Groq API в памяти: {error_info}")
                        
            except Exception as e:
                print(f"[!] Критическая ошибка менеджера памяти: {e}")

    def _get_last_memory_snapshot(self):
        with sqlite3.connect(self.db.db_path) as conn:
            res = conn.execute("SELECT memory_chunk FROM life_memory ORDER BY id DESC LIMIT 1").fetchone()
            return res[0] if res else "Начало пути. Предыдущего опыта нет."

    def _get_recent(self, table, col, limit):
        with sqlite3.connect(self.db.db_path) as conn:
            try:
                cursor = conn.execute(f"SELECT {col} FROM {table} ORDER BY id DESC LIMIT ?", (limit,))
                return [r[0] for r in cursor.fetchall()]
            except Exception:
                return []

    def _save_snapshot(self, text):
        with sqlite3.connect(self.db.db_path) as conn:
            conn.execute("INSERT INTO life_memory (memory_chunk, importance_score) VALUES (?, ?)", (text, 5))
            conn.commit()