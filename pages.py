"""Gera as paginas HTML estilo OLX Pay (mobile-first)."""
import os
from jinja2 import Environment, FileSystemLoader

BASE = os.path.dirname(os.path.abspath(__file__))
env = Environment(
    loader=FileSystemLoader([
        os.path.join(BASE, "templates"),
        BASE,
    ]),
    auto_reload=True,
)

CSS = """
* { margin:0; padding:0; box-sizing:border-box; font-family:'Segoe UI',Roboto,Arial,sans-serif; -webkit-tap-highlight-color:transparent; }
body { background:#f3f1f7; color:#202026; }
.topo { background:#6A32AD; color:#fff; padding:14px 16px; display:flex; align-items:center; gap:12px; position:sticky; top:0; z-index:50; box-shadow:0 2px 12px rgba(106,50,173,.35); }
.topo .logo { font-size:28px; font-weight:800; letter-spacing:-1px; }
.topo .selo { margin-left:auto; font-size:12px; opacity:.95; background:rgba(255,255,255,.15); padding:5px 10px; border-radius:999px; }
.wrap { max-width:480px; margin:0 auto; padding:16px 14px 110px; }
.card { background:#fff; border-radius:20px; padding:18px; margin-bottom:14px; box-shadow:0 3px 14px rgba(0,0,0,.07); border:1px solid #efeaf7; }
.verde { background:#e8f5ee; border:1px solid #bfe6cf; border-radius:16px; padding:14px 16px; display:flex; align-items:center; gap:10px; margin-bottom:14px; font-weight:600; color:#1d7a45; font-size:15px; }
.titulo { font-size:22px; font-weight:800; margin-bottom:6px; line-height:1.25; }
.preco { font-size:28px; font-weight:800; color:#6A32AD; }
.grid2 { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
@media (max-width:480px){ .grid2 { grid-template-columns:1fr; } }
.rotulo { font-size:11px; letter-spacing:1px; color:#888; font-weight:700; margin-bottom:6px; text-transform:uppercase; }
.linha { display:flex; justify-content:space-between; gap:12px; padding:10px 0; border-bottom:1px solid #eee; font-size:14px; }
.linha:last-child { border-bottom:none; }
.linha b { text-align:right; }
.btn { display:block; width:100%; text-align:center; background:linear-gradient(135deg,#7B3FC9,#5B21B6); color:#fff; font-size:17px; font-weight:700; padding:16px; border-radius:14px; text-decoration:none; margin-top:8px; border:none; cursor:pointer; box-shadow:0 6px 18px rgba(106,50,173,.35); }
.btn:active { transform:scale(.98); }
.btn-laranja { background:linear-gradient(135deg,#FF8A00,#F97316); box-shadow:0 6px 18px rgba(249,115,22,.35); }
.taxa-card { background:linear-gradient(135deg,#7B3FC9,#4A148C); color:#fff; border-radius:24px; padding:26px 20px; text-align:center; margin-bottom:14px; box-shadow:0 10px 30px rgba(74,20,140,.35); }
.taxa-card .selo { display:inline-block; background:rgba(255,255,255,.2); border-radius:999px; padding:6px 14px; font-size:12px; letter-spacing:1px; margin-bottom:12px; }
.taxa-card .valor { font-size:40px; font-weight:800; margin:10px 0; }
.motivos { display:grid; gap:10px; }
.motivo { background:#fff; border-radius:16px; padding:14px 16px; display:flex; gap:12px; align-items:flex-start; box-shadow:0 2px 8px rgba(0,0,0,.05); border:1px solid #f0eaf7; }
.motivo .num { background:#6A32AD; color:#fff; font-weight:800; border-radius:10px; min-width:38px; height:38px; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.motivo b { display:block; margin-bottom:3px; font-size:15px; }
.motivo p { font-size:13px; color:#666; }
.qr-box { text-align:center; padding:18px; }
.qr-box img { width:230px; height:230px; max-width:100%; }
.timer { background:#fff3e0; border:1px solid #ffcc80; color:#b35c00; border-radius:14px; padding:12px 16px; text-align:center; font-weight:700; margin:14px 0; font-size:16px; }
.timer-bar { height:6px; background:#ffe0b2; border-radius:99px; overflow:hidden; margin-top:8px; }
.timer-fill { height:100%; background:linear-gradient(90deg,#FF8A00,#F97316); width:100%; transition:width 1s linear; }
.pix-code { background:#f0ebfa; border-radius:12px; padding:14px; font-size:12px; word-break:break-all; color:#4A148C; margin-top:12px; text-align:left; }
.foto-produto { width:100%; max-height:280px; object-fit:cover; border-radius:16px; margin-bottom:14px; background:#ddd; }
.fotos { display:flex; gap:10px; overflow-x:auto; padding-bottom:8px; }
.fotos img { height:150px; border-radius:12px; }
.passos { display:flex; gap:12px; text-align:left; }
.passos .icone { background:#f0ebfa; border-radius:12px; width:44px; height:44px; display:flex; align-items:center; justify-content:center; font-size:20px; flex-shrink:0; }
.passos b { display:block; font-size:14px; margin-bottom:2px; }
.passos p { font-size:12px; color:#666; }
.passos .passo { display:flex; gap:10px; margin-bottom:14px; }
.alerta { background:#fff3e0; border:1px solid #ffcc80; border-radius:16px; padding:14px 16px; display:flex; gap:12px; align-items:flex-start; margin:14px 0; }
.alerta .num { background:#F97316; color:#fff; font-weight:800; border-radius:50%; width:28px; height:28px; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.rodape-itens { display:grid; grid-template-columns:repeat(4,1fr); gap:8px; text-align:center; font-size:11px; color:#666; margin-top:14px; }
.rodape-itens div { background:#fff; border-radius:12px; padding:10px 4px; border:1px solid #eee; }
.carteira { background:linear-gradient(135deg,#7B3FC9,#4A148C); color:#fff; border-radius:24px; padding:22px 18px; margin-bottom:14px; box-shadow:0 10px 30px rgba(74,20,140,.35); }
.carteira .saldo { font-size:38px; font-weight:800; margin:6px 0; }
.carteira .rotulo { color:rgba(255,255,255,.8); }
.btns-carteira { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:12px; }
.btn-carteira { background:#fff; border:none; border-radius:14px; padding:14px; font-size:16px; font-weight:700; cursor:pointer; color:#202026; box-shadow:0 3px 10px rgba(0,0,0,.08); }
.progresso { display:flex; align-items:flex-start; margin:18px 0 8px; }
.progresso .etapa { flex:1; text-align:center; position:relative; }
.progresso .etapa .bolinha { width:28px; height:28px; border-radius:50%; background:#e0e0e0; margin:0 auto 6px; display:flex; align-items:center; justify-content:center; font-size:14px; color:#fff; position:relative; z-index:2; }
.progresso .etapa.feito .bolinha { background:#22c55e; }
.progresso .etapa.atual .bolinha { background:#fff; border:3px solid #22c55e; }
.progresso .etapa p { font-size:11px; color:#666; font-weight:600; line-height:1.2; }
.progresso .etapa::before { content:''; position:absolute; top:14px; left:-50%; width:100%; height:3px; background:#e0e0e0; z-index:1; }
.progresso .etapa:first-child::before { display:none; }
.progresso .etapa.feito::before { background:#22c55e; }
.progresso .etapa.atual::before { background:linear-gradient(90deg,#22c55e,#e0e0e0); }
.item-lista { display:flex; gap:12px; align-items:flex-start; padding:14px 0; border-bottom:1px solid #f0f0f0; }
.item-lista:last-child { border-bottom:none; }
.item-lista .icone { background:#e8f5ee; border-radius:12px; width:42px; height:42px; display:flex; align-items:center; justify-content:center; font-size:19px; flex-shrink:0; }
.item-lista b { display:block; font-size:15px; }
.item-lista p { font-size:13px; color:#666; }
.chat-fab { position:fixed; bottom:20px; right:16px; width:58px; height:58px; border-radius:50%; background:linear-gradient(135deg,#7B3FC9,#5B21B6); color:#fff; border:none; font-size:26px; box-shadow:0 8px 24px rgba(106,50,173,.5); z-index:100; cursor:pointer; }
.chat-fab .badge { position:absolute; top:-4px; right:-4px; background:#ef4444; color:#fff; font-size:12px; font-weight:800; border-radius:999px; padding:3px 7px; }
.chat-box { position:fixed; bottom:88px; right:12px; left:12px; max-width:440px; margin-left:auto; background:#fff; border-radius:20px; box-shadow:0 12px 40px rgba(0,0,0,.25); z-index:101; display:none; overflow:hidden; }
.chat-box.aberto { display:flex; flex-direction:column; }
.chat-head { background:#6A32AD; color:#fff; padding:14px 16px; display:flex; align-items:center; gap:10px; }
.chat-head .online { font-size:12px; opacity:.9; }
.chat-body { max-height:340px; overflow-y:auto; padding:14px; display:flex; flex-direction:column; gap:8px; background:#f7f5fb; }
.msg { max-width:85%; padding:10px 12px; border-radius:14px; font-size:14px; line-height:1.4; }
.msg.bot { background:#fff; align-self:flex-start; border:1px solid #eee; border-bottom-left-radius:4px; }
.msg.user { background:#6A32AD; color:#fff; align-self:flex-end; border-bottom-right-radius:4px; }
.chat-faq { padding:10px 14px; display:flex; flex-wrap:wrap; gap:6px; border-top:1px solid #eee; background:#fff; }
.chat-faq button { background:#f0ebfa; color:#5B21B6; border:none; border-radius:999px; padding:7px 12px; font-size:13px; font-weight:600; cursor:pointer; }
.chat-input { display:flex; gap:8px; padding:10px; border-top:1px solid #eee; background:#fff; }
.chat-input input { flex:1; padding:11px 12px; border:2px solid #e0e0e0; border-radius:12px; font-size:15px; outline:none; }
.chat-input button { background:#6A32AD; color:#fff; border:none; border-radius:12px; padding:0 16px; font-weight:700; cursor:pointer; }
input[type=text], input[type=email], input[type=tel] { width:100%; padding:12px; border:2px solid #e0e0e0; border-radius:10px; font-size:15px; outline:none; background:#fff; }
input:focus { border-color:#6A32AD; }
label { display:block; font-size:13px; font-weight:700; color:#555; margin-bottom:4px; }
.campo { margin-bottom:16px; }
.erro { color:#dc2626; font-size:13px; margin-top:4px; display:none; }
.chat-pagina { background:#fff; border-radius:20px; box-shadow:0 3px 14px rgba(0,0,0,.07); overflow:hidden; }
.chat-pagina .chat-body { max-height:55vh; }
"""


