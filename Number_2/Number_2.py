# films_app.py
import sys
import os
import sqlite3
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QDialog, QMessageBox,
                             QTableWidgetItem, QHeaderView, QAbstractItemView,
                             QFileDialog)
from PyQt5.QtCore import Qt
from PyQt5.uic import loadUi


class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.check_database()

    def check_database(self):
        """Проверка существования и структуры базы данных"""
        print(f"Проверка базы данных: {self.db_path}")

        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"Файл базы данных '{self.db_path}' не найден")

        # Проверяем что это действительно SQLite база
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Получаем список всех таблиц
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            print(f"Найдены таблицы: {[table[0] for table in tables]}")

            # Проверяем существование таблиц films и genres
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='films'")
            if not cursor.fetchone():
                raise Exception("Таблица 'films' не найдена в базе данных")

            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='genres'")
            if not cursor.fetchone():
                raise Exception("Таблица 'genres' не найдена в базе данных")

            # Проверяем структуру таблицы films
            cursor.execute("PRAGMA table_info(films)")
            films_columns = cursor.fetchall()
            films_column_names = [col[1] for col in films_columns]
            print(f"Структура films: {films_column_names}")

            # Проверяем структуру таблицы genres
            cursor.execute("PRAGMA table_info(genres)")
            genres_columns = cursor.fetchall()
            genres_column_names = [col[1] for col in genres_columns]
            print(f"Структура genres: {genres_column_names}")

            conn.close()

        except sqlite3.Error as e:
            raise Exception(f"Ошибка базы данных: {str(e)}")

    def get_connection(self):
        """Получение соединения с базой данных"""
        return sqlite3.connect(self.db_path)

    def get_table_columns(self):
        """Получение информации о колонках таблицы films"""
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute("PRAGMA table_info(films)")
        columns = cursor.fetchall()
        conn.close()

        return [col[1] for col in columns]  # Возвращаем только имена колонок

    def get_all_films(self):
        """Получение всех фильмов с названиями жанров"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            query = """
            SELECT f.id, f.title, f.year, f.duration, g.title as genre_name 
            FROM films f 
            LEFT JOIN genres g ON f.genre = g.id
            ORDER BY f.title
            """
            cursor.execute(query)
            films = cursor.fetchall()
            print(f"Получено фильмов: {len(films)}")
            return films

        except sqlite3.Error as e:
            raise Exception(f"Ошибка при получении фильмов: {str(e)}")
        finally:
            conn.close()

    def get_genres(self):
        """Получение списка жанров"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT id, title FROM genres ORDER BY title")
            genres = cursor.fetchall()
            print(f"Получено жанров: {len(genres)}")
            return genres
        except sqlite3.Error as e:
            raise Exception(f"Ошибка при получении жанров: {str(e)}")
        finally:
            conn.close()

    def add_film(self, title, year, duration, genre_id):
        """Добавление нового фильма"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO films (title, year, duration, genre) VALUES (?, ?, ?, ?)",
                (title, year, duration, genre_id)
            )

            conn.commit()
            film_id = cursor.lastrowid
            return film_id

        except sqlite3.Error as e:
            conn.rollback()
            raise Exception(f"Ошибка при добавлении фильма: {str(e)}")
        finally:
            conn.close()

    def update_film(self, film_id, title, year, duration, genre_id):
        """Обновление фильма"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "UPDATE films SET title = ?, year = ?, duration = ?, genre = ? WHERE id = ?",
                (title, year, duration, genre_id, film_id)
            )

            conn.commit()
            return True

        except sqlite3.Error as e:
            conn.rollback()
            raise Exception(f"Ошибка при обновлении фильма: {str(e)}")
        finally:
            conn.close()

    def delete_film(self, film_id):
        """Удаление фильма"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM films WHERE id = ?", (film_id,))
            conn.commit()
            return True

        except sqlite3.Error as e:
            conn.rollback()
            raise Exception(f"Ошибка при удалении фильма: {str(e)}")
        finally:
            conn.close()

    def get_film(self, film_id):
        """Получение фильма по ID"""
        conn = self.get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM films WHERE id = ?", (film_id,))
            film = cursor.fetchone()
            return film
        except sqlite3.Error as e:
            raise Exception(f"Ошибка при получении фильма: {str(e)}")
        finally:
            conn.close()


class FilmForm(QDialog):
    def __init__(self, db_manager, film_data=None):
        super().__init__()
        self.db_manager = db_manager
        self.film_data = film_data

        loadUi('film_form.ui', self)

        # Заполняем список жанров
        self.populate_genres()

        if film_data:
            self.setWindowTitle("Редактирование фильма")
            self.fill_form()
        else:
            self.setWindowTitle("Добавление фильма")

        # Подключение сигналов
        self.buttonBox.accepted.connect(self.validate_and_save)
        self.buttonBox.rejected.connect(self.reject)

    def populate_genres(self):
        """Заполнение списка жанров"""
        try:
            genres = self.db_manager.get_genres()
            self.genreCombo.clear()

            if not genres:
                QMessageBox.warning(self, "Ошибка", "Не удалось загрузить список жанров")
                return

            for genre_id, genre_name in genres:
                self.genreCombo.addItem(genre_name, genre_id)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при загрузке жанров: {str(e)}")

    def fill_form(self):
        """Заполнение формы данными фильма"""
        try:
            self.titleEdit.setText(self.film_data[1])  # title
            self.yearSpin.setValue(self.film_data[2])  # year
            self.lengthSpin.setValue(self.film_data[3])  # duration (было length)

            # Устанавливаем жанр
            genre_id = self.film_data[4]  # genre
            genre_index = -1
            for i in range(self.genreCombo.count()):
                if self.genreCombo.itemData(i) == genre_id:
                    genre_index = i
                    break

            if genre_index >= 0:
                self.genreCombo.setCurrentIndex(genre_index)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при заполнении формы: {str(e)}")

    def validate_and_save(self):
        """Валидация данных и сохранение"""
        title = self.titleEdit.text().strip()
        year = self.yearSpin.value()
        duration = self.lengthSpin.value()  # Используем duration вместо length
        genre_id = self.genreCombo.currentData()

        # Валидация
        errors = []

        if not title:
            errors.append("Название фильма не может быть пустым")

        current_year = datetime.now().year
        if year > current_year:
            errors.append(f"Год выпуска не может быть больше {current_year}")

        if duration <= 0:
            errors.append("Длительность фильма должна быть положительным числом")

        if not genre_id:
            errors.append("Выберите жанр")

        if errors:
            QMessageBox.warning(self, "Ошибка валидации", "\n".join(errors))
            return

        self.accept()

    def get_data(self):
        """Получение данных из формы"""
        return {
            'title': self.titleEdit.text().strip(),
            'year': self.yearSpin.value(),
            'duration': self.lengthSpin.value(),  # Используем duration вместо length
            'genre_id': self.genreCombo.currentData()
        }


class FilmsApp(QMainWindow):
    def __init__(self, db_path):
        super().__init__()
        # Загружаем интерфейс из .ui файла
        loadUi('films_ui.ui', self)

        self.db_path = db_path

        # Настройка интерфейса
        self.setup_ui()

        # Подключение сигналов
        self.connect_signals()

        # Инициализация базы данных и загрузка данных
        self.init_database()

    def setup_ui(self):
        """Настройка интерфейса"""
        # Настройка таблицы
        self.filmsTable.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.filmsTable.setSelectionMode(QAbstractItemView.SingleSelection)
        self.filmsTable.setEditTriggers(QAbstractItemView.NoEditTriggers)

    def connect_signals(self):
        """Подключение сигналов"""
        self.addButton.clicked.connect(self.add_film)
        self.editButton.clicked.connect(self.edit_film)
        self.deleteButton.clicked.connect(self.delete_film)
        self.refreshButton.clicked.connect(self.load_data)

    def init_database(self):
        """Инициализация базы данных"""
        try:
            self.db_manager = DatabaseManager(self.db_path)
            self.load_data()
        except Exception as e:
            self.statusLabel.setText(f"Ошибка инициализации БД: {str(e)}")
            QMessageBox.critical(self, "Ошибка базы данных",
                                 f"Не удалось инициализировать базу данных:\n{str(e)}")

    def load_data(self):
        """Загрузка данных из базы"""
        try:
            if not hasattr(self, 'db_manager'):
                self.statusLabel.setText("База данных не инициализирована")
                return

            self.statusLabel.setText("Загрузка данных...")

            # Получаем информацию о колонках из базы данных
            columns = self.db_manager.get_table_columns()
            column_names = []

            # Создаем понятные названия для колонок с учетом реальной структуры БД
            column_mapping = {
                'id': 'ID',
                'title': 'Название',
                'year': 'Год',
                'duration': 'Длительность (мин)',  # Исправлено с length на duration
                'genre': 'Жанр'
            }

            for col in columns:
                column_names.append(column_mapping.get(col, col))

            # Получаем данные фильмов
            films = self.db_manager.get_all_films()

            # Обновляем таблицу
            self.update_table(films, column_names)

            self.statusLabel.setText(f"Загружено фильмов: {len(films)}")

        except Exception as e:
            error_msg = f"Ошибка загрузки: {str(e)}"
            self.statusLabel.setText(error_msg)
            QMessageBox.critical(self, "Ошибка загрузки", error_msg)

    def update_table(self, films, column_names):
        """Обновление таблицы с данными"""
        # Устанавливаем количество строк и колонок
        self.filmsTable.setRowCount(len(films))
        self.filmsTable.setColumnCount(5)  # id, title, year, duration, genre

        # Устанавливаем заголовки из базы данных
        self.filmsTable.setHorizontalHeaderLabels(column_names)

        # Заполняем таблицу данными
        for row, film in enumerate(films):
            for col in range(5):
                item = QTableWidgetItem(str(film[col]))
                item.setTextAlignment(Qt.AlignCenter)
                self.filmsTable.setItem(row, col, item)

        # Настраиваем размеры колонок
        header = self.filmsTable.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.Stretch)  # Название
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Год
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Длительность
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Жанр

    def get_selected_film_id(self):
        """Получение ID выбранного фильма"""
        selected_rows = self.filmsTable.selectionModel().selectedRows()
        if not selected_rows:
            return None

        row = selected_rows[0].row()
        item = self.filmsTable.item(row, 0)  # Колонка с ID
        return int(item.text()) if item else None

    def get_selected_film_data(self):
        """Получение данных выбранного фильма"""
        film_id = self.get_selected_film_id()
        if not film_id:
            return None

        try:
            return self.db_manager.get_film(film_id)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при получении данных фильма: {str(e)}")
            return None

    def add_film(self):
        """Добавление нового фильма"""
        if not hasattr(self, 'db_manager'):
            QMessageBox.warning(self, "Ошибка", "База данных не инициализирована")
            return

        form = FilmForm(self.db_manager)
        if form.exec_() == QDialog.Accepted:
            data = form.get_data()
            try:
                self.db_manager.add_film(
                    data['title'],
                    data['year'],
                    data['duration'],  # Используем duration вместо length
                    data['genre_id']
                )
                self.load_data()
                QMessageBox.information(self, "Успех", "Фильм успешно добавлен!")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при добавлении фильма: {str(e)}")

    def edit_film(self):
        """Редактирование выбранного фильма"""
        if not hasattr(self, 'db_manager'):
            QMessageBox.warning(self, "Ошибка", "База данных не инициализирована")
            return

        film_data = self.get_selected_film_data()
        if not film_data:
            QMessageBox.warning(self, "Ошибка", "Выберите фильм для редактирования!")
            return

        form = FilmForm(self.db_manager, film_data)
        if form.exec_() == QDialog.Accepted:
            data = form.get_data()
            try:
                self.db_manager.update_film(
                    film_data[0],  # ID
                    data['title'],
                    data['year'],
                    data['duration'],
                    data['genre_id']
                )
                self.load_data()
                QMessageBox.information(self, "Успех", "Фильм успешно обновлен!")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при обновлении фильма: {str(e)}")

    def delete_film(self):
        """Удаление выбранного фильма"""
        if not hasattr(self, 'db_manager'):
            QMessageBox.warning(self, "Ошибка", "База данных не инициализирована")
            return

        film_id = self.get_selected_film_id()
        if not film_id:
            QMessageBox.warning(self, "Ошибка", "Выберите фильм для удаления!")
            return

        # Подтверждение удаления
        reply = QMessageBox.question(
            self,
            "Подтверждение удаления",
            "Вы уверены, что хотите удалить выбранный фильм?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                self.db_manager.delete_film(film_id)
                self.load_data()
                QMessageBox.information(self, "Успех", "Фильм успешно удален!")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при удалении фильма: {str(e)}")


def find_database_file():
    """Поиск файла базы данных"""
    possible_names = [
        "films_db.sqlite",
        "films_db.db",
        "films.sqlite",
        "films.db"
    ]

    for filename in possible_names:
        if os.path.exists(filename):
            print(f"Найден файл базы данных: {filename}")
            return filename

    # Если файл не найден, показываем диалог выбора
    filename, _ = QFileDialog.getOpenFileName(
        None,
        "Выберите файл базы данных films_db.sqlite",
        "",
        "SQLite Database (*.sqlite *.db);;All Files (*)"
    )

    return filename


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    # Поиск файла базы данных
    db_path = find_database_file()

    if not db_path:
        QMessageBox.critical(None, "Ошибка",
                             "Файл базы данных не выбран!\n\n"
                             "Поместите файл films_db.sqlite в папку с программой "
                             "или выберите его вручную.")
        sys.exit(1)

    try:
        window = FilmsApp(db_path)
        window.show()
        sys.exit(app.exec_())
    except Exception as e:
        QMessageBox.critical(None, "Ошибка",
                             f"Не удалось запустить приложение:\n{str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
