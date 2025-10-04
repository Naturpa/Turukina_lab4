# olympiad_app.py
import sys
import os
import csv
import re
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTableWidgetItem,
                             QHeaderView, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QBrush, QFont
from PyQt5.uic import loadUi


class OlympiadResultsApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # Загружаем интерфейс из .ui файла
        loadUi('olympiad_ui.ui', self)

        # Настройка таблицы
        self.setup_table()

        # Подключение сигналов
        self.schoolCombo.currentIndexChanged.connect(self.apply_filters)
        self.classCombo.currentIndexChanged.connect(self.apply_filters)
        self.resetButton.clicked.connect(self.reset_filters)

        # Загрузка данных
        self.load_data()

    def setup_table(self):
        """Настройка внешнего вида таблицы"""
        header = self.resultsTable.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # Место
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Логин
        header.setSectionResizeMode(2, QHeaderView.Stretch)  # ФИО
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Баллы

        # Устанавливаем шрифт для таблицы
        font = QFont()
        font.setPointSize(10)
        self.resultsTable.setFont(font)

    def load_local_csv_data(self):
        """Загрузка данных из локального CSV файла"""
        # Возможные имена файлов
        possible_files = ["rez.csv"]

        for filename in possible_files:
            if os.path.exists(filename):
                self.statusLabel.setText(f"Загрузка из файла: {filename}")
                QApplication.processEvents()

                with open(filename, 'r', encoding='utf-8') as file:
                    content = file.read()
                    return content, filename

        # Если файлы не найдены, показываем диалог выбора файла
        from PyQt5.QtWidgets import QFileDialog
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите CSV файл с результатами олимпиады",
            "",
            "CSV Files (*.csv);;All Files (*)"
        )

        if filename:
            with open(filename, 'r', encoding='utf-8') as file:
                content = file.read()
                return content, os.path.basename(filename)
        else:
            raise Exception("Файл не выбран")

    def parse_csv_data(self, csv_content):
        """Парсинг CSV данных"""
        data = []

        if not csv_content or not csv_content.strip():
            raise Exception("Файл пуст или содержит неверные данные")

        lines = csv_content.strip().split('\n')
        print(f"Получено строк: {len(lines)}")

        # Ищем заголовок и начинаем с данных
        start_index = 0
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            if 'place,user_name' in line or line.startswith('place,'):
                start_index = i + 1
                print(f"Заголовок найден в строке {i}")
                break

        # Если заголовок не найден, начинаем с первой строки
        if start_index == 0:
            print("Заголовок не найден, начинаем с первой строки")

        valid_records = 0
        for line_num, line in enumerate(lines[start_index:], start_index + 1):
            line = line.strip()
            if not line:
                continue

            record = self.parse_csv_line(line, line_num)
            if record:
                data.append(record)
                valid_records += 1

        print(f"Успешно обработано записей: {valid_records}")

        if not data:
            raise Exception("Не удалось извлечь данные из файла")

        return data

    def parse_csv_line(self, line, line_num):
        """Парсинг одной строки CSV"""
        try:
            # Упрощенный парсинг для обработки сложных случаев
            parts = []
            current_part = ""
            in_quotes = False
            quote_char = '"'

            i = 0
            while i < len(line):
                char = line[i]

                if char == quote_char:
                    if in_quotes and i + 1 < len(line) and line[i + 1] == quote_char:
                        # Экранированная кавычка
                        current_part += quote_char
                        i += 1
                    else:
                        in_quotes = not in_quotes
                elif char == ',' and not in_quotes:
                    parts.append(current_part)
                    current_part = ""
                else:
                    current_part += char

                i += 1

            # Добавляем последнюю часть
            parts.append(current_part)

            # Очищаем от кавычек
            cleaned_parts = []
            for part in parts:
                clean_part = part.strip()
                if clean_part.startswith(quote_char) and clean_part.endswith(quote_char):
                    clean_part = clean_part[1:-1]
                cleaned_parts.append(clean_part)

            parts = cleaned_parts

            if len(parts) >= 3:
                place = parts[0]
                user_name = parts[1]
                login = parts[2]

                # Ищем баллы в последних колонках
                score = 0
                for i in range(min(7, len(parts) - 1), len(parts)):
                    try:
                        # Ищем числа в тексте
                        numbers = re.findall(r'\d+', str(parts[i]))
                        if numbers:
                            potential_score = int(numbers[-1])
                            if potential_score > score:
                                score = potential_score
                    except:
                        continue

                # Если не нашли, проверяем все колонки начиная с конца
                if score == 0:
                    for part in parts[3:]:
                        try:
                            numbers = re.findall(r'\d+', str(part))
                            if numbers:
                                potential_score = int(numbers[-1])
                                if potential_score > score:
                                    score = potential_score
                        except:
                            continue

                # Парсим школу и класс из логина
                school, class_num = self.parse_login(login)

                return {
                    'place': place,
                    'user_name': user_name,
                    'login': login,
                    'score': score,
                    'school': school,
                    'class_num': class_num,
                    'line_num': line_num
                }

        except Exception as e:
            print(f"Ошибка парсинга строки {line_num}: '{line}' - {e}")

        return None

    def parse_login(self, login):
        """Парсинг логина для извлечения школы и класса"""
        if not isinstance(login, str):
            return None, None

        login = login.strip()

        # Основной формат: sh-kaluga16-**-##-@
        patterns = [
            r'sh-kaluga16-(\d+)-(\d+)-\d+',
            r'sh-kaluga-16-(\d+)-(\d+)-\d+',
            r'kaluga16-(\d+)-(\d+)-\d+',
            r'(\d+)-(\d+)-\d+'
        ]

        for pattern in patterns:
            match = re.search(pattern, login)
            if match:
                school = match.group(1)
                class_num = match.group(2)
                # Проверяем что это валидные номера
                if school and class_num and school.isdigit() and class_num.isdigit():
                    return school, class_num

        return None, None

    def load_data(self):
        """Основная загрузка данных"""
        try:
            self.statusLabel.setText("Поиск CSV файла...")
            QApplication.processEvents()

            # Загружаем данные из локального файла
            csv_content, filename = self.load_local_csv_data()

            # Парсим данные
            self.data = self.parse_csv_data(csv_content)

            # Заполняем фильтры и отображаем данные
            self.populate_filters()
            self.display_results(self.data)

            self.statusLabel.setText(f"Загружено {len(self.data)} записей из {filename}")

        except Exception as e:
            error_msg = f"Ошибка загрузки данных: {str(e)}"
            self.statusLabel.setText("Ошибка загрузки данных")

            # Подробное сообщение об ошибке
            detailed_msg = (
                f"{error_msg}\n\n"
                f"Убедитесь, что в папке с программой находится CSV файл с результатами.\n"
                f"Возможные имена файлов: results.csv, olympiad_results.csv, data.csv\n\n"
                f"Формат данных должен соответствовать заданию:\n"
                f"place,user_name,login,...,Score"
            )

            QMessageBox.critical(self, "Ошибка загрузки", detailed_msg)

    def populate_filters(self):
        """Заполнение выпадающих списков школ и классов"""
        # Блокируем сигналы чтобы не вызывать фильтрацию при заполнении
        self.schoolCombo.blockSignals(True)
        self.classCombo.blockSignals(True)

        # Очищаем комбобоксы
        self.schoolCombo.clear()
        self.classCombo.clear()

        # Добавляем вариант "Все"
        self.schoolCombo.addItem("Все школы", "")
        self.classCombo.addItem("Все классы", "")

        # Собираем уникальные школы и классы
        schools = set()
        classes = set()

        for record in self.data:
            if record['school']:
                schools.add(record['school'])
            if record['class_num']:
                classes.add(record['class_num'])

        # Школы (сортировка по числовому значению)
        sorted_schools = sorted(schools, key=lambda x: int(x) if x.isdigit() else x)
        for school in sorted_schools:
            self.schoolCombo.addItem(f"Школа {school}", school)

        # Классы (сортировка по числовому значению)
        sorted_classes = sorted(classes, key=lambda x: int(x) if x.isdigit() else x)
        for class_num in sorted_classes:
            self.classCombo.addItem(f"Класс {class_num}", class_num)

        # Разблокируем сигналы
        self.schoolCombo.blockSignals(False)
        self.classCombo.blockSignals(False)

    def apply_filters(self):
        """Применение фильтров и обновление таблицы"""
        selected_school = self.schoolCombo.currentData()
        selected_class = self.classCombo.currentData()

        filtered_data = []

        # Применяем фильтры
        for record in self.data:
            school_match = True
            class_match = True

            if selected_school:
                school_match = record['school'] == selected_school
            if selected_class:
                class_match = record['class_num'] == selected_class

            if school_match and class_match:
                filtered_data.append(record)

        self.display_results(filtered_data)

        # Обновляем статус
        self.statusLabel.setText(f"Отображено записей: {len(filtered_data)}")

    def reset_filters(self):
        """Сброс всех фильтров"""
        self.schoolCombo.setCurrentIndex(0)
        self.classCombo.setCurrentIndex(0)

    def calculate_places(self, data):
        """Расчет мест с учетом одинаковых баллов"""
        if not data:
            return []

        # Сортируем по баллам (по убыванию) и логину (по возрастанию)
        sorted_data = sorted(data, key=lambda x: (-x['score'], x['login']))

        # Рассчитываем места
        current_place = 1
        current_score = None
        skip_count = 0

        for i, record in enumerate(sorted_data):
            if current_score is None:
                current_score = record['score']
                record['calculated_place'] = current_place
            elif record['score'] == current_score:
                record['calculated_place'] = current_place
                skip_count += 1
            else:
                current_place += 1 + skip_count
                skip_count = 0
                current_score = record['score']
                record['calculated_place'] = current_place

        return sorted_data

    def display_results(self, data):
        """Отображение результатов в таблице"""
        # Очищаем таблицу
        self.resultsTable.setRowCount(0)

        if not data:
            return

        # Рассчитываем места
        display_data = self.calculate_places(data)

        # Обновляем таблицу
        self.resultsTable.setRowCount(len(display_data))

        # Цвета для призовых мест
        gold_color = QColor(255, 215, 0)  # Золотой
        silver_color = QColor(192, 192, 192)  # Серебряный
        bronze_color = QColor(205, 127, 50)  # Бронзовый

        for row, record in enumerate(display_data):
            place = record['calculated_place']

            # Создаем элементы таблицы
            place_item = QTableWidgetItem(str(place))
            login_item = QTableWidgetItem(record['login'])
            name_item = QTableWidgetItem(record['user_name'])
            score_item = QTableWidgetItem(str(record['score']))

            # Устанавливаем выравнивание
            place_item.setTextAlignment(Qt.AlignCenter)
            score_item.setTextAlignment(Qt.AlignCenter)

            # Устанавливаем элементы в таблицу
            self.resultsTable.setItem(row, 0, place_item)
            self.resultsTable.setItem(row, 1, login_item)
            self.resultsTable.setItem(row, 2, name_item)
            self.resultsTable.setItem(row, 3, score_item)

            # Подсветка призовых мест
            if place == 1:
                color = gold_color
            elif place == 2:
                color = silver_color
            elif place == 3:
                color = bronze_color
            else:
                color = QColor(255, 255, 255)  # Белый

            # Применяем цвет ко всем ячейкам строки
            for col in range(4):
                item = self.resultsTable.item(row, col)
                if item:
                    item.setBackground(QBrush(color))

                    # Жирный шрифт для призеров
                    if place <= 3:
                        font = item.font()
                        font.setBold(True)
                        item.setFont(font)


def main():
    app = QApplication(sys.argv)

    # Устанавливаем стиль приложения
    app.setStyle('Fusion')

    window = OlympiadResultsApp()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
