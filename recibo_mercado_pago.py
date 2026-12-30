"""Gera o comprovante do Mercado Pago a partir do PDF de referência."""
import random
import string
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

try:
    import pymupdf
except ImportError:
    import fitz as pymupdf

BASE = Path(__file__).resolve().parent
MODELO = BASE / "comprobante.pdf"
FUSO_BR = ZoneInfo("America/Sao_Paulo")

MESES = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]

RECEBEDOR = "OLX BRASIL L.T.D.A"
CNPJ_RECEBEDOR = "60453597000402"


def _moeda(valor):
    valor = float(valor)
    texto = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if texto.endswith(",00"):
        texto = texto[:-3]
    return f"R$ {texto}"


def _data_hora():
    agora = datetime.now(FUSO_BR)
    return (
        f"{agora.day:02d}/{MESES[agora.month - 1]}/{agora.year} "
        f"às {agora:%H:%M:%S}."
    )


def _id_transacao():
    chars = string.ascii_letters + string.digits
    return "PPJP" + "".join(random.choices(chars, k=24))


def _id_pix():
    chars = string.ascii_letters + string.digits
    return "E" + "".join(random.choices(chars, k=31))


def _preencher(doc, valor_produto, nome_pagador, desconto):
    page = doc[0]
    nome = (nome_pagador or "").strip() or "CLIENTE"

    valor = float(valor_produto or 0)
    percentual = min(100.0, max(0.0, float(desconto or 0)))
    valor_pago = max(0.0, valor - valor * percentual / 100)

    # Áreas do PDF de referência. A logo e os demais elementos são preservados.
    campos = [
        (
            pymupdf.Rect(35, 96, 330, 122),
            (40.4, 113),
            _data_hora(),
            "helv",
            14,
        ),
        (
            pymupdf.Rect(35, 272, 300, 294),
            (41.6, 289),
            nome,
            "hebo",
            14,
        ),
        (
            pymupdf.Rect(35, 350, 300, 372),
            (41.6, 367),
            RECEBEDOR,
            "hebo",
            14,
        ),
        (
            pymupdf.Rect(35, 386, 300, 410),
            (41.6, 403),
            f"CNPJ: {CNPJ_RECEBEDOR}",
            "helv",
            12,
        ),
        (
            pymupdf.Rect(10, 160, 180, 205),
            (16, 199),
            _moeda(valor_pago),
            "helv",
            28,
        ),
        (
            pymupdf.Rect(10, 474, 340, 498),
            (16, 491),
            _id_transacao(),
            "helv",
            14,
        ),
        (
            pymupdf.Rect(10, 562, 340, 586),
            (16, 579),
            _id_pix(),
            "helv",
            10,
        ),
    ]

    for area, _, _, _, _ in campos:
        page.add_redact_annot(area, fill=(1, 1, 1))

    # Não remove imagens nem gráficos; remove somente os textos antigos.
    page.apply_redactions(images=0, graphics=0)

    for _, ponto, texto, fonte, tamanho in campos:
        page.insert_text(
            ponto,
            str(texto),
            fontname=fonte,
            fontsize=tamanho,
            color=(0, 0, 0),
        )


def gerar_recibo_mercado_pago_pdf(
    valor_produto,
    nome_pagador,
    caminho,
    desconto=0.0,
):
    if not MODELO.exists():
        raise FileNotFoundError(
            f"Arquivo de referência não encontrado: {MODELO}"
        )

    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)

    doc = pymupdf.open(str(MODELO))
    try:
        _preencher(doc, valor_produto, nome_pagador, desconto)

        if destino.exists():
            destino.unlink()

        doc.save(str(destino), garbage=4, deflate=True)
    finally:
        doc.close()

    return str(destino)


def gerar_recibo_mercado_pago_png(
    valor_produto,
    nome_pagador,
    caminho,
    desconto=0.0,
):
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    pdf_destino = destino.with_suffix(".pdf")

    # Gera o PDF e usa exatamente o mesmo arquivo para criar o PNG.
    gerar_recibo_mercado_pago_pdf(
        valor_produto,
        nome_pagador,
        str(pdf_destino),
        desconto=desconto,
    )

    doc = pymupdf.open(str(pdf_destino))
    try:
        pixmap = doc[0].get_pixmap(
            matrix=pymupdf.Matrix(2, 2),
            alpha=False,
        )

        if destino.exists():
            destino.unlink()

        pixmap.save(str(destino))
    finally:
        doc.close()

    return str(destino)


def gerar_recibo_pix_pdf(
    valor,
    nome_compradora,
    caminho,
    desconto=0.0,
):
    return gerar_recibo_mercado_pago_pdf(
        valor,
        nome_compradora,
        caminho,
        desconto=desconto,
    )