import asyncio
import sys
import os
import signal
import multiprocessing
import sqlite3

# Исправление путей
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database import YunoDatabase
from src.world_engine import WorldEngine
from src.subconscious import Subconscious
from src.memory_manager import MemoryManager
from src.bot import YunoBot
import src.config as config

def run_bot():
    """Процесс Telegram бота."""
    db = YunoDatabase()
    bot = YunoBot(db)
    asyncio.run(bot.run())

async def life_task():
    """Основной цикл жизни Юно."""
    db = YunoDatabase()
    engine = WorldEngine(db)
    sub = Subconscious(db)
    mem = MemoryManager(db)
    
    # Запускаем биологический двигатель (изменение параметров)
    asyncio.create_task(engine.run())
    
    tick = 0
    # Отслеживание сообщений для триггера памяти
    last_processed_chat_id = 0
    
    # Инициализируем последнее ID сообщения, чтобы не сжимать старое при старте
    with sqlite3.connect(db.db_path) as conn:
        res = conn.execute("SELECT MAX(id) FROM chat_history").fetchone()
        last_processed_chat_id = res[0] if res and res[0] else 0

    print("--- Система жизни Юно запущена ---")

    while True:
        # 1. Подсознание думает каждую минуту
        await sub.think()
        tick += 1
        
        # 2. ТРИГГЕР ПО ВРЕМЕНИ (раз в 20 тиков)
        if tick >= 20:
            await mem.create_snapshot(reason="time_tick")
            tick = 0
            
        # 3. ТРИГГЕР ПО АКТИВНОСТИ (раз в 10 сообщений пользователя)
        with sqlite3.connect(db.db_path) as conn:
            res = conn.execute(
                "SELECT COUNT(*), MAX(id) FROM chat_history WHERE is_user = 1 AND id > ?", 
                (last_processed_chat_id,)
            ).fetchone()
            
            new_msgs_count = res[0] if res else 0
            current_max_id = res[1] if res else None
            
            if new_msgs_count >= 10:
                await mem.create_snapshot(reason="chat_activity")
                last_processed_chat_id = current_max_id
        
        await asyncio.sleep(config.TICK_INTERVAL)

def run_life():
    """Процесс жизненного цикла."""
    asyncio.run(life_task())

if __name__ == "__main__":
    p_bot = multiprocessing.Process(target=run_bot)
    p_life = multiprocessing.Process(target=run_life)

    def stop(sig, frame):
        print("\n[!] Остановка Юно...")
        p_bot.terminate()
        p_life.terminate()
        os._exit(0)

    signal.signal(signal.SIGINT, stop)
    
    p_bot.start()
    p_life.start()