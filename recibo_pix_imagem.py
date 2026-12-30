"""Mantém a importação antiga, mas gera o recibo do Mercado Pago."""
from recibo_mercado_pago import gerar_recibo_mercado_pago_png


def gerar_recibo_pix_png(
    valor_produto,
    nome_pagador,
    caminho,
    desconto=0.0,
):
    return gerar_recibo_mercado_pago_png(
        valor_produto,
        nome_pagador,
        caminho,
        desconto=desconto,
    )