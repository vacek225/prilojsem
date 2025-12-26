"""
Главный модуль приложения MediaLib Organizer
"""
import sys
import os
import traceback
from pathlib import Path

# PyQt6 импорты
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QDialog, QMessageBox,
    QFileDialog, QHeaderView, QMenu
)
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QAction, QKeySequence, QIcon, QPixmap, QImage

from database import DatabaseManager
from models import MediaTableModel
from ui.main_window import Ui_MainWindow
from ui.media_dialog import Ui_MediaDialog


def ensure_directories():
    """Создание необходимых директорий"""
    directories = ["icons", "covers", "ui"]

    for directory in directories:
        Path(directory).mkdir(exist_ok=True)


class MediaDialog(QDialog):
    """Диалоговое окно для добавления/редактирования медиа"""

    def __init__(self, parent=None, media_id=None):
        """
        Инициализация диалога

        Args:
            parent: Родительское окно
            media_id (int): ID медиа для редактирования (None для добавления)
        """
        super().__init__(parent)
        self.ui = Ui_MediaDialog()
        self.ui.setupUi(self)

        self.media_id = media_id
        self.db = DatabaseManager()
        self.updated_media_data = None

        self.setup_ui()
        self.load_data()

        # Установка фокуса
        self.ui.titleEdit.setFocus()

    def setup_ui(self):
        """Настройка интерфейса"""
        categories = self.db.get_categories()
        for category in categories:
            self.ui.typeCombo.addItem(category['name'], category['id'])

        self.ui.browseFileButton.clicked.connect(self.browse_file)
        self.ui.browseCoverButton.clicked.connect(self.browse_cover)
        self.ui.saveButton.clicked.connect(self.save)
        self.ui.cancelButton.clicked.connect(self.reject)

        if self.media_id:
            self.setWindowTitle("Редактировать медиа")
        else:
            self.setWindowTitle("Добавить медиа")

    def load_data(self):
        """Загрузка данных для редактирования"""
        if self.media_id:
            media = self.db.get_media_by_id(self.media_id)
            if media:
                self.ui.titleEdit.setText(media.get('title', ''))

                category_id = media.get('category_id')
                for i in range(self.ui.typeCombo.count()):
                    if self.ui.typeCombo.itemData(i) == category_id:
                        self.ui.typeCombo.setCurrentIndex(i)
                        break

                status = media.get('status', 'Не просмотрено')
                index = self.ui.statusCombo.findText(status)
                if index >= 0:
                    self.ui.statusCombo.setCurrentIndex(index)

                self.ui.ratingSpin.setValue(media.get('rating', 0))

                self.ui.fileEdit.setText(media.get('file_path', ''))
                self.ui.coverEdit.setText(media.get('cover_path', ''))

                self.ui.notesEdit.setPlainText(media.get('notes', ''))

    def browse_file(self):
        """Открытие диалога выбора файла"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите файл медиа",
            "",
            "Все файлы (*);;Видео файлы (*.mp4 *.avi *.mkv);;Книги (*.pdf *.epub *.fb2)"
        )

        if file_path:
            self.ui.fileEdit.setText(file_path)

    def browse_cover(self):
        """Открытие диалога выбора обложки"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите обложку",
            "",
            "Изображения (*.png *.jpg *.jpeg *.bmp *.gif);;Все файлы (*)"
        )

        if file_path:
            self.ui.coverEdit.setText(file_path)

    def save(self):
        """Сохранение медиа"""
        try:
            title = self.ui.titleEdit.text().strip()
            if not title:
                QMessageBox.warning(self, "Ошибка", "Название не может быть пустым!")
                return

            category_id = self.ui.typeCombo.currentData()
            status = self.ui.statusCombo.currentText()
            rating = self.ui.ratingSpin.value()
            file_path = self.ui.fileEdit.text().strip()
            cover_path = self.ui.coverEdit.text().strip()
            notes = self.ui.notesEdit.toPlainText().strip()

            if self.media_id:
                self.db.update_media(
                    self.media_id,
                    title=title,
                    category_id=category_id,
                    status=status,
                    rating=rating,
                    notes=notes,
                    cover_path=cover_path,
                    file_path=file_path
                )

                updated_media = self.db.get_media_by_id(self.media_id)
                if updated_media:
                    self.updated_media_data = updated_media

            else:
                new_id = self.db.add_media(
                    title, category_id, rating, status,
                    notes, cover_path, file_path
                )

                new_media = self.db.get_media_by_id(new_id)
                if new_media:
                    self.updated_media_data = new_media

            self.accept()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить данные: {str(e)}")

    def get_updated_data(self):
        """Получение обновленных данных после сохранения"""
        return self.updated_media_data


