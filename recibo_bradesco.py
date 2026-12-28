"""Recibo Pix Bradesco (PDF) - enquadramento igual ao original + horario America/Sao_Paulo."""
import random
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

FUSO_BR = ZoneInfo("America/Sao_Paulo")


def _agora_br() -> datetime:
    return datetime.now(FUSO_BR)


def _moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _num(n: int) -> str:
    return "".join(str(random.randint(0, 9)) for _ in range(n))


def _py(top: float) -> float:
    """Conversao pdfplumber(top) -> reportlab y, com o offset de medicao 8.7pt."""
    return 792 - top - 8.7


def _py_raw(top: float) -> float:
    return 792 - top


def gerar_recibo_pix_pdf(valor: float, nome_compradora: str, caminho: str, desconto: float = 0.0) -> str:
    # O desconto informado pelo operador é percentual.
    valor_pago = float(valor) + (float(valor) * float(desconto or 0) / 100)
    agora = _agora_br()
    data_hora = agora.strftime("%d/%m/%Y %H:%M:%S")
    compradora = (nome_compradora or "").strip().upper() or "CLIENTE"
    controle = _num(12)
    identificador = _num(20)
    chave = f"{_num(4)}.{_num(3)}.{_num(3)}-{_num(2)}"
    autent_1 = f"{_num(4)} {_num(4)} {_num(4)} {_num(4)}"
    autent_2 = f"{_num(4)} {_num(4)} {_num(4)} {_num(4)}"

    c = canvas.Canvas(caminho, pagesize=letter)
    W, H = letter  # 612 x 792

    # Logo Bradesco da referência. Se a imagem não estiver na pasta, usa fallback.
    logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bradesco_logo_referencia.png")
    if os.path.exists(logo_path):
        c.drawImage(logo_path, 59.5, 620, width=120, height=37, mask="auto")
    else:
        c.setFillColorRGB(0.933333, 0.078431, 0.156863)
        c.setFont("Helvetica-Bold", 24)
        c.drawString(59.5, 633.2756, "bradesco")
    c.setFont("Helvetica-Bold", 13)
    c.drawString(276.42, _py(652.37) + 8.7, "Pagamento concluído")

    def caixa(top: float, bottom: float):
        c.setStrokeColorRGB(0.2, 0.2, 0.2)
        c.setLineWidth(1)
        c.rect(39.7, _py_raw(bottom), 572.3 - 39.7, _py_raw(top) - _py_raw(bottom), stroke=1, fill=0)

    # Caixa 1: 169.5 -> 262.1 ; Caixa 2: 279.1 -> 698.5
    caixa(169.5, 262.1)
    caixa(279.1, 698.5)

    def linha(top: float, rotulo: str, valor_txt: str, bold_valor=False):
        c.setFont("Helvetica", 10)
        c.setFillColorRGB(0.4, 0.4, 0.4)
        c.drawString(59.5, _py(top), rotulo)
        c.setFillColorRGB(0, 0, 0)
        c.setFont("Helvetica-Bold" if bold_valor else "Helvetica", 11)
        c.drawString(59.5 + 170, _py(top), valor_txt)

    # Caixa 1 - cabecalho do pagamento
    c.setFont("Helvetica-Bold", 13)
    c.setFillColorRGB(0, 0, 0)
    c.drawString(59.5, _py(185.0), "Pagamento concluído")
    c.setFont("Helvetica-Bold", 20)
    c.setFillColorRGB(0.933333, 0.078431, 0.156863)
    c.drawString(59.5, _py(215.0), _moeda(valor_pago))
    linha(248.0, "Data e hora", data_hora)

    # Caixa 2 - detalhes
    linha(295.0, "Quem pagou", compradora)
    linha(315.0, "CPF", "***.924.194-**")
    linha(335.0, "Quem recebeu", "OLX BRASIL L.T.D.A")
    linha(355.0, "CNPJ", "60.453.597/0004-02")
    linha(375.0, "Instituição", "SILIUM INFRAESTRUTURA TECNOLOGIA")
    linha(395.0, "Controle", controle)
    linha(415.0, "Identificador", identificador)
    linha(435.0, "Chave Pix", chave)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(59.5, _py(470.0), "Autenticação")
    c.setFont("Courier", 9.5)
    c.drawString(59.5, _py(488.0), autent_1)
    c.drawString(59.5, _py(503.0), autent_2)
    c.drawString(59.5, _py(518.0), "  00384735 00881500 0")
    c.showPage()
    c.save()
    return caminho
