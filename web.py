"""Servidor web — serve as paginas OLX Pay por link."""
import os
import json
import time
from flask import Flask, send_from_directory, request

app = Flask(__name__)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


@app.route("/")
def index():
    return """
    <!DOCTYPE html><html><head><meta charset="utf-8">
    <title>OLX Pay Vendas</title>
    <style>
        body { font-family: sans-serif; background: #f5f5f7; display: flex;
               align-items: center; justify-content: center; height: 100vh; }
        .card { background: #fff; border-radius: 20px; padding: 40px; text-align: center;
                box-shadow: 0 4px 20px rgba(0,0,0,.1); }
        h1 { color: #6A32AD; }
    </style></head><body>
    <div class="card">
        <h1>olx pay</h1>
        <p>Acesse o link da sua venda para ver as paginas.</p>
    </div>
    </body></html>
    """


def _ler(codigo, nome):
    path = os.path.join(OUT_DIR, f"{nome}_{codigo}.html")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read()
    return "<h1>Pagina nao encontrada</h1>", 404


def _chat_path(codigo):
    return os.path.join(OUT_DIR, f"chat_{codigo}.json")


def _carregar_chat(codigo):
    path = _chat_path(codigo)
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def _salvar_chat(codigo, mensagens):
    with open(_chat_path(codigo), "w", encoding="utf-8") as f:
        json.dump(mensagens, f, ensure_ascii=False, indent=2)


@app.route("/site/<codigo>")
def site_venda(codigo):
    return _ler(codigo, "venda")


@app.route("/site/<codigo>/carteira")
def site_carteira(codigo):
    return _ler(codigo, "carteira")


@app.route("/site/<codigo>/taxa")
def site_taxa(codigo):
    return _ler(codigo, "taxa")


@app.route("/site/<codigo>/dados")
def site_dados(codigo):
    return _ler(codigo, "dados")


@app.route("/site/<codigo>/pagamento")
def site_pagamento(codigo):
    return _ler(codigo, "pagamento")


@app.route("/site/<codigo>/chat-operador")
def site_chat_operador(codigo):
    return _ler(codigo, "chat_operador")


@app.route("/site/<codigo>/comprovante")
def site_comprovante(codigo):
    return _ler(codigo, "comprovante")


@app.route("/site/<codigo>/salvar", methods=["POST"])
def site_salvar(codigo):
    dados = request.get_json()
    path = os.path.join(OUT_DIR, f"dados_{codigo}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)
    return {"ok": True}


@app.route("/site/<codigo>/chat", methods=["POST"])
def site_chat(codigo):
    dados = request.get_json() or {}
    mensagens = _carregar_chat(codigo)
    mensagens.append({"de": "vitima", "texto": dados.get("mensagem", ""), "ts": time.time()})
    _salvar_chat(codigo, mensagens)
    return {"ok": True}


@app.route("/site/<codigo>/responder", methods=["POST"])
def site_responder(codigo):
    dados = request.get_json() or {}
    mensagens = _carregar_chat(codigo)
    mensagens.append({"de": "operador", "texto": dados.get("mensagem", ""), "ts": time.time()})
    _salvar_chat(codigo, mensagens)
    return {"ok": True}


@app.route("/site/<codigo>/chat-historico")
def site_chat_historico(codigo):
    return {"mensagens": _carregar_chat(codigo)}


@app.route("/site/<codigo>/nova-chave", methods=["POST"])
def site_nova_chave(codigo):
    with open(os.path.join(OUT_DIR, f"nova_chave_{codigo}.txt"), "w", encoding="utf-8") as f:
        f.write("nova_chave")
    return {"ok": True}


@app.route("/site/<codigo>/qr.png")
def site_qr(codigo):
    path = os.path.join(OUT_DIR, f"qr_{codigo}.png")
    if os.path.exists(path):
        return send_from_directory(OUT_DIR, f"qr_{codigo}.png")
    return "", 404


@app.route("/site/<codigo>/comprovante_olx.png")
def site_comprovante_olx(codigo):
    path = os.path.join(OUT_DIR, f"comprovante_olx_{codigo}.png")
    if os.path.exists(path):
        return send_from_directory(OUT_DIR, f"comprovante_olx_{codigo}.png")
    return "", 404


@app.route("/site/<codigo>/recibo.pdf")
def site_recibo(codigo):
    path = os.path.join(OUT_DIR, f"recibo_{codigo}.pdf")
    if os.path.exists(path):
        return send_from_directory(OUT_DIR, f"recibo_{codigo}.pdf")
    return "", 404


@app.route("/debug")
def debug():
    if not os.path.exists(OUT_DIR):
        return f"OUT_DIR não existe: {OUT_DIR}"
    return f"OUT_DIR: {OUT_DIR}<br>Arquivos: {os.listdir(OUT_DIR)}"


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    print(f"Servidor rodando em http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=False)
