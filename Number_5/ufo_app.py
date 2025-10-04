# ufo_app.py
import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget,
                             QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton)
from PyQt5.QtCore import Qt, QPropertyAnimation, QPoint
from PyQt5.QtGui import QPixmap, QPainter


class UFOWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(80, 40)

        # Создаем изображение НЛО программно
        self.ufo_image = self.create_ufo_image()

    def create_ufo_image(self):
        """Создание изображения НЛО программно"""
        pixmap = QPixmap(80, 40)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)

        # Корпус НЛО (эллипс)
        painter.setBrush(Qt.green)
        painter.setPen(Qt.darkGreen)
        painter.drawEllipse(10, 5, 60, 20)

        # Купол
        painter.setBrush(Qt.cyan)
        painter.setPen(Qt.darkCyan)
        painter.drawEllipse(30, 0, 20, 15)

        # Окна
        painter.setBrush(Qt.yellow)
        painter.setPen(Qt.darkYellow)
        painter.drawEllipse(25, 10, 8, 8)
        painter.drawEllipse(40, 10, 8, 8)
        painter.drawEllipse(55, 10, 8, 8)

        # Свет снизу
        painter.setBrush(Qt.red)
        painter.setPen(Qt.darkRed)
        painter.drawEllipse(35, 25, 5, 10)
        painter.drawEllipse(45, 25, 5, 10)

        painter.end()
        return pixmap

    def paintEvent(self, event):
        """Отрисовка НЛО"""
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.ufo_image)


class UFOGameApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Управление НЛО")
        self.setGeometry(100, 100, 800, 600)

        # Инициализация переменных
        self.moves_count = 0
        self.move_step = 20  # Шаг движения

        # Создаем центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Создаем основной layout
        layout = QVBoxLayout(central_widget)

        # Заголовок
        title_label = QLabel("Управление НЛО")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 16pt; font-weight: bold; padding: 10px;")
        layout.addWidget(title_label)

        # Инструкция
        instruction_label = QLabel("Управление: стрелки ←↑→↓ | Сброс: пробел")
        instruction_label.setAlignment(Qt.AlignCenter)
        instruction_label.setStyleSheet("font-size: 10pt; padding: 5px;")
        layout.addWidget(instruction_label)

        # Игровая область
        self.game_area = QWidget()
        self.game_area.setMinimumSize(600, 400)
        self.game_area.setStyleSheet("background-color: #0a0a2a; border: 2px solid #444;")
        self.game_area.setFocusPolicy(Qt.StrongFocus)
        layout.addWidget(self.game_area)

        # Создаем НЛО
        self.ufo = UFOWidget(self.game_area)

        # Статистика
        stats_widget = QWidget()
        stats_layout = QHBoxLayout(stats_widget)

        self.position_label = QLabel("Позиция: (0, 0)")
        self.moves_label = QLabel("Ходов: 0")

        self.reset_button = QPushButton("Сбросить")
        self.reset_button.clicked.connect(self.reset_game)

        stats_layout.addWidget(self.position_label)
        stats_layout.addWidget(self.moves_label)
        stats_layout.addStretch()
        stats_layout.addWidget(self.reset_button)

        layout.addWidget(stats_widget)

        # Центрируем НЛО при старте
        self.center_ufo()

        # Устанавливаем фокус для обработки клавиш
        self.game_area.setFocus()

        # Анимация для плавного движения
        self.animation = QPropertyAnimation(self.ufo, b"pos")
        self.animation.setDuration(200)  # 200ms для плавности

        # Обновляем статистику
        self.update_stats()

    def center_ufo(self):
        """Центрирование НЛО"""
        area_width = self.game_area.width()
        area_height = self.game_area.height()

        x = (area_width - self.ufo.width()) // 2
        y = (area_height - self.ufo.height()) // 2

        self.ufo.move(x, y)

    def keyPressEvent(self, event):
        """Обработка нажатий клавиш"""
        if event.key() == Qt.Key_Left:
            self.move_ufo(-self.move_step, 0)
        elif event.key() == Qt.Key_Right:
            self.move_ufo(self.move_step, 0)
        elif event.key() == Qt.Key_Up:
            self.move_ufo(0, -self.move_step)
        elif event.key() == Qt.Key_Down:
            self.move_ufo(0, self.move_step)
        elif event.key() == Qt.Key_Space:
            self.reset_game()
        else:
            super().keyPressEvent(event)

    def move_ufo(self, dx, dy):
        """Перемещение НЛО с телепортацией через границы"""
        current_pos = self.ufo.pos()
        area_width = self.game_area.width()
        area_height = self.game_area.height()
        ufo_width = self.ufo.width()
        ufo_height = self.ufo.height()

        # Новая позиция
        new_x = current_pos.x() + dx
        new_y = current_pos.y() + dy

        # Телепортация через границы
        if new_x < -ufo_width:
            new_x = area_width
        elif new_x > area_width:
            new_x = -ufo_width

        if new_y < -ufo_height:
            new_y = area_height
        elif new_y > area_height:
            new_y = -ufo_height

        # Плавное перемещение с анимацией
        self.animation.setStartValue(current_pos)
        self.animation.setEndValue(QPoint(int(new_x), int(new_y)))
        self.animation.start()

        # Обновляем статистику
        self.moves_count += 1
        self.update_stats()

    def update_stats(self):
        """Обновление статистики"""
        pos = self.ufo.pos()
        self.position_label.setText(f"Позиция: ({pos.x()}, {pos.y()})")
        self.moves_label.setText(f"Ходов: {self.moves_count}")

    def reset_game(self):
        """Сброс игры"""
        self.moves_count = 0
        self.center_ufo()
        self.update_stats()
        self.game_area.setFocus()  # Возвращаем фокус

    def resizeEvent(self, event):
        """Обработка изменения размера окна"""
        super().resizeEvent(event)
        # При изменении размера гарантируем что НЛО в пределах
        self.keep_ufo_in_bounds()

    def keep_ufo_in_bounds(self):
        """Корректировка позиции НЛО при изменении размера"""
        current_pos = self.ufo.pos()
        area_width = self.game_area.width()
        area_height = self.game_area.height()
        ufo_width = self.ufo.width()
        ufo_height = self.ufo.height()

        new_x = max(-ufo_width, min(current_pos.x(), area_width))
        new_y = max(-ufo_height, min(current_pos.y(), area_height))

        if new_x != current_pos.x() or new_y != current_pos.y():
            self.ufo.move(new_x, new_y)


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = UFOGameApp()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()