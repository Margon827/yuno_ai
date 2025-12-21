import asyncio
import random  # Добавляем для случайных значений
from src.database import YunoDatabase
import src.config as config

class WorldEngine:
    def __init__(self, db: YunoDatabase):
        self.db = db
        self.is_running = True

    async def run(self):
        """Основной жизненный цикл."""
        print("Двигатель мира запущен в режиме динамических изменений...")
        while self.is_running:
            current_state = self.db.get_current_state()
            
            if current_state:
                # Генерируем изменения на основе рандома и конфига
                new_changes = self.calculate_passive_decay(current_state)
                self.db.update_state(new_changes)
            
            await asyncio.sleep(config.TICK_INTERVAL)

    def calculate_passive_decay(self, state: dict) -> dict:
        """Вычисляет изменения, используя диапазоны из конфига."""
        updates = {}

        # Проходимся по всем настроенным диапазонам в конфиге
        for param, (min_val, max_val) in config.PASSIVE_DECAY_RANGES.items():
            if param in state:
                # Генерируем случайное число в заданных пределах
                change = random.uniform(min_val, max_val)
                # Обновляем значение, ограничивая его максимумом в 100
                updates[param] = min(100.0, state[param] + change)

        # Логика возвращения настроения к нейтральному (50.0)
        # Если радость выше 50 — падает, если ниже — растет.
        current_hap = state.get('happiness', 50.0)
        rec_change = random.uniform(*config.RECOVERY_SPEED)
        
        if current_hap > 50.5:
            updates['happiness'] = current_hap - rec_change
        elif current_hap < 49.5:
            updates['happiness'] = current_hap + rec_change

        return updates

    def stop(self):
        self.is_running = False