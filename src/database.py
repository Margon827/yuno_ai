import sqlite3
import os
from datetime import datetime

class YunoDatabase:
    def __init__(self, db_path="data/yuno.db"):
        self.db_path = db_path
        # Создаем папку data, если её нет, чтобы не было ошибки при создании файла базы
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.init_db()

    def init_db(self):
        """Создает таблицы, если они еще не существуют."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # ТАБЛИЦА СОСТОЯНИЯ (Теперь 33 параметра вместе с отношениями)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS yuno_state (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    
                    -- Физиология
                    hunger REAL DEFAULT 50.0, 
                    thirst REAL DEFAULT 50.0, 
                    fatigue REAL DEFAULT 20.0, 
                    sleepiness REAL DEFAULT 10.0, 
                    bladder REAL DEFAULT 0.0, 
                    hygiene REAL DEFAULT 100.0, 
                    health_index REAL DEFAULT 100.0,
                    
                    -- Эмоции и менталка
                    anxiety REAL DEFAULT 20.0, 
                    loneliness REAL DEFAULT 50.0, 
                    happiness REAL DEFAULT 50.0, 
                    melancholy REAL DEFAULT 10.0, 
                    irritation REAL DEFAULT 0.0, 
                    boredom REAL DEFAULT 30.0, 
                    excitement REAL DEFAULT 0.0, 
                    fear REAL DEFAULT 0.0, 
                    shame REAL DEFAULT 0.0, 
                    stress_level REAL DEFAULT 20.0, 
                    trust REAL DEFAULT 50.0,
                    
                    -- Социальные параметры
                    affection REAL DEFAULT 10.0,
                    loyalty REAL DEFAULT 50.0,
                    jealousy REAL DEFAULT 0.0,
                    
                    -- Остальные параметры до 32...
                    libido REAL DEFAULT 10.0,
                    energy REAL DEFAULT 80.0,
                    focus REAL DEFAULT 50.0,
                    stability REAL DEFAULT 70.0,
                    creativity REAL DEFAULT 50.0,
                    empathy REAL DEFAULT 60.0,
                    confidence REAL DEFAULT 50.0,
                    curiosity REAL DEFAULT 40.0,
                    willpower REAL DEFAULT 60.0,
                    
                    -- СТАТУС ОТНОШЕНИЙ (Текстовый маркер)
                    user_relationship TEXT DEFAULT 'незнакомы'
                )
            ''')

            # ТАБЛИЦА МЫСЛЕЙ (Логи подсознания)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS thought_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    internal_monologue TEXT,
                    dominant_need TEXT
                )
            ''')

            # ТАБЛИЦА ДОЛГОСРОЧНОЙ ПАМЯТИ
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS life_memory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    memory_chunk TEXT,
                    importance_score INTEGER
                )
            ''')

            # ТАБЛИЦА ИСТОРИИ ЧАТА
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    is_user INTEGER,
                    text TEXT
                )
            ''')

            # Проверка начальной записи (чтобы всегда была хотя бы одна строка для update)
            cursor.execute("SELECT COUNT(*) FROM yuno_state")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO yuno_state (id, user_relationship) VALUES (1, 'незнакомы')")
            
            conn.commit()

    def get_current_state(self):
        """Достает последние значения всех параметров в виде словаря."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row # Чтобы обращаться к колонкам по именам
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM yuno_state ORDER BY id DESC LIMIT 1")
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_state(self, updates: dict):
        """Принимает словарь изменений {"hunger": 55.2} и обновляет базу."""
        if not updates: return
        
        # Динамически формируем SQL запрос на основе переданных ключей
        cols = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values())
        
        with sqlite3.connect(self.db_path) as conn:
            # Обновляем самую свежую запись по ID (так надежнее, чем по timestamp)
            conn.execute(f"UPDATE yuno_state SET {cols}, timestamp = CURRENT_TIMESTAMP WHERE id = (SELECT MAX(id) FROM yuno_state)", values)
            conn.commit()