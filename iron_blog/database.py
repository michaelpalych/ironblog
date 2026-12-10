import sqlite3
from contextlib import contextmanager
from pathlib import Path
import os

DATA = Path(os.environ.get('BLOG_DATA_DIR', Path(__file__).parent / 'data'))
DATA.mkdir(parents=True, exist_ok=True)
UPLOADS = DATA / 'uploads'
UPLOADS.mkdir(exist_ok=True)


@contextmanager
def connect():
    db = sqlite3.connect(DATA / 'blog.db')
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    try:
        with db:
            yield db
    finally:
        db.close()


def init_db():
    with connect() as db:
        db.executescript('''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                main_image TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS images (
                id INTEGER PRIMARY KEY,
                post_id INTEGER NOT NULL REFERENCES posts(id) ON DELETE CASCADE,
                image_path TEXT NOT NULL
            );
        ''')


def add_post(title, content, main_image, gallery):
    with connect() as db:
        cursor = db.execute(
            'INSERT INTO posts (title, content, main_image) VALUES (?, ?, ?)',
            (title, content, main_image)
        )
        post_id = cursor.lastrowid
        db.executemany('INSERT INTO images (post_id, image_path) VALUES (?, ?)',
                       [(post_id, name) for name in gallery])
    return post_id
