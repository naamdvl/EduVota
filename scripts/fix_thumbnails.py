"""Script opcional para regenerar thumbnails de candidatos en static/images/candidates

Uso:
    python scripts/fix_thumbnails.py

Esto sobrescribirá las imágenes existentes con versiones redimensionadas (haz backup si lo necesitas).
"""
import os
from utils.image_utils import save_resized_image, allowed_extension

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
IMAGES_DIR = os.path.join(BASE, 'static', 'images', 'candidates')

if not os.path.isdir(IMAGES_DIR):
    print('No existe el directorio de imágenes:', IMAGES_DIR)
    exit(1)

files = [f for f in os.listdir(IMAGES_DIR) if allowed_extension(f)]
print('Encontradas', len(files), 'imágenes')

for fname in files:
    path = os.path.join(IMAGES_DIR, fname)
    try:
        # Abrir como file-like para pasar a save_resized_image
        with open(path, 'rb') as fh:
            class FS:
                def __init__(self, stream, filename):
                    self.stream = stream
                    self.filename = filename
            fs = FS(fh, fname)
            save_resized_image(fs, IMAGES_DIR, filename=fname)
        print('Procesada', fname)
    except Exception as e:
        print('Error procesando', fname, e)
print('Fin')
