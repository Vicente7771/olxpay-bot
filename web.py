"""Servidor web: serve as paginas de cada venda e recebe os eventos da vitima."""
import json
import os
from datetime import datetime

from flask import Flask, request, send_from_directory, abort, redirect

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "out")
os.makedirs(OUT, exist_ok=True)

app = Flask(__name__)


def _caminho_venda(codigo: str) -> str:
    pasta = os.path.join(OUT, codigo)
    if not os.path.isdir(pasta):
        abort(404)
    return pasta


def _registrar_evento(codigo: str, evento: dict) -> None:
    evento = dict(evento)
    evento.setdefault(
        "quando", datetime.now().strftime("%d/%m/%Y as %H:%M:%S")
    )
    caminho = os.path.join(OUT, f"eventos_{codigo}.json")
    eventos = []
    if os.path.exists(caminho):
        try:
            with open(caminho, encoding="utf-8") as f:
                eventos = json.load(f)
        except Exception:
            eventos = []
    eventos.append(evento)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(eventos, f, ensure_ascii=False, indent=2)


@app.route("/")
def index():
    return "olx pay", 200


@app.route("/site/<codigo>/")
def venda_barra(codigo):
    return send_from_directory(_caminho_venda(codigo), "venda.html")


@app.route("/site/<codigo>")
def venda(codigo):
    _caminho_venda(codigo)
    return redirect(f"/site/{codigo}/")


@app.route("/site/<codigo>/taxa")
def taxa(codigo):
    return send_from_directory(_caminho_venda(codigo), "taxa.html")


@app.route("/site/<codigo>/dados")
def dados(codigo):
    return send_from_directory(_caminho_venda(codigo), "dados.html")


@app.route("/site/<codigo>/pagamento")
def pagamento(codigo):
    return send_from_directory(_caminho_venda(codigo), "pagamento.html")


@app.route("/api/ollama", methods=["POST"])
def ollama_route():
    from ollama_service import chat

    data = request.get_json(silent=True) or {}
    mensagem = (data.get("mensagem") or "").strip()
    if not mensagem:
        return {"erro": "campo mensagem obrigatório"}, 400
    try:
        resposta = chat(mensagem)
    except Exception:
        return {"erro": "falha ao chamar o Ollama"}, 502
    return {"resposta": resposta}, 200


@app.route("/site/<codigo>/salvar", methods=["POST"])
def salvar(codigo):
    pasta = _caminho_venda(codigo)
    data = request.get_json(silent=True) or request.form.to_dict()
    if not data:
        return {"erro": "sem dados"}, 400
    with open(os.path.join(pasta, "dados.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    _registrar_evento(codigo, {"tipo": "dados_preenchidos", "dados": data})
    return {"ok": True}, 200


@app.route("/site/<codigo>/evento", methods=["POST"])
def evento(codigo):
    _caminho_venda(codigo)
    data = request.get_json(silent=True) or {}
    tipo = data.get("tipo", "")
    if tipo not in ("pagamento_acessado", "pix_copiado"):
        return {"erro": "tipo invalido"}, 400
    _registrar_evento(codigo, {"tipo": tipo})
    return {"ok": True}, 200


@app.route("/site/<codigo>/chat", methods=["GET", "POST"])
def chat(codigo):
    pasta = _caminho_venda(codigo)
    caminho = os.path.join(pasta, "mensagens.json")
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        texto = (data.get("texto") or "").strip()
        if not texto:
            return {"erro": "sem texto"}, 400
        msgs = []
        if os.path.exists(caminho):
            try:
                with open(caminho, encoding="utf-8") as f:
                    msgs = json.load(f)
            except Exception:
                msgs = []
        msgs.append(
            {
                "remetente": data.get("remetente", "vitima"),
                "texto": texto,
                "quando": datetime.now().strftime("%H:%M"),
            }
        )
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(msgs, f, ensure_ascii=False, indent=2)
        return {"ok": True}, 200
    msgs = []
    if os.path.exists(caminho):
        try:
            with open(caminho, encoding="utf-8") as f:
                msgs = json.load(f)
        except Exception:
            msgs = []
    return {"mensagens": msgs}, 200


@app.route("/site/<codigo>/qr.png")
def qr(codigo):
    return send_from_directory(_caminho_venda(codigo), "qr.png")


@app.route("/site/<codigo>/<arquivo>")
def arquivo(codigo, arquivo):
    if "/" in arquivo or arquivo not in (
        "foto_0.jpg",
        "foto_1.jpg",
        "foto_2.jpg",
        "foto_3.jpg",
    ):
        abort(404)
    return send_from_directory(_caminho_venda(codigo), arquivo)


@app.route("/site/<codigo>/comprovante_olx.png")
def comprovante_olx(codigo):
    return send_from_directory(
        _caminho_venda(codigo), "comprovante_olx.png"
    )


@app.route("/site/<codigo>/recibo.pdf")
def recibo(codigo):
    return send_from_directory(_caminho_venda(codigo), "recibo.pdf")


@app.route("/site/<codigo>/recibo.png")
def recibo_imagem(codigo):
    return send_from_directory(_caminho_venda(codigo), "recibo.png")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))