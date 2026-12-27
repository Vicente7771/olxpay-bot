"""Recibo Pix Bradesco em PDF, com layout baseado na imagem de referência."""
import os
import random
import string
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

FUSO_BR = ZoneInfo("America/Sao_Paulo")


def _moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def gerar_recibo_pix_pdf(
    valor: float,
    nome_compradora: str,
    caminho: str,
    desconto: float = 0.0,
) -> str:
    valor_produto = float(valor)
    percentual = float(desconto or 0)
    valor_pago = valor_produto - (valor_produto * percentual / 100)

    agora = datetime.now(FUSO_BR).strftime("%d/%m/%Y %H:%M:%S")
    nome = (nome_compradora or "").strip().upper() or "CLIENTE"

    controle = "E" + "".join(
        random.choices(string.ascii_uppercase + string.digits, k=28)
    )
    identificador = "EPAY" + "".join(
        random.choices(string.ascii_lowercase + string.digits, k=22)
    )
    chave = str(uuid.uuid4())

    c = canvas.Canvas(caminho, pagesize=letter)
    W, H = letter

    # Coordenadas baseadas na imagem de referência de 725 x 669.
    sx = W / 725
    sy = H / 669

    def x(valor: float) -> float:
        return valor * sx

    def y(valor: float) -> float:
        return H - valor * sy

    def retangulo(x0, y0, x1, y1):
        c.rect(
            x(x0),
            y(y1),
            x(x1) - x(x0),
            y(y0) - y(y1),
            stroke=1,
            fill=0,
        )

    def texto(xx, yy, conteudo, fonte="Helvetica", tamanho=10):
        c.setFont(fonte, tamanho)
        c.setFillColorRGB(0, 0, 0)
        c.drawString(x(xx), y(yy), conteudo)

    def linha(xx, yy, rotulo, valor_texto):
        c.setFont("Helvetica-Bold", 10)
        c.setFillColorRGB(0, 0, 0)
        c.drawString(x(xx), y(yy), rotulo)
        largura = c.stringWidth(rotulo, "Helvetica-Bold", 10)
        c.setFont("Helvetica", 10)
        c.drawString(x(xx) + largura, y(yy), valor_texto)

    # Caixas do comprovante.
    c.setStrokeColorRGB(0.2, 0.2, 0.2)
    c.setLineWidth(1)
    retangulo(36, 19, 655, 506)
    retangulo(36, 525, 655, 633)

    # Logo Bradesco.
    logo_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "bradesco_logo_referencia.png",
    )
    if os.path.exists(logo_path):
        c.drawImage(
            logo_path,
            x(60),
            y(82),
            width=x(240) - x(60),
            height=y(40) - y(82),
            mask="auto",
        )
    else:
        c.setFillColorRGB(0.933333, 0.078431, 0.156863)
        c.setFont("Helvetica-Bold", 24)
        c.drawString(x(110), y(72), "bradesco")

    texto(310, 65, "Pagamento concluído", "Helvetica-Bold", 13)

    # Dados do pagamento.
    linha(59, 110, "Data e Hora: ", agora)
    linha(59, 130, "Número de Controle: ", controle)

    texto(59, 160, "Dados de quem pagou:", "Helvetica-Bold", 11)
    linha(59, 180, "Nome: ", nome)
    linha(59, 200, "CPF: ", "***.924.194-**")
    linha(59, 220, "Instituição: ", "Bradesco S/A")

    # Dados da transação.
    texto(59, 250, "Dados da Transação", "Helvetica-Bold", 11)
    linha(59, 270, "Valor: ", _moeda(valor_pago))
    linha(59, 290, "Identificador: ", identificador)
    linha(59, 310, "Data e Hora: ", agora)
    linha(59, 330, "Debitar da: ", "Conta-Corrente")

    # Données de quem recebeu.
    texto(59, 360, "Dados de quem recebeu", "Helvetica-Bold", 11)
    linha(59, 380, "Nome: ", "OLX BRASIL L.T.D.A")
    linha(59, 400, "CNPJ ", "60453597000402")
    linha(59, 420, "Instituição: ", "SILIUM INFRAESTRUTURA TECNOLOGIA")
    linha(59, 440, "Chave: ", chave)
    texto(59, 460, "Transação concluída pelo BRADESCO CELULAR")

    # Autenticação.
    c.setFont("Helvetica-Bold", 11)
    c.setFillColorRGB(0, 0, 0)
    txt_auth = "AUTENTICAÇÃO"
    tw = c.stringWidth(txt_auth, "Helvetica-Bold", 11)
    c.drawString((W - tw) / 2, y(550), txt_auth)

    c.setFont("Courier", 7.5)
    chars = string.ascii_letters + string.digits + "*@?#."
    for i, yy in enumerate([570, 585, 600]):
        linha_auth = " ".join(
            "".join(random.choices(chars, k=8)) for _ in range(8)
        )
        if i == 2:
            linha_auth += " 00384735 00881500 0"
        c.drawString(x(59), y(yy), linha_auth)

    c.showPage()
    c.save()
    return caminho