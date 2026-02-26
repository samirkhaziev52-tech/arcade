import arcade
import random
import os

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Робо-Битва: Сборка и Сражение"

# Константы для фаз игры
PHASE_BUILD = "build"
PHASE_BATTLE = "battle"


class RobotPart:
    """Класс детали робота"""

    def __init__(self, x, y, part_type):
        self.x = x
        self.y = y
        self.type = part_type  # "weapon", "armor", "engine"
        self.radius = 15
        self.speed = random.uniform(1.0, 3.0)  # Скорость падения
        self.color = {
            "weapon": arcade.color.RED,
            "armor": arcade.color.BLUE,
            "engine": arcade.color.GREEN
        }[part_type]

    def draw(self):
        """Отрисовка детали"""
        arcade.draw_circle_filled(self.x, self.y, self.radius, self.color)

    def update(self):
        """Обновление позиции детали"""
        self.y -= self.speed  # Падение вниз
        # Если упала за экран - вернуть наверх
        if self.y < -20:
            self.y = SCREEN_HEIGHT + 20
            self.x = random.randint(30, SCREEN_WIDTH - 30)


class GameWindow(arcade.Window):
    """Главное окно игры"""

    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)

        # Установим рабочую директорию для картинок
        file_path = os.path.dirname(os.path.abspath(__file__))
        os.chdir(file_path)

        # Состояние игры
        self.phase = PHASE_BUILD
        self.build_time = 30  # секунд на сборку
        self.battle_time = 60  # секунд на битву

        # Игровые объекты
        self.player_sprite = None
        self.enemy_sprite = None
        self.parts = []
        self.bullets = []

        # Счетчики
        self.time_left = 0
        self.score = 0

        # Характеристики
        self.weapons = 0
        self.armor = 0
        self.engines = 0

        # Здоровье
        self.player_health = 100
        self.enemy_health = 100

        # Управление
        self.left_pressed = False
        self.right_pressed = False
        self.can_shoot = True
        self.shoot_cooldown = 0

        # Загрузка спрайтов
        self.load_sprites()

        # Запуск игры
        self.setup()

    def load_sprites(self):
        """Загрузка или создание спрайтов"""
        try:
            # Пробуем загрузить картинки
            self.player_sprite = arcade.Sprite("player.png", 1.0)
        except:
            # Если нет картинки - создаем простой спрайт
            self.player_sprite = arcade.SpriteSolidColor(60, 80, arcade.color.BLUE)

        try:
            self.enemy_sprite = arcade.Sprite("enemy.png", 1.0)
        except:
            self.enemy_sprite = arcade.SpriteSolidColor(60, 80, arcade.color.RED)

    def setup(self):
        """Настройка начального состояния"""
        self.phase = PHASE_BUILD
        self.time_left = self.build_time
        self.parts = []
        self.bullets = []
        self.score = 0
        self.weapons = 0
        self.armor = 0
        self.engines = 0
        self.player_health = 100
        self.enemy_health = 100

        # Позиции спрайтов
        self.player_sprite.center_x = SCREEN_WIDTH // 2
        self.player_sprite.center_y = 100

        self.enemy_sprite.center_x = SCREEN_WIDTH // 2
        self.enemy_sprite.center_y = SCREEN_HEIGHT - 100

        # Создаем начальные детали
        self.create_parts(8)

    def create_parts(self, count):
        """Создать детали для сбора"""
        for _ in range(count):
            part_type = random.choice(["weapon", "armor", "engine"])
            x = random.randint(50, SCREEN_WIDTH - 50)
            y = random.randint(SCREEN_HEIGHT, SCREEN_HEIGHT + 100)  # Начинаем выше экрана
            self.parts.append(RobotPart(x, y, part_type))

    def start_battle(self):
        """Начать фазу битвы"""
        print(f"Начинаем битву! Оружия: {self.weapons}, Броня: {self.armor}, Двигатели: {self.engines}")
        self.phase = PHASE_BATTLE
        self.time_left = self.battle_time

        # Рассчитываем характеристики
        self.player_health = 100 + self.armor * 15
        self.enemy_health = 100
        self.can_shoot = True

        # Очищаем детали
        self.parts = []
        self.bullets = []

        print(f"Здоровье игрока: {self.player_health}")

    def on_draw(self):
        """Отрисовка игры"""
        arcade.start_render()

        # Фон
        arcade.set_background_color(arcade.color.DARK_SLATE_GRAY)

        if self.phase == PHASE_BUILD:
            self.draw_build_phase()
        else:
            self.draw_battle_phase()

        # Интерфейс
        self.draw_ui()

    def draw_build_phase(self):
        """Отрисовка фазы сборки"""
        # Детали для сбора
        for part in self.parts:
            part.draw()

        # Игрок
        self.player_sprite.draw()

        # Отображение собранных деталей
        arcade.draw_text(
            f"Оружия: {self.weapons}",
            10, SCREEN_HEIGHT - 30,
            arcade.color.WHITE, 16
        )
        arcade.draw_text(
            f"Броня: {self.armor}",
            10, SCREEN_HEIGHT - 50,
            arcade.color.WHITE, 16
        )
        arcade.draw_text(
            f"Двигатели: {self.engines}",
            10, SCREEN_HEIGHT - 70,
            arcade.color.WHITE, 16
        )

    def draw_battle_phase(self):
        """Отрисовка фазы битвы"""
        # Игрок
        self.player_sprite.draw()

        # Враг
        self.enemy_sprite.draw()

        # Пули
        for bullet in self.bullets:
            arcade.draw_circle_filled(
                bullet[0], bullet[1], 6, arcade.color.YELLOW
            )

    def draw_ui(self):
        """Отрисовка интерфейса"""
        # Время
        arcade.draw_text(
            f"Время: {int(self.time_left)}",
            SCREEN_WIDTH - 150,
            SCREEN_HEIGHT - 30,
            arcade.color.WHITE,
            20
        )

        # Фаза игры
        phase_text = "Сборка робота" if self.phase == PHASE_BUILD else "БИТВА!"
        arcade.draw_text(
            phase_text,
            SCREEN_WIDTH // 2 - 100,
            SCREEN_HEIGHT - 30,
            arcade.color.YELLOW if self.phase == PHASE_BUILD else arcade.color.RED,
            24
        )

        # Счет
        arcade.draw_text(
            f"Счет: {self.score}",
            10, 20,
            arcade.color.WHITE, 18
        )

        # Здоровье в битве
        if self.phase == PHASE_BATTLE:
            # Полоска здоровья игрока
            arcade.draw_text(
                "Игрок:",
                10, SCREEN_HEIGHT - 30,
                arcade.color.GREEN, 16
            )
            arcade.draw_rectangle_filled(
                100, SCREEN_HEIGHT - 25,
                self.player_health, 10,
                arcade.color.GREEN
            )
            arcade.draw_rectangle_outline(
                100, SCREEN_HEIGHT - 25,
                200, 10,
                arcade.color.WHITE
            )

            # Полоска здоровья врага
            arcade.draw_text(
                "Враг:",
                10, SCREEN_HEIGHT - 50,
                arcade.color.RED, 16
            )
            arcade.draw_rectangle_filled(
                100, SCREEN_HEIGHT - 45,
                self.enemy_health, 10,
                arcade.color.RED
            )
            arcade.draw_rectangle_outline(
                100, SCREEN_HEIGHT - 45,
                200, 10,
                arcade.color.WHITE
            )

        # Инструкции
        if self.phase == PHASE_BUILD:
            arcade.draw_text(
                "Собирайте падающие детали (красные, синие, зеленые)",
                10, 50,
                arcade.color.LIGHT_GRAY, 14
            )
            arcade.draw_text(
                "Управление: стрелки влево/вправо",
                10, 30,
                arcade.color.LIGHT_GRAY, 14
            )
        else:
            arcade.draw_text(
                "Стреляйте: ПРОБЕЛ | Движение: стрелки",
                10, 80,
                arcade.color.LIGHT_GRAY, 14
            )
            arcade.draw_text(
                f"Урон: {10 + self.weapons * 5} | Скорость: {5 + self.engines * 2}",
                10, 60,
                arcade.color.LIGHT_GRAY, 14
            )

    def update(self, delta_time):
        """Обновление игры"""
        # Обновление времени
        self.time_left -= delta_time

        if self.time_left <= 0:
            if self.phase == PHASE_BUILD:
                self.start_battle()
            else:
                # Конец игры
                print("Конец битвы! Начинаем заново.")
                self.setup()
            return

        # Обновление перезарядки выстрела
        if not self.can_shoot:
            self.shoot_cooldown -= delta_time
            if self.shoot_cooldown <= 0:
                self.can_shoot = True

        if self.phase == PHASE_BUILD:
            self.update_build_phase(delta_time)
        else:
            self.update_battle_phase(delta_time)

    def update_build_phase(self, delta_time):
        """Обновление фазы сборки"""
        # Обновляем детали (заставляем их падать)
        for part in self.parts:
            part.update()

        # Движение робота
        speed = 5
        if self.left_pressed and self.player_sprite.center_x > 30:
            self.player_sprite.center_x -= speed
        if self.right_pressed and self.player_sprite.center_x < SCREEN_WIDTH - 30:
            self.player_sprite.center_x += speed

        # Проверка сбора деталей
        for part in self.parts[:]:
            # Простая проверка столкновения
            dx = part.x - self.player_sprite.center_x
            dy = part.y - self.player_sprite.center_y
            distance = (dx * dx + dy * dy) ** 0.5

            if distance < 35:  # Расстояние сбора
                # Добавляем деталь
                if part.type == "weapon":
                    self.weapons += 1
                elif part.type == "armor":
                    self.armor += 1
                elif part.type == "engine":
                    self.engines += 1

                self.parts.remove(part)
                self.score += 10

                # Добавляем новую деталь взамен собранной
                new_part_type = random.choice(["weapon", "armor", "engine"])
                new_x = random.randint(50, SCREEN_WIDTH - 50)
                new_y = SCREEN_HEIGHT + 20
                self.parts.append(RobotPart(new_x, new_y, new_part_type))

    def update_battle_phase(self, delta_time):
        """Обновление фазы битвы"""
        # Движение игрока
        speed = 5 + self.engines * 1.5  # Двигатели увеличивают скорость
        if self.left_pressed and self.player_sprite.center_x > 30:
            self.player_sprite.center_x -= speed
        if self.right_pressed and self.player_sprite.center_x < SCREEN_WIDTH - 30:
            self.player_sprite.center_x += speed

        # Движение пуль
        for bullet in self.bullets[:]:
            bullet[1] += 8  # Движение вверх

            # Проверка попадания во врага
            if (abs(bullet[0] - self.enemy_sprite.center_x) < 30 and
                    abs(bullet[1] - self.enemy_sprite.center_y) < 40):
                damage = 10 + self.weapons * 5  # Оружие увеличивают урон
                self.enemy_health -= damage
                self.bullets.remove(bullet)

                if self.enemy_health <= 0:
                    self.score += 150
                    self.enemy_health = 100  # Респавн
                    print("Враг уничтожен! +150 очков")

            # Удаление пуль за экраном
            if bullet[1] > SCREEN_HEIGHT + 20:
                self.bullets.remove(bullet)

        # Движение врага (немного умнее)
        if random.random() < 0.02:  # 2% шанс сменить направление
            self.enemy_sprite.change_x = random.uniform(-3, 3)

        self.enemy_sprite.center_x += self.enemy_sprite.change_x

        # Не даем врагу выйти за экран
        if self.enemy_sprite.center_x < 40:
            self.enemy_sprite.center_x = 40
            self.enemy_sprite.change_x *= -1
        if self.enemy_sprite.center_x > SCREEN_WIDTH - 40:
            self.enemy_sprite.center_x = SCREEN_WIDTH - 40
            self.enemy_sprite.change_x *= -1

    def on_key_press(self, key, modifiers):
        """Обработка нажатия клавиш"""
        if key == arcade.key.LEFT:
            self.left_pressed = True
        elif key == arcade.key.RIGHT:
            self.right_pressed = True
        elif key == arcade.key.SPACE and self.phase == PHASE_BATTLE and self.can_shoot:
            # Стрельба с перезарядкой
            fire_rate = 0.3 - min(self.engines * 0.05, 0.25)  # Двигатели увеличивают скорострельность
            self.bullets.append([self.player_sprite.center_x,
                                 self.player_sprite.center_y + 40])
            self.can_shoot = False
            self.shoot_cooldown = fire_rate

    def on_key_release(self, key, modifiers):
        """Обработка отпускания клавиш"""
        if key == arcade.key.LEFT:
            self.left_pressed = False
        elif key == arcade.key.RIGHT:
            self.right_pressed = False


def main():
    """Запуск игры"""
    window = GameWindow()
    arcade.run()


if __name__ == "__main__":
    main()