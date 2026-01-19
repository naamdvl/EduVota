from PIL import Image, ImageOps
import os

# Tamaño por defecto para thumbnails (ancho, alto)
DEFAULT_SIZE = (400, 300)

ALLOWED_EXT = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_extension(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT

def save_resized_image(file_storage, dest_folder, filename=None, target_size=DEFAULT_SIZE, crop=True, quality=85):
    """Guarda la imagen subida redimensionada en dest_folder.

    Args:
        file_storage: objeto FileStorage de Flask (request.files['...'])
        dest_folder: carpeta destino (ruta relativa o absoluta)
        filename: nombre final (si None, se usará file_storage.filename)
        target_size: tupla (width, height)
        crop: si True, hace crop central para cubrir el tamaño exacto; si False, hace thumbnail manteniendo proporción
        quality: calidad para JPEG

    Returns:
        nombre de archivo guardado (str)
    """
    if not file_storage or file_storage.filename == '':
        raise ValueError('No se proporcionó archivo')

    if not allowed_extension(file_storage.filename):
        raise ValueError('Extensión no permitida')

    os.makedirs(dest_folder, exist_ok=True)

    # Nombre de archivo
    if not filename:
        filename = file_storage.filename

    path = os.path.join(dest_folder, filename)

    img = Image.open(file_storage.stream)
    img = ImageOps.exif_transpose(img)

    if crop:
        # Crop central para mantener aspecto target
        img_ratio = img.width / img.height
        target_ratio = target_size[0] / target_size[1]
        if img_ratio > target_ratio:
            # más ancho -> recortar los lados
            new_height = img.height
            new_width = int(target_ratio * new_height)
        else:
            new_width = img.width
            new_height = int(new_width / target_ratio)

        left = (img.width - new_width) // 2
        top = (img.height - new_height) // 2
        right = left + new_width
        bottom = top + new_height
        img = img.crop((left, top, right, bottom))
        img = img.resize(target_size, Image.LANCZOS)
    else:
        img.thumbnail(target_size, Image.LANCZOS)

    # Guardar con mime según extensión
    ext = filename.rsplit('.', 1)[1].lower()
    save_kwargs = {}
    if ext in ('jpg', 'jpeg'):
        save_kwargs['quality'] = quality
        save_kwargs['optimize'] = True

    img.save(path, **save_kwargs)

    return filename