class MainWindow(QMainWindow):
    """Главное окно приложения"""

    def __init__(self):
        """Инициализация главного окна"""
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.db = DatabaseManager()
        self.model = MediaTableModel()
        self.current_filters = {}

        self.setup_ui()
        self.load_data()

        self.setWindowTitle("MediaLib Organizer")

    def setup_ui(self):
        """Настройка интерфейса главного окна"""
        self.ui.tableView.setModel(self.model)
        self.ui.tableView.setAlternatingRowColors(True)
        self.ui.tableView.setSelectionBehavior(self.ui.tableView.SelectionBehavior.SelectRows)
        self.ui.tableView.setSelectionMode(self.ui.tableView.SelectionMode.SingleSelection)

        header = self.ui.tableView.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # Название
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # Тип
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # Рейтинг
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # Статус
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Interactive)  # Заметки
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)  # Дата

        self.load_filters()

        self.ui.addButton.clicked.connect(self.add_media)
        self.ui.editButton.clicked.connect(self.edit_media)
        self.ui.deleteButton.clicked.connect(self.delete_media)
        self.ui.filterButton.clicked.connect(self.apply_filters)
        self.ui.clearButton.clicked.connect(self.clear_filters)
        self.ui.statsButton.clicked.connect(self.show_statistics)
        self.ui.exportButton.clicked.connect(self.export_data)

        self.ui.searchEdit.returnPressed.connect(self.apply_filters)

        self.ui.tableView.doubleClicked.connect(self.edit_media)

        self.setup_shortcuts()

        self.setup_menu()

        self.update_status_bar()

    def load_filters(self):
        """Загрузка данных в фильтры"""
        self.ui.typeCombo.clear()
        self.ui.typeCombo.addItem("Все типы")

        categories = self.db.get_categories()
        for category in categories:
            self.ui.typeCombo.addItem(category['name'])

        self.ui.statusCombo.clear()
        self.ui.statusCombo.addItem("Все статусы")
        self.ui.statusCombo.addItem("Не просмотрено")
        self.ui.statusCombo.addItem("В процессе")
        self.ui.statusCombo.addItem("Просмотрено")
        self.ui.statusCombo.addItem("Отложено")

    def load_data(self):
        """Загрузка данных из базы"""
        media_list = self.db.get_all_media(self.current_filters)
        self.model.set_data(media_list)

        self.update_status_bar()

        count = len(media_list)
        self.setWindowTitle(f"MediaLib Organizer - {count} элементов")

    def update_status_bar(self):
        """Обновление статус бара"""
        stats = self.db.get_statistics()
        if stats['total'] > 0:
            text = (f"Всего: {stats['total']} | "
                    f"Просмотрено: {stats['viewed']} | "
                    f"В процессе: {stats['in_progress']} | "
                    f"Не просмотрено: {stats['not_viewed']} | "
                    f"Средний рейтинг: {stats['avg_rating']:.1f}/10")
        else:
            text = "Коллекция пуста. Добавьте первый элемент!"

        self.ui.statusbar.showMessage(text)

    def setup_shortcuts(self):
        """Настройка горячих клавиш"""
        add_shortcut = QAction("Add", self)
        add_shortcut.setShortcut(QKeySequence("Ctrl+N"))
        add_shortcut.triggered.connect(self.add_media)
        self.addAction(add_shortcut)

        edit_shortcut = QAction("Edit", self)
        edit_shortcut.setShortcut(QKeySequence("Return"))
        edit_shortcut.triggered.connect(self.edit_media)
        self.addAction(edit_shortcut)

        delete_shortcut = QAction("Delete", self)
        delete_shortcut.setShortcut(QKeySequence("Delete"))
        delete_shortcut.triggered.connect(self.delete_media)
        self.addAction(delete_shortcut)

        search_shortcut = QAction("Search", self)
        search_shortcut.setShortcut(QKeySequence("Ctrl+F"))
        search_shortcut.triggered.connect(lambda: self.ui.searchEdit.setFocus())
        self.addAction(search_shortcut)

        refresh_shortcut = QAction("Refresh", self)
        refresh_shortcut.setShortcut(QKeySequence("F5"))
        refresh_shortcut.triggered.connect(self.load_data)
        self.addAction(refresh_shortcut)

    def setup_menu(self):
        """Настройка меню"""
        self.ui.actionNew.triggered.connect(self.add_media)
        self.ui.actionExport.triggered.connect(self.export_data)
        self.ui.actionExit.triggered.connect(self.close)

        self.ui.actionAdd.triggered.connect(self.add_media)
        self.ui.actionEdit.triggered.connect(self.edit_media)
        self.ui.actionDelete.triggered.connect(self.delete_media)

        self.ui.actionAbout.triggered.connect(self.show_about)

    def add_media(self):
        """Добавление нового медиа"""
        dialog = MediaDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_data()

            if self.model.rowCount() > 0:
                self.ui.tableView.scrollToTop()
                self.ui.tableView.selectRow(0)

    def edit_media(self):
        """Редактирование выбранного медиа"""
        selection = self.ui.tableView.selectionModel()
        if not selection.hasSelection():
            QMessageBox.information(self, "Информация", "Выберите элемент для редактирования!")
            return

        selected_row = selection.selectedRows()[0].row()
        media_data = self.model.get_media_at_row(selected_row)

        if media_data:
            dialog = MediaDialog(self, media_data['id'])
            if dialog.exec() == QDialog.DialogCode.Accepted:
                updated_data = dialog.get_updated_data()

                if updated_data:
                    self.model.update_media(media_data['id'], updated_data)

                    self.update_status_bar()

                    self.ui.tableView.selectRow(selected_row)

    def delete_media(self):
        """Удаление выбранного медиа"""
        selection = self.ui.tableView.selectionModel()
        if not selection.hasSelection():
            QMessageBox.information(self, "Информация", "Выберите элемент для удаления!")
            return

        selected_row = selection.selectedRows()[0].row()
        media_data = self.model.get_media_at_row(selected_row)

        if media_data:
            reply = QMessageBox.question(
                self,
                "Подтверждение удаления",
                f"Вы уверены, что хотите удалить '{media_data['title']}'?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.db.delete_media(media_data['id'])
                self.model.remove_media(media_data['id'])

                self.update_status_bar()

                count = self.model.rowCount()
                self.setWindowTitle(f"MediaLib Organizer - {count} элементов")

    def apply_filters(self):
        """Применение фильтров"""
        filters = {}

        search_text = self.ui.searchEdit.text().strip()
        if search_text:
            filters['search'] = search_text

        category = self.ui.typeCombo.currentText()
        if category != "Все типы":
            filters['category'] = category

        status = self.ui.statusCombo.currentText()
        if status != "Все статусы":
            filters['status'] = status

        min_rating = self.ui.ratingSpin.value()
        if min_rating > 0:
            filters['min_rating'] = min_rating

        self.current_filters = filters
        self.load_data()

    def clear_filters(self):
        """Сброс фильтров"""
        self.ui.typeCombo.setCurrentIndex(0)
        self.ui.statusCombo.setCurrentIndex(0)
        self.ui.ratingSpin.setValue(0)
        self.ui.searchEdit.clear()
        self.current_filters = {}
        self.load_data()

    def show_statistics(self):
        """Отображение статистики"""
        stats = self.db.get_statistics()

        message = f"""Статистика коллекции:

Всего элементов: {stats['total']}
Просмотрено: {stats['viewed']}
В процессе: {stats['in_progress']}
Не просмотрено: {stats['not_viewed']}
Средний рейтинг: {stats['avg_rating']:.1f}/10

Распределение по категориям:"""

        for category_stat in stats['by_category']:
            if category_stat['count'] > 0:
                message += f"\n{category_stat['name']}: {category_stat['count']}"

        QMessageBox.information(self, "Статистика", message)

    def export_data(self):
        """Экспорт данных"""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Экспорт данных",
            "medialib_export.csv",
            "CSV файлы (*.csv);;Текстовые файлы (*.txt);;Все файлы (*)"
        )

        if file_path:
            try:
                import csv
                media_list = self.db.get_all_media()

                with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.DictWriter(f, fieldnames=[
                        'id', 'title', 'type', 'rating',
                        'status', 'notes', 'date', 'file_path'
                    ])
                    writer.writeheader()

                    for media in media_list:
                        row = {
                            'id': media['id'],
                            'title': media['title'],
                            'type': media.get('category_name', ''),
                            'rating': media['rating'],
                            'status': media['status'],
                            'notes': media.get('notes', ''),
                            'date': media.get('created_date', '')[:10] if media.get('created_date') else '',
                            'file_path': media.get('file_path', '')
                        }
                        writer.writerow(row)

                QMessageBox.information(self, "Успех", f"Данные экспортированы в {file_path}")

            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Ошибка при экспорте: {str(e)}")

    def show_about(self):
        """Отображение информации о программе"""
        about_text = """
        <h2>MediaLib Organizer</h2>
        <p>Версия 1.0</p>
        <p>Приложение для каталогизации коллекции фильмов и книг.</p>
        <p>Возможности:</p>
        <ul>
            <li>Добавление и редактирование медиа</li>
            <li>Назначение рейтинга и статуса</li>
            <li>Добавление заметок</li>
            <li>Фильтрация и поиск</li>
            <li>Статистика коллекции</li>
            <li>Экспорт данных</li>
        </ul>
        <p>© 2024 MediaLib Organizer</p>
        """

        QMessageBox.about(self, "О программе", about_text)

    def keyPressEvent(self, event):
        """Обработка нажатий клавиш"""
        if event.key() == Qt.Key.Key_F5:
            self.load_data()
        elif event.key() == Qt.Key.Key_A and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self.ui.tableView.selectAll()
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        """Обработка нажатий мыши"""
        if event.button() == Qt.MouseButton.RightButton:
            self.show_context_menu(event.pos())
        else:
            super().mousePressEvent(event)

    def show_context_menu(self, position):
        """Показ контекстного меню"""
        menu = QMenu(self)

        add_action = menu.addAction("Добавить")
        edit_action = menu.addAction("Редактировать")
        delete_action = menu.addAction("Удалить")
        menu.addSeparator()
        refresh_action = menu.addAction("Обновить (F5)")

        selection = self.ui.tableView.selectionModel()
        if not selection.hasSelection():
            edit_action.setEnabled(False)
            delete_action.setEnabled(False)

        action = menu.exec(self.mapToGlobal(position))

        if action == add_action:
            self.add_media()
        elif action == edit_action:
            self.edit_media()
        elif action == delete_action:
            self.delete_media()
        elif action == refresh_action:
            self.load_data()


