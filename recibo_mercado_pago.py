"""Comprovante de pagamento no layout do Mercado Pago."""
import random
import string
import uuid
from datetime import datetime
from zoneinfo import ZoneInfo

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

FUSO_BR = ZoneInfo("America/Sao_Paulo")
AZUL = (0.0, 0.35, 0.65)
VERDE = (0.1, 0.65, 0.35)
CINZA = (0.42, 0.42, 0.42)
PRETO = (0.05, 0.05, 0.05)


def _moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _data_hora() -> str:
    agora = datetime.now(FUSO_BR)
    dias = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira",
            "Sexta-feira", "Sábado", "Domingo"]
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
             "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    return (f"{dias[agora.weekday()]}, {agora.day} de {meses[agora.month - 1]} "
            f"de {agora.year}, às {agora:%H:%M:%S}.")


def _id_transacao() -> str:
    chars = string.ascii_letters + string.digits
    return "PPJP" + "".join(random.choices(chars, k=24))


def _id_pix() -> str:
    chars = string.ascii_letters + string.digits
    return "E" + "".join(random.choices(chars, k=31))


def _autenticacao() -> str:
    return "".join(random.choices(string.digits, k=13))


def gerar_recibo_mercado_pago_pdf(
    valor_produto: float,
    nome_pagador: str,
    caminho: str,
    desconto: float = 0.0,
) -> str:
    """Gera o comprovante e subtrai o desconto percentual do valor do produto."""
    valor_produto = float(valor_produto)
    percentual = max(0.0, float(desconto or 0))
    valor_pago = max(0.0, valor_produto - (valor_produto * percentual / 100))
    nome = (nome_pagador or "").strip() or "CLIENTE"
    data_hora = _data_hora()
    identificador = _id_transacao()
    id_pix = _id_pix()
    autenticacao = _autenticacao()

    c = canvas.Canvas(caminho, pagesize=A4)
    W, H = A4
    margem = 42

    def texto(x, topo, conteudo, fonte="Helvetica", tamanho=10, cor=PRETO):
        c.setFont(fonte, tamanho)
        c.setFillColorRGB(*cor)
        c.drawString(x, H - topo, str(conteudo))

    def texto_direita(topo, conteudo, fonte="Helvetica", tamanho=10, cor=PRETO):
        c.setFont(fonte, tamanho)
        c.setFillColorRGB(*cor)
        c.drawRightString(W - margem, H - topo, str(conteudo))

    def linha(top):
        c.setStrokeColorRGB(0.85, 0.85, 0.85)
        c.setLineWidth(0.7)
        c.line(margem, H - top, W - margem, H - top)

    # Logo simples do Mercado Pago, desenhada para não depender de arquivo externo.
    c.setFillColorRGB(*AZUL)
    c.ellipse(margem, H - 67, margem + 60, H - 37, stroke=0, fill=1)
    c.setStrokeColorRGB(1, 1, 1)
    c.setLineWidth(2)
    c.line(margem + 12, H - 52, margem + 28, H - 45)
    c.line(margem + 28, H - 45, margem + 45, H - 54)
    texto(margem + 70, 48, "mercado", "Helvetica-Bold", 18, AZUL)
    texto(margem + 70, 68, "pago", "Helvetica-Bold", 18, AZUL)

    # Título e data.
    c.setFillColorRGB(*VERDE)
    c.circle(margem + 10, H - 94, 9, stroke=0, fill=1)
    c.setStrokeColorRGB(1, 1, 1)
    c.setLineWidth(1.5)
    c.line(margem + 5, H - 94, margem + 9, H - 98)
    c.line(margem + 9, H - 98, margem + 16, H - 89)
    texto(margem + 28, 91, "Comprovante de Pagamento", "Helvetica-Bold", 15)
    texto(margem + 28, 111, data_hora, "Helvetica", 9, CINZA)
    linha(137)

    # Compra e total: ambos recebem o valor já com o desconto subtraído.
    texto(margem, 160, "Sua compra", "Helvetica", 10, CINZA)
    texto_direita(160, _moeda(valor_pago), "Helvetica", 10)
    texto(margem, 194, "Total:", "Helvetica-Bold", 12)
    texto_direita(190, _moeda(valor_pago), "Helvetica-Bold", 22)
    linha(220)

    # Linha do tempo De/Para.
    c.setStrokeColorRGB(0.75, 0.75, 0.75)
    c.setLineWidth(1)
    c.line(margem + 5, H - 250, margem + 5, H - 375)
    c.setFillColorRGB(0.1, 0.35, 0.8)
    c.circle(margem + 5, H - 244, 3, stroke=0, fill=1)
    c.circle(margem + 5, H - 326, 3, stroke=0, fill=1)

    texto(margem + 18, 241, "De", "Helvetica", 9, CINZA)
    texto(margem + 18, 260, nome, "Helvetica-Bold", 12)
    texto(margem + 18, 278, "CPF: ***.143.238-**", "Helvetica", 9, CINZA)
    texto(margem + 18, 294, "PSP: 323 - Mercado Pago", "Helvetica", 9, CINZA)

    texto(margem + 18, 323, "Para", "Helvetica", 9, CINZA)
    texto(margem + 18, 342, "OLX BRASIL L.T.D.A", "Helvetica-Bold", 12)
    texto(margem + 18, 360, "CNPJ: 60.453.597/0004-02", "Helvetica", 9, CINZA)
    texto(margem + 18, 376, "PSP: Picpay Serviços S.A.", "Helvetica", 9, CINZA)
    linha(402)

    # Identificadores gerados a cada comprovante.
    texto(margem, 425, "Identificador da transação", "Helvetica", 9, CINZA)
    texto(margem, 441, identificador, "Helvetica", 9)
    texto(margem, 465, "ID da transação Pix", "Helvetica", 9, CINZA)
    texto(margem, 481, id_pix, "Helvetica", 9)
    texto(margem, 505, "Código de autenticação", "Helvetica", 9, CINZA)
    texto(margem, 521, autenticacao, "Helvetica", 9)

    # Atendimento ao cliente.
    c.setStrokeColorRGB(0.85, 0.85, 0.85)
    c.rect(margem, H - 650, W - 2 * margem, 100, stroke=1, fill=0)
    texto(margem + 12, 570, "Atendimento ao cliente", "Helvetica", 9, CINZA)
    texto(margem + 12, 587, "0800 637 7246", "Helvetica-Bold", 10)
    texto(margem + 12, 615, "Ouvidoria", "Helvetica", 9, CINZA)
    texto(margem + 12, 632, "0800 688 4365", "Helvetica-Bold", 10)

    c.showPage()
    c.save()
    return caminho
