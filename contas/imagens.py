"""Tratamento da foto de perfil: corta em quadrado, reduz e regrava como JPEG.

Regravar a imagem com o Pillow também descarta metadados (EXIF, com localização do celular)
e qualquer coisa estranha escondida no arquivo original.
"""
from io import BytesIO

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

TAMANHO_AVATAR = 256


def processar_avatar(arquivo) -> ContentFile:
    imagem = Image.open(arquivo)
    imagem = ImageOps.exif_transpose(imagem)  # respeita a rotação da câmera
    imagem = imagem.convert("RGB")  # PNG com transparência, CMYK etc. viram RGB
    imagem = ImageOps.fit(imagem, (TAMANHO_AVATAR, TAMANHO_AVATAR), Image.Resampling.LANCZOS)
    saida = BytesIO()
    imagem.save(saida, format="JPEG", quality=85, optimize=True)
    return ContentFile(saida.getvalue())