def exception_hook(exctype, value, traceback_obj):
    """Глобальная обработка исключений"""
    error_msg = f"{exctype.__name__}: {value}\n\n"
    error_msg += "".join(traceback.format_tb(traceback_obj))

    print("Критическая ошибка:")
    print(error_msg)

    msg_box = QMessageBox()
    msg_box.setIcon(QMessageBox.Icon.Critical)
    msg_box.setWindowTitle("Критическая ошибка")
    msg_box.setText(f"Произошла ошибка:\n{exctype.__name__}: {value}")
    msg_box.setDetailedText(error_msg)
    msg_box.exec()


def main():
    """Точка входа в приложение"""
    sys.excepthook = exception_hook

    ensure_directories()

    app = QApplication(sys.argv)
    app.setApplicationName("MediaLib Organizer")
    app.setApplicationVersion("1.0")

    icon_path = "icons/default_cover.png"
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    try:
        window = MainWindow()
        window.show()

        sys.exit(app.exec())

    except Exception as e:
        error_msg = f"Не удалось запустить приложение:\n{str(e)}"
        print(error_msg)

        msg_box = QMessageBox()
        msg_box.setIcon(QMessageBox.Icon.Critical)
        msg_box.setWindowTitle("Ошибка запуска")
        msg_box.setText(error_msg)
        msg_box.exec()

        sys.exit(1)


if __name__ == "__main__":
    main()