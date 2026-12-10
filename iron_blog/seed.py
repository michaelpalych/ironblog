# Optional: add six sample posts to an empty database.
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from .database import init_db, connect, add_post
from .image_utils import save_image

POSTS = [
    ('Жим штанги лёжа', 'В жиме лёжа важно сохранять устойчивое положение ног и контролировать движение штанги. Вес стоит повышать постепенно, когда все запланированные повторения выполнены с хорошей техникой.', 'BENCH PRESS'),
    ('Тренировка спины', 'Вертикальные и горизонтальные тяги удобно сочетать в одной тренировке. Необходимо контролировать движение и избегать резких рывков. Результаты можно записывать в тренировочный дневник.', 'BACK TRAINING'),
    ('Тренировка ног', 'Жим ногами, сгибания и разгибания ног позволяют разнообразить тренировку. Рабочий вес подбирают с учётом техники и индивидуальных возможностей.', 'LEG DAY'),
    ('Упражнения на бицепс', 'Сгибания рук с гантелями и упражнения на скамье Скотта помогают разнообразить нагрузку. Полезно контролировать положение локтей и не раскачивать корпус.', 'BICEPS'),
    ('Упражнения на трицепс', 'Разгибания рук на блоке можно добавить после основных жимовых упражнений. Главное — контролировать движение и подбирать комфортный рабочий вес.', 'TRICEPS'),
    ('Дневник тренировок', 'В дневнике удобно фиксировать упражнения, рабочие веса, количество подходов и повторений. Сравнение записей помогает отслеживать прогресс и планировать следующие занятия.', 'TRAINING LOG'),
]


def illustration(label, number, detail=False):
    # Simple original graphic, not a photograph.
    image = Image.new('RGB', (800, 480), '#242424')
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=35)
    small = ImageFont.load_default(size=22)
    draw.text((40, 35), f'WORKOUT / {number:02}', font=small, fill='#d4a36a')
    draw.text((400, 120), label, font=font, anchor='mm', fill='white')
    if detail:
        for i, caption in enumerate(['EXERCISE', 'SETS', 'REPS']):
            x = 70 + i * 225
            draw.rectangle((x, 195, x + 210, 330), outline='#d4a36a', width=3)
            draw.text((x + 105, 263), caption, anchor='mm', font=small, fill='white')
    else:
        draw.rounded_rectangle((140, 250, 660, 270), 8, fill='#bfc0c2')
        for x in (180, 225, 540, 585):
            draw.rounded_rectangle((x, 185, x + 35, 335), 7, fill='#d4a36a')
    draw.text((40, 430), 'ILLUSTRATION', font=small, fill='#a0a0a0')
    buffer = BytesIO()
    image.save(buffer, 'PNG')
    buffer.seek(0)
    return save_image(buffer)


if __name__ == '__main__':
    init_db()
    with connect() as db:
        count = db.execute('SELECT COUNT(*) FROM posts').fetchone()[0]
    if count:
        print('Database is not empty. Nothing added.')
    else:
        for i, (title, text, label) in enumerate(POSTS, 1):
            add_post(title, text, illustration(label, i), [illustration(label, i, True)])
        print('Six posts added.')
