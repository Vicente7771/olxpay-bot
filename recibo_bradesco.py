"""Recibo Pix Bradesco no layout da imagem de referência + horario America/Sao_Paulo."""
import random
import string
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

FUSO_BR = ZoneInfo("America/Sao_Paulo")
VERMELHO = (0.933333, 0.078431, 0.156863)


def _agora_br() -> datetime:
    return datetime.now(FUSO_BR)


def _moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _auth_line() -> str:
    grupos = [
        "".join(random.choices(string.ascii_letters + string.digits + "*?@#", k=5))
        for _ in range(12)
    ]
    return " ".join(grupos)


def gerar_recibo_pix_pdf(valor: float, nome_compradora: str, caminho: str) -> str:
    agora = _agora_br()
    data_hora = agora.strftime("%d/%m/%Y %H:%M:%S")
    compradora = (nome_compradora or "").strip().upper() or "CLIENTE"

    controle = "".join(random.choices(string.ascii_letters + string.digits, k=32))
    identificador = "EPAY" + "".join(random.choices("0123456789abcdef", k=23))
    chave = str(uuid.uuid4())

    # Mesma proporcao da imagem de referencia: 725 x 669
    W = 612
    H = W * 669 / 725
    s = W / 725

    c = canvas.Canvas(caminho, pagesize=(W, H))

    def X(px):
        return px * s

    def Y(px):
        return H - px * s

    def P(x, y):
        return (X(x), Y(y))

    def caixa(esquerda, topo, direita, base):
        c.setStrokeColorRGB(0.2, 0.2, 0.2)
        c.setLineWidth(0.8)
        c.rect(
            X(esquerda),
            H - base * s,
            (direita - esquerda) * s,
            (base - topo) * s,
            stroke=1,
            fill=0,
        )

    def texto(x, y, txt, fonte="Helvetica", tamanho=10.5, cor=(0, 0, 0)):
        c.setFont(fonte, tamanho)
        c.setFillColorRGB(*cor)
        c.drawString(X(x), Y(y), txt)

    def linha(rotulo, valor_txt, y):
        texto(x=61, y=y, txt=rotulo, fonte="Helvetica-Bold")
        largura_px = stringWidth(rotulo, "Helvetica-Bold", 10.5) / s
        texto(x=61 + largura_px + 2, y=y, txt=valor_txt)

    # Blocos medidos na imagem:
    # principal: x 36-655, y 19-506
    # autenticacao: x 36-655, y 525-633
    caixa(36, 19, 655, 506)
    caixa(36, 525, 655, 633)

    # Harpa Bradesco aproximada
    c.setFillColorRGB(*VERMELHO)
    for dx in [0, 8, 16, 24]:
        p = c.beginPath()
        p.moveTo(*P(64 + dx, 44))
        p.curveTo(
            *P(60 + dx, 60),
            *P(70 + dx, 75),
            *P(73 + dx, 89),
        )
        c.drawPath(p, stroke=0, fill=1)

    texto(100, 78, "bradesco", fonte="Helvetica-Bold", tamanho=24, cor=VERMELHO)
    texto(313, 75, "Pagamento concluído", fonte="Helvetica-Bold", tamanho=15.5)

    # Dados do pagamento
    linha("Data e Hora: ", data_hora, 123)
    linha("Número de Controle: ", controle, 142)

    texto(61, 177, "Dados de quem pagou:", fonte="Helvetica-Bold")
    linha("Nome: ", compradora, 192)
    linha("CPF: ", "*** 924.194-**", 211)
    linha("Instituição: ", "Bradesco S/A", 229)

    texto(61, 261, "Dados da Transação", fonte="Helvetica-Bold")
    linha("Valor: ", _moeda(valor), 280)
    linha("Identificador: ", identificador, 298)
    linha("Data e Hora: ", data_hora, 317)
    linha("Debitar da: ", "Conta-Corrente", 335)

    texto(61, 367, "Dados de quem recebeu", fonte="Helvetica-Bold")
    linha("Nome: ", "OLX BRASIL L T D A", 386)
    linha("CNPJ ", "60453597000402", 404)
    linha("Instituição: ", "SILIUM INFRAESTRUTURA TECNOLOGIA", 423)
    linha("Chave: ", chave, 441)

    texto(61, 473, "Transação concluída pelo BRADESCO CELULAR")

    # Autenticacao
    c.setFont("Helvetica-Bold", 10.5)
    c.setFillColorRGB(0, 0, 0)
    c.drawCentredString(X(345.5), Y(554), "AUTENTICAÇÃO")

    c.setFont("Courier", 8.5)
    c.drawString(X(61), Y(584), _auth_line())
    c.drawString(X(61), Y(598), _auth_line())
    c.drawString(X(61), Y(611), _auth_line() + " 00384735 00881500 0")

    c.showPage()
    c.save()
    return caminho