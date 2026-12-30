"""Gera o comprovante do Mercado Pago a partir do PDF de referência."""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pymupdf

BASE = Path(__file__).resolve().parent
MODELO = BASE / "comprobante.pdf"
FUSO_BR = ZoneInfo("America/Sao_Paulo")

MESES = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]

# Áreas do PDF de referência onde estão a data e os nomes antigos.
AREA_DATA = pymupdf.Rect(35, 96, 330, 122)
AREA_COMPRADORA = pymupdf.Rect(35, 272, 300, 294)
AREA_RECEBEDOR = pymupdf.Rect(35, 350, 300, 372)
AREA_CNPJ = pymupdf.Rect(35, 386, 300, 410)


def _data_hora():
    agora = datetime.now(FUSO_BR)
    return (
        f"{agora.day:02d}/{MESES[agora.month - 1]}/{agora.year} "
        f"às {agora:%H:%M:%S}."
    )


def _inserir_texto(page, area, texto, tamanho, fonte="helv"):
    """Insere o textoReducindo a fonte se o nome for muito longo."""
    for tamanho_atual in range(tamanho, 7, -1):
        resultado = page.insert_textbox(
            area,
            texto,
            fontname=fonte,
            fontsize=tamanho_atual,
            color=(0, 0, 0),
            align=0,
        )
        if resultado >= 0:
            return

    page.insert_textbox(
        area,
        texto[:60],
        fontname=fonte,
        fontsize=8,
        color=(0, 0, 0),
        align=0,
    )


def _abrir_comprovante(nome_compradora):
    if not MODELO.exists():
        raise FileNotFoundError(
            f"Arquivo de referência não encontrado: {MODELO}"
        )

    doc = pymupdf.open(str(MODELO))
    page = doc[0]

    for area in (
        AREA_DATA,
        AREA_COMPRADORA,
        AREA_RECEBEDOR,
        AREA_CNPJ,
    ):
        page.add_redact_annot(area, fill=(1, 1, 1))

    page.apply_redactions()

    nome = (nome_compradora or "").strip() or "CLIENTE"

    _inserir_texto(page, AREA_DATA, _data_hora(), 14)
    _inserir_texto(page, AREA_COMPRADORA, nome, 14, "hebo")
    _inserir_texto(
        page,
        AREA_RECEBEDOR,
        "OLX BRASIL L.T.D.A",
        14,
        "hebo",
    )
    _inserir_texto(
        page,
        AREA_CNPJ,
        "CNPJ: 60453597000402",
        12,
    )

    return doc


def gerar_recibo_mercado_pago_pdf(
    valor_produto,
    nome_pagador,
    caminho,
    desconto=0.0,
):
    """Gera o PDF sem alterar valor e demais dados do documento de referência."""
    doc = _abrir_comprovante(nome_pagador)

    try:
        destino = Path(caminho)
        destino.parent.mkdir(parents=True, exist_ok=True)

        if destino.exists():
            destino.unlink()

        doc.save(str(destino), garbage=4, deflate=True)
    finally:
        doc.close()

    return caminho