"""
Модуль для работы с базой данных SQLite
"""
import sqlite3
from pathlib import Path
from datetime import datetime


class DatabaseManager:
    """Класс для управления базой данных"""

    def __init__(self, db_path="medialib.db"):
        """
        Инициализация подключения к базе данных

        Args:
            db_path (str): Путь к файлу базы данных
        """
        self.db_path = db_path
        self.init_database()

    def get_connection(self):
        """Получение подключения к базе данных"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self):
        """Инициализация структуры базы данных"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Создание таблицы категорий
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE
                )
            """)

            # Создание таблицы медиа
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS media (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    category_id INTEGER,
                    rating INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'Не просмотрено',
                    notes TEXT,
                    cover_path TEXT,
                    file_path TEXT,
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_modified TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (category_id) REFERENCES categories (id)
                )
            """)

            # Создание индексов для ускорения поиска
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_media_title ON media(title)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_media_status ON media(status)
            """)

            # Добавление базовых категорий
            self._add_default_categories(conn)

            conn.commit()

    def _add_default_categories(self, conn):
        """Добавление категорий по умолчанию"""
        cursor = conn.cursor()
        default_categories = ['Фильм', 'Книга', 'Сериал', 'Игра']

        for category in default_categories:
            try:
                cursor.execute(
                    "INSERT OR IGNORE INTO categories (name) VALUES (?)",
                    (category,)
                )
            except sqlite3.IntegrityError:
                pass

    def add_media(self, title, category_id, rating=0, status="Не просмотрено",
                  notes="", cover_path="", file_path=""):
        """
        Добавление новой записи о медиа

        Args:
            title (str): Название
            category_id (int): ID категории
            rating (int): Рейтинг от 0 до 10
            status (str): Статус просмотра
            notes (str): Заметки
            cover_path (str): Путь к обложке
            file_path (str): Путь к файлу

        Returns:
            int: ID созданной записи
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO media 
                (title, category_id, rating, status, notes, cover_path, file_path, last_modified)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, category_id, rating, status, notes, cover_path, file_path,
                  datetime.now().isoformat()))
            conn.commit()
            return cursor.lastrowid

    def update_media(self, media_id, **kwargs):
        """
        Обновление записи о медиа

        Args:
            media_id (int): ID записи
            **kwargs: Поля для обновления
        """
        if not kwargs:
            return

        with self.get_connection() as conn:
            cursor = conn.cursor()
            set_clause = ", ".join([f"{key} = ?" for key in kwargs.keys()])
            values = list(kwargs.values())
            values.append(datetime.now().isoformat())  # last_modified
            values.append(media_id)

            cursor.execute(f"""
                UPDATE media 
                SET {set_clause}, last_modified = ?
                WHERE id = ?
            """, values)
            conn.commit()

    def delete_media(self, media_id):
        """
        Удаление записи о медиа

        Args:
            media_id (int): ID записи
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM media WHERE id = ?", (media_id,))
            conn.commit()

    def get_all_media(self, filters=None):
        """
        Получение всех записей с возможностью фильтрации

        Args:
            filters (dict): Словарь фильтров

        Returns:
            list: Список записей
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
                SELECT m.*, c.name as category_name 
                FROM media m
                LEFT JOIN categories c ON m.category_id = c.id
                WHERE 1=1
            """
            params = []

            if filters:
                if filters.get('category') and filters['category'] != 'Все типы':
                    query += " AND c.name = ?"
                    params.append(filters['category'])

                if filters.get('status') and filters['status'] != 'Все статусы':
                    query += " AND m.status = ?"
                    params.append(filters['status'])

                if filters.get('min_rating'):
                    query += " AND m.rating >= ?"
                    params.append(filters['min_rating'])

                if filters.get('search'):
                    query += " AND (m.title LIKE ? OR m.notes LIKE ?)"
                    params.append(f"%{filters['search']}%")
                    params.append(f"%{filters['search']}%")

            query += " ORDER BY m.last_modified DESC"

            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_categories(self):
        """Получение всех категорий"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM categories ORDER BY name")
            return [dict(row) for row in cursor.fetchall()]

    def get_statistics(self):
        """Получение статистики по коллекции"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN status = 'Просмотрено' THEN 1 ELSE 0 END) as viewed,
                    SUM(CASE WHEN status = 'В процессе' THEN 1 ELSE 0 END) as in_progress,
                    SUM(CASE WHEN status = 'Не просмотрено' THEN 1 ELSE 0 END) as not_viewed,
                    AVG(rating) as avg_rating
                FROM media
            """)

            stats = dict(cursor.fetchone())
            stats['avg_rating'] = float(stats['avg_rating']) if stats['avg_rating'] else 0

            # Статистика по категориям
            cursor.execute("""
                SELECT c.name, COUNT(m.id) as count
                FROM categories c
                LEFT JOIN media m ON c.id = m.category_id
                GROUP BY c.id
                ORDER BY count DESC
            """)

            stats['by_category'] = [dict(row) for row in cursor.fetchall()]

            return stats

    def get_media_by_id(self, media_id):
        """
        Получение записи по ID

        Args:
            media_id (int): ID записи

        Returns:
            dict: Данные записи или None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT m.*, c.name as category_name 
                FROM media m
                LEFT JOIN categories c ON m.category_id = c.id
                WHERE m.id = ?
            """, (media_id,))

            row = cursor.fetchone()
            return dict(row) if row else None

    def get_category_id_by_name(self, category_name):
        """
        Получение ID категории по имени

        Args:
            category_name (str): Имя категории

        Returns:
            int: ID категории или None
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM categories WHERE name = ?", (category_name,))
            row = cursor.fetchone()
            return row['id'] if row else None