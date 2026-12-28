"""Images corporate fixes pour en-tête/pied NEXTGEN (PDF et DOCX).

Rendu PNG déterministe à partir du logo du dépôt : aucune ressource externe,
aucun secret, aucune écriture de fichiers temporaire.
"""
from __future__ import annotations

from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, UnidentifiedImageError

NAVY = (12, 43, 80)
GREEN = (4, 139, 91)
WHITE = (255, 255, 255)
GREY = (224, 229, 233)

# Source unique, également utilisée par les sorties non graphiques.
from modules.documents.legal_identity import COMPANY, ADDRESS, RC, AI, NIF, NIS, EMAIL


def _font(size: int, bold: bool = False):
    candidates = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    )
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    # Les images sont imprimées à taille fixe : un bitmap 10 px rendait les
    # mentions presque illisibles sur Streamlit Cloud quand les TTF système
    # étaient absents. Pillow fournit une fonte intégrée redimensionnable.
    return ImageFont.load_default(size=size)


def _png(image: Image.Image) -> bytes:
    out = BytesIO()
    image.save(out, format="PNG", optimize=True)
    return out.getvalue()


@lru_cache(maxsize=8)
def branded_images(logo_path: str | bytes | None = None) -> tuple[bytes, bytes]:
    """Images A4 bord à bord ; l'en-tête reproduit la structure approuvée."""
    header = Image.new("RGB", (1500, 330), WHITE)
    d = ImageDraw.Draw(header)
    if logo_path:
        try:
            source = BytesIO(logo_path) if isinstance(logo_path, bytes) else Path(logo_path)
            with Image.open(source) as original:
                logo = original.convert("RGB")
                if logo.width > 2 * logo.height and logo.height > 450:
                    # JPEG officiel 2048x868 : utiliser uniquement le symbole
                    # géométrique. Le mot-symbole reste du texte haute netteté,
                    # et non une image de 385 px redimensionnée.
                    symbol = logo.crop((
                        round(logo.width * 0.273),
                        round(logo.height * 0.017),
                        round(logo.width * 0.684),
                        round(logo.height * 0.428),
                    ))
                    symbol.thumbnail((310, 150), Image.Resampling.LANCZOS)
                    header.paste(symbol, (125 + (310 - symbol.width) // 2,
                                          19 + (150 - symbol.height) // 2))
                    word = "NEXTGEN"
                    subtitle = "BUILDING SOLUTIONS"
                    word_font = _font(56, True)
                    sub_font = _font(24, True)
                    bounds = d.textbbox((0, 0), word, font=word_font)
                    bounds2 = d.textbbox((0, 0), subtitle, font=sub_font)
                    d.text((280 - (bounds[2] - bounds[0]) / 2, 174),
                           word, font=word_font, fill=NAVY)
                    d.text((280 - (bounds2[2] - bounds2[0]) / 2, 244),
                           subtitle, font=sub_font, fill=NAVY)
                else:
                    # Ancien format, conservé pour les exports personnalisés
                    # quand l'utilisateur téléverse un autre logo.
                    mask = ImageChops.difference(
                        logo, Image.new("RGB", logo.size, WHITE))
                    mask = mask.convert("L").point(
                        lambda pixel: 255 if pixel > 42 else 0)
                    bounds = mask.getbbox()
                    if bounds:
                        logo = logo.crop(bounds)
                    logo.thumbnail((385, 270), Image.Resampling.LANCZOS)
                    header.paste(logo, (75 + (410 - logo.width)//2,
                                        15 + (275 - logo.height)//2))
        except (OSError, ValueError, UnidentifiedImageError):
            pass
    d.line((514, 67, 514, 277), fill=NAVY, width=3)
    d.text((565, 100), "SARL NEXT GENRATION", font=_font(49, True), fill=NAVY)
    d.text((565, 165), "BUILDING SOLUTIONS", font=_font(49, True), fill=NAVY)
    d.polygon([(1430, 0), (1500, 0), (1500, 234), (1333, 234)], fill=NAVY)
    d.polygon([(1492, 62), (1500, 62), (1500, 257), (1391, 257)], fill=GREEN)
    d.rectangle((45, 307, 665, 312), fill=NAVY)
    d.polygon([(672,307),(886,307),(877,312),(665,312)], fill=GREEN)
    d.rectangle((897, 307, 1450, 312), fill=NAVY)

    footer = Image.new("RGB", (1500, 174), WHITE)
    fd = ImageDraw.Draw(footer)
    fd.rectangle((45, 2, 1455, 6), fill=NAVY)
    fd.rectangle((535, 2, 965, 6), fill=GREEN)
    # Chaque document PDF et DOCX utilisant la charte a le MEME
    # pied legal : aucun champ et aucune adresse historique ne survit.
    lines = (
        (COMPANY, 25, True),
        ("Adresse de Facturation : " + ADDRESS, 21, False),
        ("RC : " + RC + "   |   AI : " + AI +
         "   |   NIF : " + NIF + "   |   NIS : " + NIS, 20, False),
        ("E-mail entreprise : " + EMAIL, 20, False),
    )
    for y, (label, font_size, weight) in zip((17, 53, 92, 131), lines):
        font = _font(font_size, weight)
        bbox = fd.textbbox((0, 0), label, font=font)
        text_width = bbox[2] - bbox[0]
        if text_width > 1430:
            raise ValueError("Mentions légales trop larges pour le pied A4")
        fd.text(((1500 - text_width) / 2, y), label,
                fill=NAVY, font=font)
    return _png(header), _png(footer)
