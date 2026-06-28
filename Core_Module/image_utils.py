from PIL import Image
from io import BytesIO
from django.core.files.base import ContentFile
import os


def compress_image(image_field, max_width=1920, max_height=1080, quality=85):
    if not image_field or not hasattr(image_field, 'file'):
        return False

    try:
        img = Image.open(image_field)
    except Exception:
        return False

    if img.mode in ('RGBA', 'LA', 'P'):
        img = img.convert('RGB')

    changed = False

    if img.width > max_width or img.height > max_height:
        img.thumbnail((max_width, max_height), Image.LANCZOS)
        changed = True

    buffer = BytesIO()
    img.save(buffer, format='JPEG', quality=quality, optimize=True)
    buffer.seek(0)

    if buffer.tell() < image_field.size:
        name = os.path.splitext(image_field.name)[0] + '.jpg'
        image_field.save(name, ContentFile(buffer.read()), save=False)
        return True

    if changed:
        name = os.path.splitext(image_field.name)[0] + '.jpg'
        image_field.save(name, ContentFile(buffer.read()), save=False)
        return True

    return False
