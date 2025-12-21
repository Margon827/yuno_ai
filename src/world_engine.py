import asyncio
import random
import os
import csv
from datetime import datetime
import src.config as config
from src.database import YunoDatabase

class WorldEngine:
    def __init__(self, db: YunoDatabase):
        self.db = db
        self.is_running = True
        # Путь к файлу логов
        self.log_file = "logs/yuno_parameters.csv"
        # Создаем папку для логов, если её нет
        os.makedirs("logs", exist_ok=True)

    async def run(self):
        print("Двигатель мира запущен с системой логирования...")
        while self.is_running:
            state = self.db.get_current_state()
            if state:
                # 1. Вычисляем изменения
                updated_values = self.calculate_passive_decay(state)
                # 2. Сохраняем в БД
                self.db.update_state(updated_values)
                
                # 3. ЛОГИРОВАНИЕ: берем актуальное состояние после обновления
                full_current_state = self.db.get_current_state()
                self.log_to_csv(full_current_state)
            
            await asyncio.sleep(config.TICK_INTERVAL)

    def log_to_csv(self, state: dict):
        """Записывает все 32 параметра в CSV файл."""
        file_exists = os.path.isfile(self.log_file)
        
        with open(self.log_file, mode='a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=state.keys())
            
            # Если файл новый, записываем "шапку" (названия колонок)
            if not file_exists:
                writer.writeheader()
            
            # Записываем текущую строку состояния
            writer.writerow(state)

    def calculate_passive_decay(self, state: dict) -> dict:
        """Математика изменения параметров из конфига."""
        updates = {}
        for param, (min_val, max_val) in config.PASSIVE_DECAY_RANGES.items():
            if param in state:
                change = random.uniform(min_val, max_val)
                updates[param] = max(0.0, min(100.0, state[param] + change))

        # Возврат эмоций к 50.0
        for mood in ['happiness', 'melancholy', 'anxiety', 'loneliness']:
            if mood in state and mood not in updates:
                current_val = state[mood]
                recovery = random.uniform(*config.RECOVERY_SPEED)
                if current_val > 50.5:
                    updates[mood] = current_val - recovery
                elif current_val < 49.5:
                    updates[mood] = current_val + recovery
        return updates

    def stop(self):
        self.is_running = False