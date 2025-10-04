# drawing_simple_app.py
import sys
import random
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget,
                             QVBoxLayout, QMessageBox)
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QPolygon
from PyQt5.uic import loadUi


class DrawingApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # Загружаем интерфейс из .ui файла
        loadUi('drawing_simple.ui', self)

        # Настройка интерфейса
        self.setup_ui()

        # Подключение сигналов
        self.clearButton.clicked.connect(self.clear_canvas)

        # Данные для рисования
        self.shapes = []

    def setup_ui(self):
        """Настройка интерфейса"""
        # Устанавливаем начальное количество фигур
        self.update_shapes_count(0)

        # Включаем отслеживание мыши и устанавливаем фокус
        self.drawingArea.setMouseTracking(True)
        self.drawingArea.setFocusPolicy(Qt.StrongFocus)

        # Переопределяем события для области рисования
        self.drawingArea.mousePressEvent = self.drawing_area_mouse_press
        self.drawingArea.keyPressEvent = self.drawing_area_key_press
        self.drawingArea.paintEvent = self.drawing_area_paint

    def drawing_area_mouse_press(self, event):
        """Обработка нажатий мыши в области рисования"""
        if event.button() == Qt.LeftButton:
            # ЛКМ - круг
            self.add_shape('circle', event.pos())
        elif event.button() == Qt.RightButton:
            # ПКМ - квадрат
            self.add_shape('square', event.pos())

    def drawing_area_key_press(self, event):
        """Обработка нажатий клавиш в области рисования"""
        if event.key() == Qt.Key_Space:
            # Пробел - треугольник
            cursor_pos = self.drawingArea.mapFromGlobal(QApplication.desktop().cursor().pos())
            self.add_shape('triangle', cursor_pos)
        else:
            event.ignore()

    def drawing_area_paint(self, event):
        """Отрисовка в области рисования"""
        painter = QPainter(self.drawingArea)
        painter.setRenderHint(QPainter.Antialiasing)

        for shape in self.shapes:
            painter.setPen(QPen(shape['color'], 2))
            painter.setBrush(QBrush(shape['color']))

            x = shape['position'].x() - shape['size'] // 2
            y = shape['position'].y() - shape['size'] // 2

            if shape['type'] == 'circle':
                painter.drawEllipse(x, y, shape['size'], shape['size'])
            elif shape['type'] == 'square':
                painter.drawRect(x, y, shape['size'], shape['size'])
            elif shape['type'] == 'triangle':
                self.draw_triangle(painter, shape['position'], shape['size'])

    def draw_triangle(self, painter, center, size):
        """Отрисовка треугольника"""
        half_size = size // 2
        x = center.x()
        y = center.y()

        points = [
            QPoint(x, y - half_size),
            QPoint(x - half_size, y + half_size),
            QPoint(x + half_size, y + half_size)
        ]

        polygon = QPolygon(points)
        painter.drawPolygon(polygon)

    def add_shape(self, shape_type, position):
        """Добавление новой фигуры"""
        size = random.randint(20, 60)
        color = QColor(
            random.randint(0, 255),
            random.randint(0, 255),
            random.randint(0, 255)
        )

        shape = {
            'type': shape_type,
            'position': position,
            'size': size,
            'color': color
        }

        self.shapes.append(shape)
        self.drawingArea.update()
        self.update_shapes_count(len(self.shapes))

    def update_shapes_count(self, count):
        """Обновление счетчика фигур"""
        self.shapesCountLabel.setText(f"Фигур нарисовано: {count}")

    def clear_canvas(self):
        """Очистка холста"""
        self.shapes.clear()
        self.drawingArea.update()
        self.update_shapes_count(0)

    def keyPressEvent(self, event):
        """Глобальная обработка пробела"""
        if event.key() == Qt.Key_Space:
            self.drawing_area_key_press(event)
        else:
            super().keyPressEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = DrawingApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
