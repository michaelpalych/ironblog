from uuid import uuid4
from PIL import Image, ImageDraw, ImageFont, ImageOps
from .database import UPLOADS


def save_image(file):
    # Decode the actual image instead of trusting the filename.
    with Image.open(file) as original:
        if original.format not in ('JPEG', 'PNG', 'WEBP'):
            raise ValueError('Only JPEG, PNG and WEBP are supported')
        if original.width * original.height > 20_000_000:
            raise ValueError('Image is too large')
        image = ImageOps.exif_transpose(original).convert('RGB')
        image.thumbnail((1600, 1600))

    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=max(12, min(30, image.width // 30)))
    draw.text((image.width - 8, image.height - 8), 'IRON BLOG',
              font=font, anchor='rb', fill='white', stroke_width=2,
              stroke_fill='black')
    name = uuid4().hex + '.jpg'
    image.save(UPLOADS / name, quality=88)
    return name
