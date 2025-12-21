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
            
            # ТАБЛИЦА СОСТОЯНИЯ: Здесь хранятся все 32 числовых параметра Юно
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS yuno_state (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    
                    -- 1. Физиологический слой [cite: 1]
                    hunger REAL DEFAULT 50.0,       -- Голод
                    thirst REAL DEFAULT 50.0,       -- Жажда
                    fatigue REAL DEFAULT 20.0,      -- Усталость тела
                    sleepiness REAL DEFAULT 10.0,   -- Сонливость
                    bladder REAL DEFAULT 0.0,       -- Нужда
                    hygiene REAL DEFAULT 100.0,     -- Гигиена (от 100 вниз)
                    health_index REAL DEFAULT 100.0, -- Общее самочувствие
                    
                    -- 2. Эмоциональный фон [cite: 1]
                    anxiety REAL DEFAULT 20.0,      -- Тревожность
                    loneliness REAL DEFAULT 50.0,   -- Одиночество
                    happiness REAL DEFAULT 50.0,    -- Радость
                    melancholy REAL DEFAULT 10.0,   -- Грусть
                    irritation REAL DEFAULT 0.0,    -- Раздражение
                    boredom REAL DEFAULT 30.0,      -- Скука
                    excitement REAL DEFAULT 0.0,    -- Возбуждение/Предвкушение
                    fear REAL DEFAULT 0.0,          -- Страх
                    shame REAL DEFAULT 0.0,         -- Стыд
                    stress_level REAL DEFAULT 10.0, -- Уровень стресса
                    
                    -- 3. Социально-динамические (Отношение к тебе) [cite: 1]
                    trust REAL DEFAULT 50.0,        -- Доверие
                    affection REAL DEFAULT 50.0,    -- Привязанность
                    resentment REAL DEFAULT 0.0,    -- Обида
                    loyalty REAL DEFAULT 50.0,      -- Верность
                    fear_of_loss REAL DEFAULT 30.0, -- Страх потери
                    shyness REAL DEFAULT 50.0,      -- Стеснительность
                    
                    -- 4. Когнитивные и волевые 
                    focus REAL DEFAULT 80.0,        -- Концентрация
                    willpower REAL DEFAULT 100.0,   -- Сила воли
                    curiosity REAL DEFAULT 70.0,    -- Любопытство
                    confusion REAL DEFAULT 0.0,     -- Запутанность
                    inspiration REAL DEFAULT 20.0,  -- Вдохновение
                    
                    -- 5. Константные черты (Темперамент) [cite: 2]
                    introversion REAL DEFAULT 70.0,
                    neuroticism REAL DEFAULT 40.0,
                    empathy_capacity REAL DEFAULT 80.0
                )
            ''')

            # ТАБЛИЦА ПАМЯТИ: Сюда зона памяти будет записывать суммаризации [cite: 1]
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS life_memory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    memory_chunk TEXT,      -- Краткий пересказ событий
                    importance_score INTEGER -- Важность воспоминания
                )
            ''')

            # Проверяем, есть ли уже данные. Если нет — создаем первую строку.
            cursor.execute("SELECT COUNT(*) FROM yuno_state")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO yuno_state (id) VALUES (1)")
            
            conn.commit()

    def get_current_state(self):
        """Достает последние значения всех параметров в виде словаря."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row # Чтобы обращаться к колонкам по именам
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM yuno_state ORDER BY timestamp DESC LIMIT 1")
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_state(self, updates: dict):
        """Принимает словарь изменений {"hunger": 55.2} и обновляет базу."""
        if not updates: return
        
        # Динамически формируем SQL запрос на основе переданных ключей
        cols = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values())
        
        with sqlite3.connect(self.db_path) as conn:
            # Обновляем самую свежую запись
            conn.execute(f"UPDATE yuno_state SET {cols}, timestamp = CURRENT_TIMESTAMP WHERE id = (SELECT MAX(id) FROM yuno_state)", values)
            conn.commit()