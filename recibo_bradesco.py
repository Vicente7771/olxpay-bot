"""Gera o comprovante Pix estilo Bradesco em PDF — caixas quadriculadas e textos dentro."""
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color
import random
import string
from datetime import datetime


def gerar_recibo_pix_pdf(valor, nome_compradora, caminho="recibo_pix.pdf"):
    """Gera comprovante Pix estilo Bradesco em PDF."""
    W, H = letter  # 612 x 792

    c = canvas.Canvas(caminho, pagesize=(W, H))

    PRETO = Color(0, 0, 0)
    VERMELHO = Color(0.933333, 0.078431, 0.156863)
    CINZA_BORDA = Color(0.2, 0.2, 0.2)

    MARGEM_X = 39.7
    LARGURA = 532.6  # 572.3 - 39.7

    def py(top):
        return 792 - top - 8.7

    def py_raw(top):
        return 792 - top

    c.setStrokeColor(CINZA_BORDA)
    c.setLineWidth(0.5)
    c.rect(MARGEM_X, py_raw(262.1), LARGURA, 262.1 - 169.5, stroke=1, fill=0)
    c.rect(MARGEM_X, py_raw(698.5), LARGURA, 698.5 - 279.1, stroke=1, fill=0)

    ox, oy = 59.52756, 633.2756
    c.setFillColor(VERMELHO)
    c.setStrokeColor(VERMELHO)

    p = c.beginPath()
    p.moveTo(ox + 8.941314, oy + 33.60052)
    p.curveTo(ox + 12.23548, oy + 40.18885, ox + 18.82382, oy + 44.18891, ox + 24.47096, oy + 44.18891)
    p.curveTo(ox + 30.11811, oy + 44.18891, ox + 34.82406, oy + 41.60064, ox + 37.41234, oy + 38.30647)
    p.curveTo(ox + 37.88294, oy + 37.60058, ox + 37.17704, oy + 36.65939, ox + 36.47115, oy + 37.27116)
    p.curveTo(ox + 33.88287, oy + 39.34178, ox + 30.11811, oy + 40.65945, ox + 26.35335, oy + 40.65945)
    p.curveTo(ox + 20.7062, oy + 40.65945, ox + 16.94144, oy + 38.30647, ox + 15.05906, oy + 35.0123)
    p.lineTo(ox + 13.17667, oy + 31.71813)
    p.curveTo(ox + 12.00018, oy + 28.42397, ox + 11.76489, oy + 24.6592, ox + 12.14136, oy + 21.83563)
    p.curveTo(ox + 12.61196, oy + 18.54146, ox + 14.11786, oy + 16.65908, ox + 16.56496, oy + 15.71789)
    p.curveTo(ox + 17.31791, oy + 15.24729, ox + 17.03556, oy + 14.21198, ox + 16.23554, oy + 14.49434)
    p.curveTo(ox + 11.76489, oy + 17.36497, ox + 8.941314, oy + 21.36503, ox + 8.235421, oy + 26.07099)
    p.curveTo(ox + 8.000123, oy + 28.42397, ox + 8.141302, oy + 29.83575, ox + 8.470719, oy + 30.96518)
    p.lineTo(ox + 8.941314, oy + 33.60052)
    p.close()
    c.drawPath(p, fill=1, stroke=0)

    p2 = c.beginPath()
    p2.moveTo(ox + 3.058871, oy + 30.68282)
    p2.curveTo(ox + 7.529528, oy + 32.89462, ox + 14.11786, oy + 35.0123, ox + 22.58858, oy + 35.7182)
    p2.curveTo(ox + 34.82406, oy + 35.95349, ox + 45.17717, oy + 30.77694, ox + 45.27128, oy + 24.8945)
    p2.curveTo(ox + 45.17717, oy + 20.42384, ox + 39.05942, oy + 16.65908, ox + 32.94168, oy + 14.40022)
    p2.curveTo(ox + 32.00049, oy + 14.11786, ox + 31.76519, oy + 15.24729, ox + 32.70639, oy + 15.81201)
    p2.curveTo(ox + 37.17704, oy + 18.07087, ox + 40.23591, oy + 20.42384, ox + 40.23591, oy + 23.01212)
    p2.curveTo(ox + 40.00062, oy + 27.95337, ox + 29.17692, oy + 31.71813, ox + 13.17667, oy + 31.71813)
    p2.lineTo(ox + 8.470719, oy + 30.96518)
    p2.curveTo(ox + 6.117741, oy + 30.54165, ox + 4.470657, oy + 30.07105, ox + 3.529466, oy + 29.92987)
    p2.curveTo(ox + 2.823573, oy + 30.07105, ox + 2.729454, oy + 30.40047, ox + 3.058871, oy + 30.68282)
    p2.close()
    c.drawPath(p2, fill=1, stroke=0)

    p3 = c.beginPath()
    p3.moveTo(ox + 20.37678, oy + 13.36491)
    p3.lineTo(ox + 23.29448, oy + 15.57671)
    p3.lineTo(ox + 23.29448, oy + 3.953002)
    p3.lineTo(ox + 20.37678, oy + 3.953002)
    p3.close()
    c.drawPath(p3, fill=1, stroke=0)

    p4 = c.beginPath()
    p4.moveTo(ox + 24.47096, oy + 16.18848)
    p4.lineTo(ox + 27.76513, oy + 18.21204)
    p4.lineTo(ox + 28.6122, oy + 17.69439)
    p4.lineTo(ox + 28.6122, oy + 3.953002)
    p4.lineTo(ox + 24.47096, oy + 3.953002)
    p4.close()
    c.drawPath(p4, fill=1, stroke=0)

    c.setFont("Helvetica-Bold", 24)
    c.setFillColor(VERMELHO)
    c.drawString(110.55, 647.37, "bradesco")

    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(PRETO)
    c.drawString(276.42, 652.37, "Pagamento concluído")

    c.setFont("Helvetica", 11)
    c.setFillColor(PRETO)
    txt1 = "Recomendamos a impressão desse Comprovante"
    tw = c.stringWidth(txt1, "Helvetica", 11)
    c.drawString((W - tw) / 2, py(50.8), txt1)

    txt2 = "Para tanto, utilize a opção da impressão de seu dispositivo"
    tw = c.stringWidth(txt2, "Helvetica", 11)
    c.drawString((W - tw) / 2, py(64.8), txt2)

    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    c.drawString(59.5, py(175.2), f"Data e Hora: {agora}")

    controle = "E" + "".join(random.choices(string.ascii_uppercase + string.digits, k=28))
    c.drawString(59.5, py(191.2), f"Número de Controle: {controle}")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(59.5, py(218.5), "Dados de quem pagou:")

    c.setFont("Helvetica", 11)
    c.drawString(59.5, py(234.5), f"Nome: {nome_compradora.upper()}")
    c.drawString(59.5, py(250.5), "CPF: ***.924.194-**")
    c.drawString(59.5, py(266.5), "Instituição: Bradesco S/A")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(59.5, py(293.9), "Dados da Transação")

    c.setFont("Helvetica", 11)
    valor_fmt = f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    c.drawString(59.5, py(309.9), f"Valor: {valor_fmt}")

    identificador = "EPAY" + "".join(random.choices(string.ascii_lowercase + string.digits, k=22))
    c.drawString(59.5, py(325.9), f"Identificador: {identificador}")
    c.drawString(59.5, py(341.9), f"Data e Hora: {agora}")
    c.drawString(59.5, py(357.9), "Debitar da: Conta-Corrente")

    c.setFont("Helvetica-Bold", 11)
    c.drawString(59.5, py(385.2), "Dados de quem recebeu")

    c.setFont("Helvetica", 11)
    c.drawString(59.5, py(401.2), "Nome: OLX BRASIL L.T.D.A")
    c.drawString(59.5, py(417.2), "CNPJ 60453597000402")
    c.drawString(59.5, py(433.2), "Instituição: SILIUM INFRAESTRUTURA TECNOLOGIA")

    chave = "".join(random.choices(string.hexdigits.lower(), k=8)) + "-" + \
            "".join(random.choices(string.hexdigits.lower(), k=4)) + "-" + \
            "".join(random.choices(string.hexdigits.lower(), k=4)) + "-" + \
            "".join(random.choices(string.hexdigits.lower(), k=4)) + "-" + \
            "".join(random.choices(string.hexdigits.lower(), k=12))
    chave_txt = f"Chave: {chave}"
    if c.stringWidth(chave_txt, "Helvetica", 11) > 512.8:
        chave_txt = f"Chave: {chave[:36]}..."
    c.drawString(59.5, py(449.2), chave_txt)

    c.drawString(59.5, py(476.5), "Transação concluída pelo BRADESCO CELULAR")

    c.setFont("Helvetica-Bold", 11)
    txt_auth = "AUTENTICAÇÃO"
    tw = c.stringWidth(txt_auth, "Helvetica-Bold", 11)
    c.drawString((W - tw) / 2, py(546.4), txt_auth)

    c.setFont("Courier", 9.5)
    chars = string.ascii_letters + string.digits + "*@?#."
    for i, top in enumerate([571.3, 583.3, 595.3]):
        linha = " ".join("".join(random.choices(chars, k=8)) for _ in range(8))
        if i == 2:
            linha += " 00384735 00881500 0"
        if c.stringWidth(linha, "Courier", 9.5) > 512.8:
            linha = linha[:62]
        c.drawString(59.5, py(top), linha)

    c.save()
    return caminho
