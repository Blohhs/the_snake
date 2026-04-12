"""
Модуль с реализацией игры «Змейка» на Pygame.

Змейка движется по полю, собирает яблоки и увеличивается в длину.
При столкновении с собой игра начинается заново.
"""

import pygame
import random


# Константы размеров
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета
BOARD_BACKGROUND_COLOR = (128, 0, 128)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

# Скорость игры
SPEED = 5

# Инициализация Pygame
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """
    Базовый класс для всех игровых объектов.

    Атрибуты:
        position (tuple): Позиция объекта на игровом поле (x, y).
        body_color (tuple): RGB-цвет объекта.
    """

    def __init__(self, position=None, body_color=None):
        """
        Инициализация базового игрового объекта.

        Args:
            position (tuple, optional): Начальная позиция объекта.
            body_color (tuple, optional): Цвет объекта.
        """
        if position is None:
            # Центр экрана, приведённый к сетке
            self.position = (
                (SCREEN_WIDTH // 2 // GRID_SIZE) * GRID_SIZE,
                (SCREEN_HEIGHT // 2 // GRID_SIZE) * GRID_SIZE
            )
        else:
            self.position = position
        self.body_color = body_color

    def draw(self, surface):
        """
        Абстрактный метод для отрисовки объекта.

        Args:
            surface: Поверхность Pygame для отрисовки.
        """
        pass


class Apple(GameObject):
    """Класс яблока, которое может съесть змейка."""

    def __init__(self, snake_positions=None):
        """
        Инициализация яблока.

        Args:
            snake_positions (list, optional): Список координат змейки,
                чтобы яблоко не появилось на ней.
        """
        super().__init__(body_color=APPLE_COLOR)
        self.snake_positions = snake_positions
        self.randomize_position()

    def randomize_position(self):
        """
        Устанавливает случайную позицию для яблока в пределах игрового поля.
        Если передан список занятых позиций, яблоко не будет появляться на них.
        """
        while True:
            # Генерируем случайные координаты, кратные размеру сетки
            x = random.randint(0, GRID_WIDTH - 1) * GRID_SIZE
            y = random.randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            new_position = (x, y)

            # Проверяем, не занята ли позиция змейкой
            if self.snake_positions and new_position in self.snake_positions:
                continue  # Если занята, генерируем заново
            self.position = new_position
            break

    def draw(self, surface):
        """
        Отрисовывает яблоко на игровой поверхности.

        Args:
            surface: Поверхность Pygame для отрисовки.
        """
        rect = pygame.Rect(
            (self.position[0], self.position[1]),
            (GRID_SIZE, GRID_SIZE)
        )
        pygame.draw.rect(surface, self.body_color, rect)
        pygame.draw.rect(surface, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс змейки, управляемой игроком."""

    def __init__(self):
        """Инициализация змейки в начальном состоянии."""
        self.length = 1  # Длина змейки (количество сегментов)
        # Список позиций всех сегментов змейки
        self.positions = [self._get_center_position()]
        self.direction = RIGHT  # Текущее направление движения
        # Следующее направление (после нажатия клавиши)
        self.next_direction = None
        self.last = None  # Последний сегмент (для затирания следа)
        super().__init__(position=self.positions[0], body_color=SNAKE_COLOR)

    def _get_center_position(self):
        """
        Возвращает центральную позицию экрана, приведённую к сетке.

        Returns:
            tuple: Координаты центра (x, y).
        """
        return (
            (SCREEN_WIDTH // 2 // GRID_SIZE) * GRID_SIZE,
            (SCREEN_HEIGHT // 2 // GRID_SIZE) * GRID_SIZE
        )

    def update_direction(self):
        """
        Обновляет направление движения змейки.
        Новое направление применяется только если оно не противоположно текущему.
        """
        if self.next_direction:
            # Запрещаем движение в противоположном направлении
            if self.next_direction == UP and self.direction != DOWN:
                self.direction = self.next_direction
            elif self.next_direction == DOWN and self.direction != UP:
                self.direction = self.next_direction
            elif self.next_direction == LEFT and self.direction != RIGHT:
                self.direction = self.next_direction
            elif self.next_direction == RIGHT and self.direction != LEFT:
                self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """
        Обновляет позицию змейки: добавляет новую голову и,
        если длина не увеличилась, удаляет хвост.
        Реализована телепортация через границы поля.
        """
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        # Вычисляем новую позицию головы с телепортацией через границы
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT
        )

        # Вставляем новую голову в начало списка
        self.positions.insert(0, new_head)

        # Если длина змейки превышает максимальную, удаляем хвост
        if len(self.positions) > self.length:
            self.last = self.positions.pop()  # Запоминаем удалённый сегмент
        else:
            self.last = None  # Если длина увеличилась, хвост не удаляем

    def get_head_position(self):
        """
        Возвращает позицию головы змейки.

        Returns:
            tuple: Координаты головы (x, y).
        """
        return self.positions[0]

    def reset(self):
        """
        Сбрасывает змейку в начальное состояние после столкновения с собой.
        """
        self.length = 1
        self.positions = [self._get_center_position()]
        # Выбираем случайное начальное направление
        self.direction = random.choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def draw(self, surface):
        """
        Отрисовывает змейку на игровой поверхности.
        Затирает след последнего сегмента, если он был удалён.

        Args:
            surface: Поверхность Pygame для отрисовки.
        """
        # Отрисовываем все сегменты, кроме головы (если нужно разное
        # оформление)
        for position in self.positions:
            rect = pygame.Rect(
                (position[0], position[1]),
                (GRID_SIZE, GRID_SIZE)
            )
            pygame.draw.rect(surface, self.body_color, rect)
            pygame.draw.rect(surface, BORDER_COLOR, rect, 1)

        # Затираем след последнего сегмента
        if self.last:
            last_rect = pygame.Rect(
                (self.last[0], self.last[1]),
                (GRID_SIZE, GRID_SIZE)
            )
            pygame.draw.rect(surface, BOARD_BACKGROUND_COLOR, last_rect)


def handle_keys(snake):
    """
    Обрабатывает нажатия клавиш для изменения направления движения змейки.

    Args:
        snake (Snake): Объект змейки.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and snake.direction != DOWN:
                snake.next_direction = UP
            elif event.key == pygame.K_DOWN and snake.direction != UP:
                snake.next_direction = DOWN
            elif event.key == pygame.K_LEFT and snake.direction != RIGHT:
                snake.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and snake.direction != LEFT:
                snake.next_direction = RIGHT


def save_result(result):
    """
    Сохраняет результат игры в файл.

    Args:
        result (str): Результат игры для сохранения.
    """
    with open('results.txt', 'a', encoding='utf-8') as file:
        file.write(result + '\n')


def main():
    """Основной игровой цикл."""
    snake = Snake()
    apple = Apple(snake.positions)

    print('Игра "Змейка" запущена. Управление стрелочками. Закройте окно для выхода.')

    while True:
        clock.tick(SPEED)

        # Обработка нажатий клавиш
        handle_keys(snake)

        # Обновление направления и движение
        snake.update_direction()
        snake.move()

        # Проверка, съела ли змейка яблоко
        if snake.get_head_position() == apple.position:
            snake.length += 1
            # Обновляем позицию яблока с учётом новой длины змейки
            apple.snake_positions = snake.positions
            apple.randomize_position()

        # Проверка столкновения с собой
        if snake.get_head_position() in snake.positions[1:]:
            print('Столкновение с собой! Игра начинается заново.')
            snake.reset()
            # Обновляем позицию яблока после сброса
            apple.snake_positions = snake.positions
            apple.randomize_position()

        # Отрисовка всех объектов
        screen.fill(BOARD_BACKGROUND_COLOR)
        snake.draw(screen)
        apple.draw(screen)
        pygame.display.update()


if __name__ == '__main__':
    main()
