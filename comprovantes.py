"""Gera as duas imagens fake: comprovante da OLX (PNG) e recibo Pix (PDF Bradesco)."""
import os
import requests
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO

from recibo_bradesco import gerar_recibo_pix_pdf

ROXO = (106, 50, 173)
ROXO_ESCURO = (74, 20, 140)
VERDE = (46, 184, 98)
VERDE_CLARO = (232, 245, 238)
CINZA = (245, 245, 247)
BRANCO = (255, 255, 255)
PRETO = (32, 32, 38)
CINZA_TXT = (120, 120, 130)
CINZA_BORDA = (224, 224, 228)
TEAL = (0, 176, 176)


def _font(size, bold=False):
    nomes = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
    ]
    for n in nomes:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _moeda(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _moeda_curta(v):
    return f"R$ {v:,.0f}".replace(",", ".")


def _baixar_foto(url, size=(120, 120)):
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        img = Image.open(BytesIO(r.content)).convert("RGB")
        img = img.resize(size, Image.LANCZOS)
        return img
    except Exception:
        return Image.new("RGB", size, (200, 200, 205))


def gerar_comprovante_olx(anuncio, compradora, codigo_venda, caminho="comprovante_olx.png", desconto=0):
    """Gera o comprovante OLX estilo 'Detalhes da compra' do app."""
    valor_final = anuncio.preco * (1 - desconto / 100) if desconto else anuncio.preco
    W, H = 750, 1500
    img = Image.new("RGB", (W, H), CINZA)
    d = ImageDraw.Draw(img)

    f_titulo = _font(28, bold=True)
    f_grande = _font(34, bold=True)
    f_medio = _font(24, bold=True)
    f_normal = _font(22)
    f_peq = _font(19)
    f_mini = _font(16)

    d.rectangle([0, 0, W, 90], fill=BRANCO)
    d.text((25, 28), "\u2190", font=_font(30), fill=ROXO)
    tw = d.textlength("Detalhes da compra", font=f_titulo)
    d.text(((W - tw) / 2, 28), "Detalhes da compra", font=f_titulo, fill=PRETO)
    d.text((W - 100, 30), "Ajuda", font=f_normal, fill=ROXO)

    y = 110

    card_h = 200
    d.rounded_rectangle([20, y, W - 20, y + card_h], radius=16, fill=BRANCO)
    d.ellipse([50, y + 25, 90, y + 65], fill=ROXO)
    d.text((60, y + 30), "\u2713", font=_font(24, bold=True), fill=BRANCO)
    d.line([70, y + 65, 70, y + 130], fill=CINZA_BORDA, width=3)
    d.ellipse([55, y + 130, 85, y + 160], outline=CINZA_BORDA, width=3)
    d.text((110, y + 25), "Confirmacao do pagamento", font=f_medio, fill=PRETO)
    d.text((110, y + 58), "Pagamento aprovado", font=f_normal, fill=VERDE)
    d.text((110, y + 105), "Recebemos seu pedido", font=f_medio, fill=PRETO)
    d.text((110, y + 138), "Aguardando confirmacao do vendedor", font=f_peq, fill=CINZA_TXT)
    y += card_h + 20

    card_h = 160
    d.rounded_rectangle([20, y, W - 20, y + card_h], radius=16, fill=BRANCO)
    foto_url = anuncio.fotos[0] if anuncio.fotos else ""
    if foto_url:
        foto = _baixar_foto(foto_url, (120, 120))
        img.paste(foto, (45, y + 20))
    else:
        d.rounded_rectangle([45, y + 20, 165, y + 140], radius=10, fill=(200, 200, 205))
    titulo = anuncio.titulo[:35].upper()
    d.text((185, y + 30), titulo, font=f_medio, fill=PRETO)
    d.text((185, y + 70), f"Pedido  {codigo_venda}", font=f_peq, fill=CINZA_TXT)
    d.text((W - 60, y + 60), "\u203a", font=_font(36), fill=CINZA_TXT)
    y += card_h + 20

    card_h = 140
    d.rounded_rectangle([20, y, W - 20, y + card_h], radius=16, fill=BRANCO)
    d.text((50, y + 20), "Metodo de pagamento", font=f_medio, fill=PRETO)
    d.polygon([(65, y + 70), (80, y + 55), (95, y + 70), (80, y + 85)], fill=TEAL)
    d.text((110, y + 55), "Pix", font=f_normal, fill=PRETO)
    d.text((110, y + 85), "Pagamento a vista", font=f_peq, fill=CINZA_TXT)
    valor_text = _moeda(valor_final)
    tw = d.textlength(valor_text, font=f_normal)
    d.text((W - 60 - tw, y + 60), valor_text, font=f_normal, fill=PRETO)
    d.text((W - 50, y + 60), "\u203a", font=_font(30), fill=CINZA_TXT)
    y += card_h + 20

    card_h = 200
    d.rounded_rectangle([20, y, W - 20, y + card_h], radius=16, fill=BRANCO)
    d.text((50, y + 20), "Resumo do pagamento", font=f_medio, fill=PRETO)
    d.text((50, y + 65), "Valor do produto", font=f_normal, fill=CINZA_TXT)
    tw = d.textlength(_moeda_curta(anuncio.preco), font=f_normal)
    d.text((W - 60 - tw, y + 65), _moeda_curta(anuncio.preco), font=f_normal, fill=PRETO)
    if desconto:
        d.text((50, y + 105), f"Desconto ({desconto:g}%)", font=f_normal, fill=VERDE)
        desc_text = "-" + _moeda_curta(anuncio.preco * desconto / 100)
        tw = d.textlength(desc_text, font=f_normal)
        d.text((W - 60 - tw, y + 105), desc_text, font=f_normal, fill=VERDE)
    else:
        d.text((50, y + 105), "Entrega", font=f_normal, fill=CINZA_TXT)
        tw = d.textlength("Sem custo", font=f_normal)
        d.text((W - 60 - tw, y + 105), "Sem custo", font=f_normal, fill=PRETO)
    d.line([50, y + 140, W - 50, y + 140], fill=CINZA_BORDA, width=1)
    d.text((50, y + 155), "Total pago", font=f_medio, fill=PRETO)
    total_text = _moeda_curta(valor_final)
    tw = d.textlength(total_text, font=f_grande)
    d.text((W - 60 - tw, y + 150), total_text, font=f_grande, fill=ROXO)
    y += card_h + 20

    card_h = 130
    d.rounded_rectangle([20, y, W - 20, y + card_h], radius=16, fill=BRANCO)
    d.text((50, y + 20), "Contato com o vendedor", font=f_medio, fill=PRETO)
    inicial = (anuncio.vendedor or "V")[0].upper()
    d.ellipse([50, y + 60, 100, y + 110], fill=ROXO)
    tw = d.textlength(inicial, font=f_medio)
    d.text((75 - tw / 2, y + 68), inicial, font=f_medio, fill=BRANCO)
    d.text((120, y + 65), anuncio.vendedor or "Vendedor", font=f_normal, fill=PRETO)
    d.text((120, y + 95), "Ver perfil", font=f_peq, fill=ROXO)
    d.text((W - 50, y + 65), "\u203a", font=_font(30), fill=CINZA_TXT)
    y += card_h + 20

    banner_h = 100
    d.rounded_rectangle([20, y, W - 20, y + banner_h], radius=16, fill=VERDE_CLARO)
    d.text((45, y + 15), "\u2709", font=_font(24), fill=VERDE)
    d.text((80, y + 15), "\u2709", font=_font(24), fill=VERDE)
    texto_banner = "Todos os detalhes do seu pagamento foram enviados para o e-mail\ne WhatsApp cadastrado do vendedor. Agora so esperar."
    d.text((45, y + 45), texto_banner, font=f_peq, fill=(50, 100, 70))
    y += banner_h + 20

    nav_h = 80
    d.rectangle([0, H - nav_h, W, H], fill=BRANCO)
    d.line([0, H - nav_h, W, H - nav_h], fill=CINZA_BORDA, width=1)
    items = ["Inicio", "Buscar", "Anunciar", "Conversas", "Minha conta"]
    spacing = W // len(items)
    for i, item in enumerate(items):
        x = spacing * i + spacing // 2
        cor = ROXO if i == len(items) - 1 else CINZA_TXT
        tw = d.textlength(item, font=f_mini)
        d.text((x - tw / 2, H - nav_h + 30), item, font=f_mini, fill=cor)

    img.save(caminho)
    return caminho


def gerar_qr_olx(dados_pix, caminho="qr.png"):
    """QR Code com 'olx' no meio."""
    import qrcode
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(dados_pix)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#202026", back_color="white").convert("RGB")
    w, h = img.size
    centro = Image.new("RGB", (90, 90), (255, 255, 255))
    d = ImageDraw.Draw(centro)
    d.rounded_rectangle([0, 0, 90, 90], radius=14, fill=(255, 255, 255), outline=(106, 50, 173), width=3)
    fonte = _font(30, bold=True)
    texto = "olx"
    tw = d.textlength(texto, font=fonte)
    d.text(((90 - tw) / 2, 28), texto, font=fonte, fill=(106, 50, 173))
    img.paste(centro, ((w - 90) // 2, (h - 90) // 2))
    img.save(caminho)
    return caminho


def gerar_comprovante_pix(valor, chave_pix, nome_pagador, caminho="recibo_pix.pdf", desconto=0):
    valor_final = valor * (1 - desconto / 100) if desconto else valor
    return gerar_recibo_pix_pdf(valor_final, nome_pagador, caminho)
