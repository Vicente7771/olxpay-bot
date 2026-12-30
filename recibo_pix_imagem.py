"""Comprovante Pix em imagem PNG, com texto gerado pelo Ollama quando disponivel."""
import json
import os
import random
import string
from datetime import datetime
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

FUSO_BR = ZoneInfo("America/Sao_Paulo")
AZUL = (0, 91, 170)
VERDE = (16, 145, 80)
CINZA = (100, 100, 100)
PRETO = (25, 25, 25)


def _moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _fonte(tamanho: int, bold: bool = False):
    nomes = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for nome in nomes:
        if os.path.exists(nome):
            return ImageFont.truetype(nome, tamanho)
    return ImageFont.load_default()


def _id(tamanho: int, prefixo: str = "") -> str:
    return prefixo + "".join(random.choices(string.ascii_letters + string.digits, k=tamanho))


def _textos_ia(valor_pago: float, nome: str) -> dict:
    """Pede ao Ollama um texto curto; se falhar, usa textos fixos."""
    padrao = {
        "titulo": "Comprovante de Pagamento",
        "mensagem": "Pagamento realizado com sucesso via Pix.",
    }
    try:
        from ollama_service import chat
        prompt = (
            "Crie um texto curto para um comprovante Pix. Responda apenas em JSON, "
            "sem markdown, com as chaves titulo e mensagem. "
            f"Valor: {_moeda(valor_pago)}. Pagador: {nome}."
        )
        resposta = chat(prompt)
        dados = json.loads(resposta)
        if isinstance(dados, dict):
            padrao["titulo"] = str(dados.get("titulo") or padrao["titulo"])[:80]
            padrao["mensagem"] = str(dados.get("mensagem") or padrao["mensagem"])[:180]
    except Exception:
        pass
    return padrao


def gerar_recibo_pix_png(
    valor_produto: float,
    nome_pagador: str,
    caminho: str,
    desconto: float = 0.0,
) -> str:
    """Cria uma imagem PNG do comprovante Pix."""
    valor_produto = float(valor_produto)
    percentual = max(0.0, float(desconto or 0))
    valor_pago = max(0.0, valor_produto - (valor_produto * percentual / 100))
    nome = (nome_pagador or "").strip() or "CLIENTE"
    textos = _textos_ia(valor_pago, nome)

    larg, alt = 800, 1200
    img = Image.new("RGB", (larg, alt), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, larg, 150], fill=AZUL)
    d.text((45, 42), "mercado pago", font=_fonte(34, True), fill=(255, 255, 255))
    d.ellipse([45, 185, 85, 225], fill=VERDE)
    d.line([(55, 205), (65, 215), (78, 195)], fill=(255, 255, 255), width=5)
    d.text((105, 185), textos["titulo"], font=_fonte(28, True), fill=PRETO)
    agora = datetime.now(FUSO_BR)
    d.text((105, 230), agora.strftime("%d/%m/%Y %H:%M:%S"), font=_fonte(18), fill=CINZA)
    d.text((45, 285), textos["mensagem"], font=_fonte(20), fill=CINZA)
    d.text((45, 355), "Valor pago", font=_fonte(22), fill=CINZA)
    d.text((45, 400), _moeda(valor_pago), font=_fonte(48, True), fill=PRETO)
    d.line([(45, 490), (755, 490)], fill=(220, 220, 220), width=2)
    d.text((45, 535), "Quem pagou", font=_fonte(20), fill=CINZA)
    d.text((45, 575), nome[:45], font=_fonte(26, True), fill=PRETO)
    d.text((45, 635), "Quem recebeu", font=_fonte(20), fill=CINZA)
    d.text((45, 675), "OLX BRASIL L.T.D.A", font=_fonte(26, True), fill=PRETO)
    d.text((45, 745), "Identificador da transacao", font=_fonte(20), fill=CINZA)
    d.text((45, 785), _id(20, "PPJP"), font=_fonte(20), fill=PRETO)
    d.text((45, 845), "ID da transacao Pix", font=_fonte(20), fill=CINZA)
    d.text((45, 885), _id(31, "E"), font=_fonte(20), fill=PRETO)
    d.text((45, 955), "Pagamento via Pix - OLX Pay", font=_fonte(20), fill=CINZA)
    img.save(caminho, "PNG")
    return caminho