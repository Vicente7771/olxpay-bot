"""Comprovante OLX no layout da imagem de referência (540x930) + recibo Pix Bradesco."""
import io
import os
import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROXO = (106, 50, 173)
VERDE = (29, 122, 69)
TEXTO = (35, 35, 35)
CINZA = (110, 110, 110)
BORDA = (225, 225, 225)
FUNDO = (245, 245, 245)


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


def _moeda_curta(valor: float) -> str:
    if float(valor).is_integer():
        return f"R$ {int(valor):,}".replace(",", ".")
    return _moeda(valor)


def _baixar_foto(anuncio, tamanho=(84, 84)):
    for url in (anuncio.fotos or []):
        try:
            r = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            img = Image.open(io.BytesIO(r.content)).convert("RGB")
            return ImageOps.fit(img, tamanho)
        except Exception:
            continue
    return None


def _card(d, box, radius=16):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], radius=radius, fill=(232, 232, 232))
    d.rounded_rectangle(box, radius=radius, fill=(255, 255, 255), outline=BORDA, width=1)


def _chevron(d, x, y, cor=CINZA, tamanho=9):
    d.line([(x - tamanho, y - tamanho), (x, y), (x - tamanho, y + tamanho)], fill=cor, width=3)


def _cortar_texto(d, texto, fonte, largura):
    texto = str(texto or "")
    if d.textlength(texto, font=fonte) <= largura:
        return texto
    while texto and d.textlength(texto + "...", font=fonte) > largura:
        texto = texto[:-1]
    return texto.rstrip() + "..."


def _quebrar_texto(d, texto, fonte, largura):
    palavras = str(texto).split()
    linhas, atual = [], ""
    for palavra in palavras:
        teste = (atual + " " + palavra).strip()
        if d.textlength(teste, font=fonte) <= largura:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def _icone_pix(d, x, y):
    pts = [(x, y - 10), (x + 10, y), (x, y + 10), (x - 10, y)]
    d.polygon(pts, fill=(77, 175, 155))
    d.line([(x - 5, y), (x, y - 5), (x + 5, y), (x, y + 5), (x - 5, y)], fill=(255, 255, 255), width=2)


def _icone_menu(d, tipo, cx, cy, cor):
    if tipo == "inicio":
        d.line([(cx - 10, cy), (cx, cy - 10), (cx + 10, cy)], fill=cor, width=2)
        d.rectangle([cx - 7, cy, cx + 7, cy + 10], outline=cor, width=2)
    elif tipo == "buscar":
        d.ellipse([cx - 10, cy - 10, cx + 5, cy + 5], outline=cor, width=2)
        d.line([(cx + 4, cy + 4), (cx + 12, cy + 12)], fill=cor, width=2)
    elif tipo == "anunciar":
        d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], outline=cor, width=2)
        d.line([(cx - 6, cy), (cx + 6, cy)], fill=cor, width=2)
        d.line([(cx, cy - 6), (cx, cy + 6)], fill=cor, width=2)
    elif tipo == "conversas":
        d.rounded_rectangle([cx - 11, cy - 9, cx + 11, cy + 7], radius=5, outline=cor, width=2)
        d.line([(cx - 4, cy + 7), (cx - 7, cy + 12)], fill=cor, width=2)
    elif tipo == "conta":
        d.ellipse([cx - 5, cy - 11, cx + 5, cy - 1], outline=cor, width=2)
        d.arc([cx - 11, cy, cx + 11, cy + 18], 180, 360, fill=cor, width=2)


