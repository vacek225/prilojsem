"""
Модели данных для приложения
"""
from PyQt6.QtCore import QAbstractTableModel, Qt, QModelIndex
from PyQt6.QtGui import QIcon, QPixmap, QColor
import os


class MediaTableModel(QAbstractTableModel):
    """Модель таблицы для отображения медиа"""

    COLUMNS = ['ID', 'Название', 'Тип', 'Рейтинг', 'Статус', 'Заметки', 'Дата']
    COL_ID = 0
    COL_TITLE = 1
    COL_TYPE = 2
    COL_RATING = 3
    COL_STATUS = 4
    COL_NOTES = 5
    COL_DATE = 6

    def __init__(self, data=None, parent=None):
        """
        Инициализация модели

        Args:
            data (list): Данные для отображения
            parent: Родительский объект
        """
        super().__init__(parent)
        self._data = data or []
        self._headers = self.COLUMNS

    def rowCount(self, parent=QModelIndex()):
        """
        Количество строк

        Args:
            parent: Родительский индекс

        Returns:
            int: Количество строк
        """
        if parent.isValid():
            return 0
        return len(self._data)

    def columnCount(self, parent=QModelIndex()):
        """
        Количество колонок

        Args:
            parent: Родительский индекс

        Returns:
            int: Количество колонок
        """
        if parent.isValid():
            return 0
        return len(self._headers)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        """
        Получение данных для отображения

        Args:
            index: Индекс ячейки
            role: Роль данных

        Returns:
            Любой: Данные в зависимости от роли
        """
        if not index.isValid():
            return None

        row = index.row()
        col = index.column()

        if row >= len(self._data) or row < 0:
            return None

        media_item = self._data[row]

        if role == Qt.ItemDataRole.DisplayRole:
            if col == self.COL_ID:
                return str(media_item.get('id', ''))
            elif col == self.COL_TITLE:
                return media_item.get('title', '')
            elif col == self.COL_TYPE:
                return media_item.get('category_name', '')
            elif col == self.COL_RATING:
                rating = media_item.get('rating', 0)
                return f"{rating}/10" if rating > 0 else "Нет рейтинга"
            elif col == self.COL_STATUS:
                return media_item.get('status', '')
            elif col == self.COL_NOTES:
                notes = media_item.get('notes', '')
                if notes:
                    # Убираем переносы строк для отображения в таблице
                    notes = notes.replace('\n', ' ').replace('\r', '')
                    return notes[:50] + "..." if len(notes) > 50 else notes
                return ""
            elif col == self.COL_DATE:
                date_str = media_item.get('created_date', '')
                return date_str[:10] if date_str else ''

        elif role == Qt.ItemDataRole.DecorationRole:
            if col == self.COL_RATING:
                rating = media_item.get('rating', 0)
                if rating >= 8:
                    return QIcon.fromTheme("starred")  # Используем системную иконку
                elif rating >= 5:
                    return QIcon.fromTheme("starred-symbolic")

        elif role == Qt.ItemDataRole.TextAlignmentRole:
            if col in [self.COL_ID, self.COL_RATING]:
                return Qt.AlignmentFlag.AlignCenter

        elif role == Qt.ItemDataRole.ToolTipRole:
            if col == self.COL_NOTES:
                notes = media_item.get('notes', '')
                file_path = media_item.get('file_path', '')
                tooltip = notes if notes else "Нет заметок"
                if file_path:
                    tooltip += f"\n\nПуть: {file_path}"
                return tooltip
            elif col == self.COL_TITLE:
                title = media_item.get('title', '')
                date_str = media_item.get('created_date', '')
                date_display = f"Добавлено: {date_str[:10]}" if date_str else ""
                return f"{title}\n{date_display}"

        elif role == Qt.ItemDataRole.UserRole:
            return media_item

        elif role == Qt.ItemDataRole.BackgroundRole:
            status = media_item.get('status', '')
            if status == 'Просмотрено':
                return QColor(220, 255, 220)  # Светло-зеленый
            elif status == 'В процессе':
                return QColor(255, 255, 200)  # Светло-желтый
            elif status == 'Отложено':
                return QColor(255, 220, 220)  # Светло-красный

        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        """
        Получение данных заголовка

        Args:
            section: Номер секции
            orientation: Ориентация (горизонтальная/вертикальная)
            role: Роль данных

        Returns:
            Любой: Данные заголовка
        """
        if role == Qt.ItemDataRole.DisplayRole:
            if orientation == Qt.Orientation.Horizontal:
                if section < len(self._headers):
                    return self._headers[section]
            elif orientation == Qt.Orientation.Vertical:
                return str(section + 1)

        return None

    def set_data(self, data):
        """
        Установка новых данных

        Args:
            data (list): Новые данные
        """
        self.beginResetModel()
        self._data = data
        self.endResetModel()

    def get_media_at_row(self, row):
        """
        Получение данных медиа по строке

        Args:
            row (int): Номер строки

        Returns:
            dict: Данные медиа или None
        """
        if 0 <= row < len(self._data):
            return self._data[row]
        return None

    def clear(self):
        """Очистка всех данных"""
        self.beginResetModel()
        self._data = []
        self.endResetModel()

    def add_media(self, media_item):
        """
        Добавление нового медиа

        Args:
            media_item (dict): Данные медиа
        """
        self.beginInsertRows(QModelIndex(), len(self._data), len(self._data))
        self._data.append(media_item)
        self.endInsertRows()

    def update_media(self, media_id, updated_data):
        """
        Обновление существующего медиа

        Args:
            media_id (int): ID медиа
            updated_data (dict): Обновленные данные
        """
        for i, item in enumerate(self._data):
            if item.get('id') == media_id:
                self._data[i].update(updated_data)
                self.dataChanged.emit(
                    self.index(i, 0),
                    self.index(i, self.columnCount() - 1)
                )
                return True
        return False

    def remove_media(self, media_id):
        """
        Удаление медиа

        Args:
            media_id (int): ID медиа
        """
        for i, item in enumerate(self._data):
            if item.get('id') == media_id:
                self.beginRemoveRows(QModelIndex(), i, i)
                del self._data[i]
                self.endRemoveRows()
                return True
        return False