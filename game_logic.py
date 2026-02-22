import random
from PIL import Image, ImageDraw
import os


class MinecraftGame:
    def __init__(self):
        self.world = None
        self.heights = None
        self.player_x = 0
        self.player_y = 0
        self.inventory = {'coal': 0, 'iron': 0, 'gold': 0, 'diamond': 0}
        self.world_width = 31
        self.game_active = False

    def generate_world(self, width=31, min_height=4, max_height=14):
        """Генерирует новый мир"""
        width = max(10, min(50, width))
        min_height = max(2, min(8, min_height))
        max_height = max(4, min(20, max_height))

        if min_height >= max_height:
            min_height = max_height - 2
            if min_height < 2:
                min_height = 2

        self.world = []
        self.heights = []
        self.world_width = width

        prev_height = random.randint(6, 9)

        for col in range(width):
            if col % 3 == 0:
                change = random.randint(-2, 2)
            else:
                change = random.randint(-1, 1)

            height = prev_height + change
            height = max(min_height, min(height, max_height))
            prev_height = height
            self.heights.append(height)

            column = []
            for row in range(height):
                if row == height - 1:
                    block_type = "grass"
                elif row >= height - 3:
                    if random.random() < 0.05:
                        block_type = "coal"
                    else:
                        block_type = "dirt"
                else:
                    depth_ratio = row / height
                    rand = random.random()

                    if rand < 0.15:
                        block_type = "coal"
                    elif rand < 0.25 and depth_ratio > 0.3:
                        block_type = "iron"
                    elif rand < 0.30 and depth_ratio > 0.5:
                        block_type = "gold"
                    elif rand < 0.33 and depth_ratio > 0.7:
                        block_type = "diamond"
                    else:
                        block_type = "stone"

                column.append(block_type)
            self.world.append(column)

        # Ставим игрока в центр на поверхность
        self.player_x = width // 2
        self.player_y = self.heights[width // 2] - 1
        self.game_active = True
        self.inventory = {'coal': 0, 'iron': 0, 'gold': 0, 'diamond': 0}

        return True

    def can_move_to(self, new_x, new_y):
        """Проверяет возможность перемещения"""
        if new_x < 0 or new_x >= self.world_width:
            return False, "Край мира!"

        if new_y < 0:
            return False, "Нельзя провалиться под землю!"

        if new_y >= len(self.world[new_x]):
            return False, "Там слишком высоко!"

        return True, "Можно идти"

    def move(self, direction):
        """Перемещает игрока"""
        if not self.game_active:
            return False, "Игра не активна"

        new_x, new_y = self.player_x, self.player_y

        if direction == "up":
            new_y += 1
        elif direction == "down":
            new_y -= 1
        elif direction == "left":
            new_x -= 1
        elif direction == "right":
            new_x += 1

        can_move, message = self.can_move_to(new_x, new_y)
        if can_move:
            self.player_x, self.player_y = new_x, new_y
            return True, f"Переместился {direction}"
        else:
            return False, message

    def mine(self):
        """Добыча блока под игроком"""
        if not self.game_active:
            return False, "Игра не активна"

        if self.player_y == 0:
            return False, "Нельзя копать под собой на дне мира!"

        x, y = self.player_x, self.player_y
        block_below = self.world[x][y - 1]

        ore_names = {
            "coal": "Уголь",
            "iron": "Железо",
            "gold": "Золото",
            "diamond": "Алмаз"
        }

        if block_below in ore_names:
            self.inventory[block_below] += 1
            self.world[x].pop(y - 1)
            self.player_y -= 1
            return True, f"Добыл {ore_names[block_below]}!"
        elif block_below in ["dirt", "stone", "grass"]:
            self.world[x].pop(y - 1)
            self.player_y -= 1
            return True, "Раскопал блок!"
        else:
            return False, "Здесь нечего добывать!"

    def get_game_state(self):
        """Возвращает текущее состояние игры"""
        return {
            'player_x': self.player_x,
            'player_y': self.player_y,
            'inventory': self.inventory,
            'world_width': self.world_width,
            'heights': self.heights,
            'game_active': self.game_active,
            'current_block': self.world[self.player_x][self.player_y] if self.game_active else None
        }


# Глобальный словарь для хранения игр пользователей
user_games = {}


def get_user_game(user_id):
    """Получает или создает игру для пользователя"""
    if user_id not in user_games:
        user_games[user_id] = MinecraftGame()
    return user_games[user_id]