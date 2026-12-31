"""Convierte el logotipo institucional a una sola tinta, con fondo transparente, para el grabado.

Uso: python herramientas/logo_una_tinta.py ENTRADA.png SALIDA.png RRGGBB
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

entrada, salida, color = sys.argv[1:4]
imagen = Image.open(entrada).convert('RGB')
tinta = np.clip((255 - np.asarray(imagen, dtype=float).min(axis=2)) / 110, 0, 1)
mascara = Image.fromarray((tinta * 255).astype('uint8'))
# Se amplía cuatro veces y se recalcula el borde para que el contorno quede nítido.
mascara = mascara.resize((imagen.width * 4, imagen.height * 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2))
alfa = np.clip((np.asarray(mascara, dtype=float) - 108) / 40, 0, 1) * 255
resultado = np.zeros((*alfa.shape, 4), 'uint8')
resultado[..., :3] = tuple(bytes.fromhex(color))
resultado[..., 3] = alfa
Image.fromarray(resultado).save(salida, optimize=True)
