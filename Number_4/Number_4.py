# escaping_button_app.py
import sys
import random
import math
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget,
                             QVBoxLayout, QPushButton, QMessageBox)
from PyQt5.QtCore import Qt, QTimer, QPoint
from PyQt5.QtGui import QCursor
from PyQt5.uic import loadUi


class EscapingButtonApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # Загружаем интерфейс из .ui файла
        loadUi('escaping_button.ui', self)

        # Инициализация переменных
        self.attempts = 0
        self.successes = 0

        # Находим игровую область
        self.game_area = self.findChild(QWidget, "gameArea")

        # Создаем кнопку
        self.button = QPushButton("Поймай меня!", self.game_area)
        self.button.setFixedSize(120, 40)
        self.button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)

        # Показываем кнопку
        self.button.show()

        # Подключаем клик по кнопке
        self.button.clicked.connect(self.on_button_click)

        # Центрируем кнопку при старте
        self.center_button()

        # Таймер для проверки курсора
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_cursor)
        self.timer.start(50)  # Проверка каждые 50ms

        # Подключаем кнопку сброса
        self.resetButton.clicked.connect(self.reset_stats)

        # Обновляем статистику
        self.update_stats()

    def center_button(self):
        """Центрирование кнопки"""
        area_width = self.game_area.width()
        area_height = self.game_area.height()

        x = (area_width - 120) // 2
        y = (area_height - 40) // 2

        self.button.move(x, y)

    def check_cursor(self):
        """Проверка положения курсора"""
        try:
            # Получаем глобальную позицию курсора
            global_pos = QCursor.pos()

            # Конвертируем в локальные координаты игровой области
            local_pos = self.game_area.mapFromGlobal(global_pos)

            # Проверяем, находится ли курсор внутри игровой области
            if self.game_area.rect().contains(local_pos):
                # Получаем позицию и размер кнопки
                button_pos = self.button.pos()
                button_width = self.button.width()
                button_height = self.button.height()

                # Центр кнопки
                button_center_x = button_pos.x() + button_width // 2
                button_center_y = button_pos.y() + button_height // 2

                # Вычисляем расстояние от курсора до центра кнопки
                distance = math.sqrt(
                    (local_pos.x() - button_center_x) ** 2 +
                    (local_pos.y() - button_center_y) ** 2
                )

                # Если курсор близко к кнопке (менее 80 пикселей)
                if distance < 80:
                    self.escape_from_cursor(local_pos)
                    self.attempts += 1
                    self.update_stats()

        except Exception as e:
            print(f"Ошибка при проверке курсора: {e}")

    def escape_from_cursor(self, cursor_pos):
        """Убегание от курсора"""
        try:
            # Текущая позиция кнопки
            button_pos = self.button.pos()
            button_width = self.button.width()
            button_height = self.button.height()

            # Размеры игровой области
            area_width = self.game_area.width()
            area_height = self.game_area.height()

            # Вычисляем вектор от курсора к кнопке
            dx = button_pos.x() - cursor_pos.x()
            dy = button_pos.y() - cursor_pos.y()

            # Нормализуем вектор (делаем длину = 1)
            length = math.sqrt(dx * dx + dy * dy)
            if length > 0:
                dx = dx / length
                dy = dy / length
            else:
                dx = 1
                dy = 0

            # Случайное расстояние для убегания (80-120 пикселей)
            escape_distance = random.randint(80, 120)

            # Новая позиция кнопки
            new_x = button_pos.x() + dx * escape_distance
            new_y = button_pos.y() + dy * escape_distance

            # Ограничиваем позицию в пределах игровой области
            new_x = max(0, min(new_x, area_width - button_width))
            new_y = max(0, min(new_y, area_height - button_height))

            # Перемещаем кнопку
            self.button.move(int(new_x), int(new_y))

        except Exception as e:
            print(f"Ошибка при убегании: {e}")

    def on_button_click(self):
        """Обработка клика по кнопке"""
        self.successes += 1
        self.update_stats()

        # Показываем сообщение об успехе
        QMessageBox.information(self, "Успех!",
                                "Поздравляем! Вы смогли нажать на убегающую кнопку!")

        # Перемещаем кнопку в случайное место
        self.move_to_random_position()

    def move_to_random_position(self):
        """Перемещение кнопки в случайную позицию"""
        try:
            area_width = self.game_area.width()
            area_height = self.game_area.height()
            button_width = self.button.width()
            button_height = self.button.height()

            # Случайная позиция в пределах игровой области
            new_x = random.randint(0, area_width - button_width)
            new_y = random.randint(0, area_height - button_height)

            self.button.move(new_x, new_y)

        except Exception as e:
            print(f"Ошибка при случайном перемещении: {e}")

    def update_stats(self):
        """Обновление статистики"""
        self.attemptsLabel.setText(f"Попыток: {self.attempts}")
        self.successLabel.setText(f"Успехов: {self.successes}")

    def reset_stats(self):
        """Сброс статистики"""
        self.attempts = 0
        self.successes = 0
        self.update_stats()
        self.center_button()

    def resizeEvent(self, event):
        """Обработка изменения размера окна"""
        super().resizeEvent(event)
        # При изменении размера окна центрируем кнопку
        self.center_button()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = EscapingButtonApp()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