def gerar_comprovante_olx(anuncio, compradora: str, codigo: str, caminho: str) -> str:
    W, H = 540, 930
    img = Image.new("RGB", (W, H), FUNDO)
    d = ImageDraw.Draw(img)

    # Header
    d.rectangle([0, 0, W, 64], fill=(255, 255, 255))
    d.line([(25, 24), (15, 32), (25, 40)], fill=ROXO, width=3)
    d.text((W / 2, 32), "Detalhes da compra", font=_font(20, True), fill=TEXTO, anchor="mm")
    d.text((510, 32), "Ajuda", font=_font(16), fill=ROXO, anchor="rm")

    # Timeline
    _card(d, [18, 75, 522, 196])
    d.ellipse([30, 87, 54, 111], fill=ROXO)
    d.line([(36, 99), (41, 104), (49, 94)], fill=(255, 255, 255), width=3)
    d.line([(42, 111), (42, 145)], fill=ROXO, width=3)
    d.ellipse([30, 145, 54, 169], outline=(77, 175, 155), width=3)
    d.text((66, 88), "Confirmação do pagamento", font=_font(16, True), fill=TEXTO)
    d.text((66, 113), "Pagamento aprovado", font=_font(13), fill=VERDE)
    d.text((66, 137), "Recebemos seu pedido", font=_font(16, True), fill=TEXTO)
    d.text((66, 162), "Aguardando confirmação do vendedor", font=_font(13), fill=CINZA)

    # Produto
    _card(d, [18, 211, 522, 326])
    foto = _baixar_foto(anuncio)
    if foto:
        mask = Image.new("L", (84, 84), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, 84, 84], radius=10, fill=255)
        img.paste(foto, (30, 225), mask)
    else:
        d.rounded_rectangle([30, 225, 114, 309], radius=10, fill=ROXO)
        d.text((72, 267), "OLX", font=_font(18, True), fill=(255, 255, 255), anchor="mm")
    titulo = _cortar_texto(d, anuncio.titulo or "Produto", _font(17, True), 350)
    d.text((126, 232), titulo, font=_font(17, True), fill=TEXTO)
    d.text((126, 260), f"Pedido {codigo}", font=_font(13), fill=CINZA)
    _chevron(d, 492, 268)

    # Método de pagamento
    _card(d, [18, 341, 522, 435])
    d.text((30, 356), "Método de pagamento", font=_font(18, True), fill=TEXTO)
    _icone_pix(d, 40, 394)
    d.text((58, 382), "Pix", font=_font(16, True), fill=TEXTO)
    d.text((58, 407), "Pagamento à vista", font=_font(13), fill=CINZA)
    d.text((510, 390), _moeda(anuncio.preco), font=_font(16, True), fill=TEXTO, anchor="ra")
    _chevron(d, 492, 414)

    # Resumo
    _card(d, [18, 450, 522, 586])
    d.text((30, 465), "Resumo do pagamento", font=_font(18, True), fill=TEXTO)
    d.text((30, 500), "Valor do produto", font=_font(14), fill=CINZA)
    d.text((510, 500), _moeda_curta(anuncio.preco), font=_font(14), fill=TEXTO, anchor="ra")
    d.text((30, 530), "Entrega", font=_font(14), fill=CINZA)
    d.text((510, 530), "Sem custo", font=_font(14), fill=TEXTO, anchor="ra")
    d.line([(30, 552), (510, 552)], fill=(235, 235, 235), width=1)
    d.text((30, 563), "Total pago", font=_font(16, True), fill=TEXTO)
    d.text((510, 561), _moeda_curta(anuncio.preco), font=_font(18, True), fill=ROXO, anchor="ra")

    # Contato com o vendedor
    _card(d, [18, 601, 522, 714])
    d.text((30, 616), "Contato com o vendedor", font=_font(18, True), fill=TEXTO)
    nome = (anuncio.vendedor or compradora or "Vendedor").strip()
    d.ellipse([26, 642, 70, 686], fill=ROXO)
    d.text((48, 664), nome[:1].upper(), font=_font(22, True), fill=(255, 255, 255), anchor="mm")
    d.text((82, 646), _cortar_texto(d, nome, _font(17, True), 300), font=_font(17, True), fill=TEXTO)
    d.text((82, 674), "Ver perfil", font=_font(13), fill=ROXO)
    _chevron(d, 492, 664)

    # Faixa verde
    d.rounded_rectangle([18, 728, 522, 804], radius=16, fill=(230, 244, 234))
    d.ellipse([30, 746, 52, 768], outline=VERDE, width=2)
    d.rectangle([36, 752, 46, 762], outline=VERDE, width=2)
    d.rectangle([58, 746, 80, 768], outline=VERDE, width=2)
    linhas = _quebrar_texto(d, "Todos os detalhes do seu pagamento foram enviados para o e-mail e WhatsApp cadastrado do vendedor. Agora só esperar.", _font(13), 420)
    for i, linha in enumerate(linhas[:3]):
        d.text((92, 742 + i * 18), linha, font=_font(13), fill=VERDE)

    # Menu inferior
    d.rectangle([0, 858, W, H], fill=(255, 255, 255))
    d.line([(0, 858), (W, 858)], fill=(220, 220, 220), width=1)
    itens = [("inicio", "Início", 54, CINZA), ("buscar", "Buscar", 162, CINZA), ("anunciar", "Anunciar", 270, CINZA), ("conversas", "Conversas", 378, CINZA), ("conta", "Minha conta", 486, ROXO)]
    for tipo, rotulo, cx, cor in itens:
        _icone_menu(d, tipo, cx, 882, cor)
        d.text((cx, 914), rotulo, font=_font(11), fill=cor, anchor="mm")

    img.save(caminho)
    return caminho


def gerar_comprovante_pix(valor: float, nome_compradora: str, caminho: str) -> str:
    from recibo_bradesco import gerar_recibo_pix_pdf
    return gerar_recibo_pix_pdf(valor, nome_compradora, caminho)
