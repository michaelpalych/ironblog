import os
import secrets
import math
from hmac import compare_digest
from flask import (Flask, render_template, request, redirect, url_for,
                   session, abort, send_from_directory)
from PIL import Image
from .database import connect, init_db, add_post, UPLOADS
from .image_utils import save_image

app = Flask(__name__)
app.secret_key = os.environ.get('BLOG_SECRET') or secrets.token_hex(32)
app.config['MAX_CONTENT_LENGTH'] = 24 * 1024 * 1024
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = os.environ.get('BLOG_HTTPS') == '1'
PER_PAGE = 3
init_db()


@app.before_request
def check_form():
    if 'csrf' not in session:
        session['csrf'] = secrets.token_hex(16)
    if request.method == 'POST':
        token = request.form.get('csrf', '')
        if not compare_digest(token.encode(), session['csrf'].encode()):
            abort(400)


@app.route('/')
def index():
    page = max(1, request.args.get('page', 1, type=int))
    with connect() as db:
        count = db.execute('SELECT COUNT(*) FROM posts').fetchone()[0]
        pages = max(1, math.ceil(count / PER_PAGE))
        if page > pages:
            abort(404)
        posts = db.execute('SELECT * FROM posts ORDER BY id DESC LIMIT ? OFFSET ?',
                           (PER_PAGE, (page - 1) * PER_PAGE)).fetchall()
    return render_template('index.html', posts=posts, page=page, pages=pages)


@app.route('/post/<int:post_id>')
def post(post_id):
    with connect() as db:
        item = db.execute('SELECT * FROM posts WHERE id = ?', (post_id,)).fetchone()
        if item is None:
            abort(404)
        gallery = db.execute('SELECT * FROM images WHERE post_id = ? ORDER BY id',
                             (post_id,)).fetchall()
    return render_template('post.html', post=item, gallery=gallery)


@app.route('/uploads/<name>')
def uploaded(name):
    return send_from_directory(UPLOADS, name)


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        password = os.environ.get('BLOG_PASSWORD', '')
        entered = request.form.get('password', '')
        if password and compare_digest(password.encode(), entered.encode()):
            session.clear()
            session['admin'] = True
            return redirect(url_for('create'))
        error = 'Неверный пароль или пароль не настроен.'
    return render_template('login.html', error=error)


@app.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


@app.route('/create', methods=['GET', 'POST'])
def create():
    if not session.get('admin'):
        return redirect(url_for('login'))
    error = None
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        main = request.files.get('main_image')
        gallery = [f for f in request.files.getlist('gallery') if f.filename]
        if not title or len(title) > 150 or not content or len(content) > 20000:
            error = 'Заполните заголовок и текст.'
        elif not main or not main.filename or not 1 <= len(gallery) <= 5:
            error = 'Добавьте основное изображение и от 1 до 5 дополнительных.'
        else:
            saved = []
            try:
                saved.append(save_image(main.stream))
                for file in gallery:
                    saved.append(save_image(file.stream))
            except (OSError, ValueError, Image.DecompressionBombError):
                for name in saved:
                    (UPLOADS / name).unlink(missing_ok=True)
                error = 'Не удалось обработать изображение. Используйте JPEG, PNG или WEBP.'
            else:
                try:
                    post_id = add_post(title, content, saved[0], saved[1:])
                except Exception:
                    for name in saved:
                        (UPLOADS / name).unlink(missing_ok=True)
                    raise
                return redirect(url_for('post', post_id=post_id))
    return render_template('create.html', error=error)


if __name__ == '__main__':
    app.run()
