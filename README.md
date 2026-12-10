# IRON BLOG

Лабораторная работа № 3 «Тематический блог», вариант А.

Сайт: https://iron.segalproject.ru/

Личный дневник силовых тренировок. Python, Flask, SQLite, Jinja2, Pillow, HTML и CSS. Публикации с галереей, автоматические водяные знаки, пагинация по три записи и вход администратора.

## Запуск (Windows, PowerShell)

Из корня репозитория:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:BLOG_PASSWORD = "local-demo-password"
.\.venv\Scripts\python.exe -m iron_blog.seed
.\.venv\Scripts\python.exe -m iron_blog.app
```

Откройте http://127.0.0.1:5000/. Пароль задаётся переменной BLOG_PASSWORD. Команда seed необязательна: она добавляет шесть демонстрационных записей только в пустую базу. База и загруженные изображения создаются в iron_blog/data/.

## Структура

- iron_blog/app.py — маршруты Flask, авторизация, формы и пагинация.
- iron_blog/database.py — SQLite, таблицы posts и images.
- iron_blog/image_utils.py — обработка изображений и водяные знаки.
- iron_blog/seed.py — демонстрационные публикации.
- iron_blog/templates/ — шаблоны Jinja2.
- iron_blog/static/style.css — оформление.

Пагинация использует SQL LIMIT и OFFSET. Галерея связана с публикацией через внешний ключ post_id. SQL-запросы параметризованы, Jinja2 экранирует пользовательский текст, POST-формы защищены CSRF-токеном.

## Развёртывание

На SpaceWeb используется Python 3.11 и WSGI. Точка входа — iron_blog.app:app. Серверный конфигурационный файл хранится за пределами публичной директории и не входит в репозиторий. Для публичного запуска задаются уникальный пароль BLOG_PASSWORD, постоянный случайный BLOG_SECRET и BLOG_HTTPS=1. Данные и изображения должны храниться в постоянном каталоге (при необходимости задаётся BLOG_DATA_DIR). Встроенный сервер Flask предназначен только для разработки. Для публичной эксплуатации рекомендуется ограничить частоту попыток входа.
