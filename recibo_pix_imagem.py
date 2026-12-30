"""Gera o comprovante Pix em PNG usando o mesmo layout do PDF."""
from pathlib import Path

import pymupdf

from recibo_mercado_pago import _abrir_comprovante


def gerar_recibo_pix_png(
    valor_produto,
    nome_pagador,
    caminho,
    desconto=0.0,
):
    """Gera a imagem com o nome da compradora e os dados do destinatário."""
    doc = _abrir_comprovante(nome_pagador)

    try:
        destino = Path(caminho)
        destino.parent.mkdir(parents=True, exist_ok=True)

        pixmap = doc[0].get_pixmap(
            matrix=pymupdf.Matrix(2, 2),
            alpha=False,
        )
        pixmap.save(str(destino))
    finally:
        doc.close()

    return caminho