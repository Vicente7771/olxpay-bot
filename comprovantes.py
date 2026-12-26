"""Comprovante OLX (PNG) + delega o recibo Pix para o recibo_bradesco."""
import io
import os
import requests
from PIL import Image, ImageDraw, ImageFont


def _font(size: int, bold: bool = False):
    candidatos = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for caminho in candidatos:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, size)
    return ImageFont.load_default()


def _moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _baixar_foto(anuncio, max_w=750, max_h=420):
    for url in (anuncio.fotos or []):
        try:
            r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            img = Image.open(io.BytesIO(r.content)).convert("RGB")
            img.thumbnail((max_w, max_h))
            return img
        except Exception:
            continue
    return None


def gerar_comprovante_olx(anuncio, compradora: str, codigo: str, caminho: str) -> str:
    W, H = 750, 1500
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    # Header
    d.text((30, 30), "Detalhes da compra", font=_font(34, True), fill=(30, 30, 30))
    d.text((620, 38), "Ajuda", font=_font(24), fill=(106, 50, 173))
    y = 110
    # Card: produto
    d.rounded_rectangle([20, y, W - 20, y + 480], radius=16, fill=(255, 255, 255), outline=(220, 220, 220), width=2)
    foto = _baixar_foto(anuncio)
    if foto:
        img.paste(foto, (30, y + 10))
    else:
        d.rectangle([30, y + 10, 720, y + 430], fill=(106, 50, 173))
        d.text((330, y + 200), "OLX", font=_font(60, True), fill=(255, 255, 255))
    d.text((30, y + 440), anuncio.titulo or "Produto", font=_font(24, True), fill=(30, 30, 30))
    y += 500
    # Card: metodo Pix
    d.rounded_rectangle([20, y, W - 20, y + 130], radius=16, fill=(255, 255, 255), outline=(220, 220, 220), width=2)
    d.text((30, y + 20), "Método de pagamento", font=_font(24, True), fill=(30, 30, 30))
    d.text((30, y + 65), "Pix", font=_font(24), fill=(80, 80, 80))
    y += 150
    # Card: resumo
    d.rounded_rectangle([20, y, W - 20, y + 160], radius=16, fill=(106, 50, 173))
    d.text((30, y + 20), "Resumo do pedido", font=_font(24, True), fill=(255, 255, 255))
    d.text((30, y + 65), f"Total: {_moeda(anuncio.preco)}", font=_font(28, True), fill=(255, 255, 255))
    d.text((30, y + 110), f"Compradora: {compradora}", font=_font(22), fill=(255, 255, 255))
    y += 180
    # Banner
    d.rounded_rectangle([20, y, W - 20, y + 90], radius=16, fill=(223, 243, 228))
    d.text((30, y + 28), "✅ Compra protegida pela OLX Pay", font=_font(24, True), fill=(29, 122, 69))
    img.save(caminho)
    return caminho


def gerar_comprovante_pix(valor: float, nome_compradora: str, caminho: str) -> str:
    from recibo_bradesco import gerar_recibo_pix_pdf
    return gerar_recibo_pix_pdf(valor, nome_compradora, caminho)