def _render(template_nome, contexto):
    t = env.get_template(template_nome)
    return t.render(css=CSS, **contexto)


def pagina_venda(anuncio, compradora, codigo_venda, data_venda):
    return _render("venda.html", dict(
        anuncio=anuncio, compradora=compradora,
        codigo_venda=codigo_venda, data_venda=data_venda,
    ))


def pagina_carteira(anuncio, compradora, codigo_venda, data_venda):
    return _render("carteira.html", dict(
        anuncio=anuncio, compradora=compradora,
        codigo_venda=codigo_venda, data_venda=data_venda,
    ))


def pagina_taxa(anuncio, taxa, codigo_venda):
    return _render("taxa.html", dict(anuncio=anuncio, taxa=taxa, codigo_venda=codigo_venda))


def pagina_dados(anuncio, taxa, codigo_venda):
    return _render("dados.html", dict(anuncio=anuncio, taxa=taxa, codigo_venda=codigo_venda))


def pagina_pagamento(anuncio, taxa, chave_pix, codigo_venda, qr_img_path):
    return _render("pagamento.html", dict(
        anuncio=anuncio, taxa=taxa, chave_pix=chave_pix,
        codigo_venda=codigo_venda, qr_img=qr_img_path,
    ))


def pagina_chat_operador(codigo_venda):
    return _render("chat_operador.html", dict(codigo_venda=codigo_venda))
