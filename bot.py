"""Bot OLX Pay — extrai anuncio, monta paginas e comprovantes fake."""
import os
import re
import json
import random
import string
import logging
import asyncio
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (Application, CommandHandler, MessageHandler,
                          CallbackQueryHandler, ContextTypes, filters)

from scraper import scrape, scrape_manual
from comprovantes import gerar_comprovante_olx, gerar_comprovante_pix, gerar_qr_olx
import pages

logging.basicConfig(level=logging.INFO)
TOKEN = os.environ.get("BOT_TOKEN", "SEU_TOKEN_AQUI")
SITE_URL = os.environ.get("SITE_URL", "http://localhost:8080")
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

ESTADOS = {}
ADMIN_IDS = set()
GRUPOS_ATIVOS = set()
VENDA_POR_CODIGO = {}


def novo_estado(chat_id):
    ESTADOS[chat_id] = {
        "etapa": 1,
        "anuncio": None,
        "compradora": None,
        "pix": None,
        "taxa": None,
        "desconto": None,
        "forma": None,
        "codigo": "".join(random.choices(string.ascii_uppercase + string.digits, k=15)),
        "operador_id": None,
        "operador_username": None,
    }


def moeda(v):
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def base_url_limpa():
    base = SITE_URL.rstrip("/")
    if "/site/" in base:
        base = base.split("/site/")[0]
    elif base.endswith("/site"):
        base = base[:-5]
    return base


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    novo_estado(update.effective_chat.id)
    await update.message.reply_text(
        "\U0001f517 *Etapa 1 de 6: Envie o link da OLX* (ou digite `cancelar`):\n\n"
        "Exemplo: `https://www.olx.com.br/...`",
        parse_mode="Markdown",
    )


async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    novo_estado(update.effective_chat.id)
    await update.message.reply_text("\u274c Cancelado. Digite /novo para comecar de novo.")


async def novo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.type in ("group", "supergroup") and chat.id not in GRUPOS_ATIVOS:
        await update.message.reply_text(
            "\u26a0\ufe0f Contate um adm para ativar o bot neste grupo.\n\n"
            "Um administrador do bot pode usar /ativar para liberar o uso."
        )
        return
    await start(update, context)


async def ativar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("\u26a0\ufe0f Só um administrador do bot pode ativar este grupo.")
        return
    GRUPOS_ATIVOS.add(chat_id)
    await update.message.reply_text("\u2705 Bot ativado neste grupo! Use /novo para comecar.")


async def desativar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id
    if user_id not in ADMIN_IDS:
        await update.message.reply_text("\u26a0\ufe0f Só um administrador do bot pode desativar este grupo.")
        return
    GRUPOS_ATIVOS.discard(chat_id)
    await update.message.reply_text("\u26a0\ufe0f Bot desativado neste grupo.")


async def receber(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    est = ESTADOS.get(chat_id)
    if not est:
        novo_estado(chat_id)
        est = ESTADOS[chat_id]

    texto = update.message.text.strip()
    if context.user_data.get("qr_modo"):
        if await receber_qr(update, context):
            return
    if texto.lower() == "cancelar":
        await cancelar(update, context)
        return

    etapa = est["etapa"]

    if etapa == 1:
        url = re.search(r"https?://\S+", texto)
        if not url:
            await update.message.reply_text("\u26a0\ufe0f Mande um link valido da OLX (ou `cancelar`).")
            return
        await update.message.reply_text("\U0001f50e Extraindo dados do anuncio...")
        try:
            anuncio = scrape(url.group(0))
        except Exception:
            anuncio = scrape_manual(url.group(0))
            await update.message.reply_text(
                "\u26a0\ufe0f Nao consegui ler o anuncio automaticamente.\n"
                "Me diga titulo e preco na mao:\n"
                "Formato: `TITULO | PRECO`",
                parse_mode="Markdown",
            )
            est["etapa"] = 1.5
            return
        est["anuncio"] = anuncio
        est["etapa"] = 2
        await update.message.reply_text(
            f"\u2705 Link validado com sucesso!\n\n"
            f"\U0001f4e6 *{anuncio.titulo}*\n\U0001f4b0 {moeda(anuncio.preco)}\n\n"
            f"\U0001f464 *Etapa 2 de 6: Envie o NOME DA COMPRADORA* (ou `cancelar`):",
            parse_mode="Markdown",
        )
        return

    if etapa == 1.5:
        partes = [p.strip() for p in texto.split("|")]
        if len(partes) >= 2:
            est["anuncio"].titulo = partes[0]
            est["anuncio"].preco = float(re.sub(r"[^\d.,]", "", partes[1]).replace(",", ".") or 0)
        est["etapa"] = 2
        await update.message.reply_text(
            f"\u2705 Anuncio registrado!\n\n"
            f"\U0001f464 *Etapa 2 de 6: Envie o NOME DA COMPRADORA* (ou `cancelar`):",
            parse_mode="Markdown",
        )
        return

    if etapa == 2:
        est["compradora"] = texto
        est["etapa"] = 3
        await update.message.reply_text(
            f"\u2705 Compradora registrada: *{texto}*\n\n"
            f"\U0001f4cb *Etapa 3 de 6: Envie o codigo do PIX COPIA E COLA* (ou `cancelar`):",
            parse_mode="Markdown",
        )
        return

    if etapa == 3:
        est["pix"] = texto
        est["etapa"] = 4
        await update.message.reply_text(
            f"\u2705 Pix registrado!\n\n"
            f"\U0001f4b8 *Etapa 4 de 6: Envie o valor da TAXA* (Ex: `149`, `149,00` ou `25`). "
            f"Se nao houver taxa, digite `0`:",
            parse_mode="Markdown",
        )
        return

    if etapa == 4:
        try:
            est["taxa"] = float(texto.replace(",", "."))
        except ValueError:
            await update.message.reply_text("\u26a0\ufe0f Valor invalido. Tente de novo (ex: 149 ou 149,00).")
            return
        est["etapa"] = 5
        await update.message.reply_text(
            f"\u2705 Taxa registrada!\n\n"
            f"\U0001f3f7\ufe0f *Etapa 5 de 6: Teve DESCONTO no produto?*\n\n"
            f"\u2022 Envie a porcentagem (ex: `15` = 15% off)\n"
            f"\u2022 Ou digite `.` para pular (sem desconto)\n"
            f"\u2022 Ou `cancelar` para abortar",
            parse_mode="Markdown",
        )
        return

    if etapa == 5:
        if texto == ".":
            est["desconto"] = 0
        else:
            try:
                est["desconto"] = float(texto.replace(",", "."))
            except ValueError:
                await update.message.reply_text("\u26a0\ufe0f Mande a porcentagem (ex: 15) ou `.` para pular.")
                return
        est["etapa"] = 6
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("\U0001f48e PIX", callback_data="forma_pix"),
            InlineKeyboardButton("\U0001f4b3 CARTAO DE CREDITO", callback_data="forma_cartao"),
        ]])
        await update.message.reply_text(
            f"\u2705 Desconto registrado!\n\n"
            f"\U0001f3e6 *Etapa 6 de 6: A venda e no PIX ou no CARTAO DE CREDITO?*",
            reply_markup=kb, parse_mode="Markdown",
        )
        return


async def cmd_qr(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if not args:
        await update.message.reply_text("Uso: `/qr CODIGO` (ex: `/qr FXM78S4F9L8MN19`)", parse_mode="Markdown")
        return
    codigo = args[0].strip().upper()
    if codigo not in VENDA_POR_CODIGO:
        await update.message.reply_text(f"\u26a0\ufe0f Codigo `{codigo}` nao encontrado. Gere uma venda primeiro.", parse_mode="Markdown")
        return
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("Trocar o valor da taxa?", callback_data=f"qr_taxa_{codigo}"),
        InlineKeyboardButton("Atualizar o QR code", callback_data=f"qr_atualizar_{codigo}"),
    ]])
    await update.message.reply_text(
        f"\U0001f4cb Venda `{codigo}`\n\nO que voce quer fazer?",
        reply_markup=kb, parse_mode="Markdown",
    )


async def qr_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data.startswith("qr_taxa_"):
        codigo = data.split("_", 2)[2]
        context.user_data["qr_codigo"] = codigo
        context.user_data["qr_modo"] = "taxa"
        await q.message.reply_text(f"Envie o *novo valor da taxa* para `{codigo}`:", parse_mode="Markdown")
    elif data.startswith("qr_atualizar_"):
        codigo = data.split("_", 2)[2]
        context.user_data["qr_codigo"] = codigo
        context.user_data["qr_modo"] = "qr"
        await q.message.reply_text(f"Envie o *novo codigo Pix* (copia e cola) para `{codigo}`:", parse_mode="Markdown")


async def receber_qr(update: Update, context: ContextTypes.DEFAULT_TYPE):
    modo = context.user_data.get("qr_modo")
    codigo = context.user_data.get("qr_codigo")
    if not modo or not codigo:
        return False
    venda = VENDA_POR_CODIGO.get(codigo)
    if not venda:
        return False
    texto = update.message.text.strip()
    if modo == "taxa":
        try:
            nova_taxa = float(texto.replace(",", "."))
        except ValueError:
            await update.message.reply_text("\u26a0\ufe0f Valor invalido. Tente de novo.")
            return True
        venda["taxa"] = nova_taxa
        context.user_data["qr_modo"] = "pix_nova_taxa"
        await update.message.reply_text(f"\u2705 Nova taxa: {moeda(nova_taxa)}\n\nAgora envie o *novo codigo Pix*:", parse_mode="Markdown")
        return True
    if modo == "pix_nova_taxa":
        venda["pix"] = texto
        await _regenerar_pagamento(codigo, venda)
        context.user_data.pop("qr_modo", None)
        context.user_data.pop("qr_codigo", None)
        await update.message.reply_text(f"\u2705 Taxa e QR atualizados no site `{codigo}`!")
        return True
    if modo == "qr":
        venda["pix"] = texto
        await _regenerar_pagamento(codigo, venda)
        context.user_data.pop("qr_modo", None)
        context.user_data.pop("qr_codigo", None)
        await update.message.reply_text(f"\u2705 QR code atualizado no site `{codigo}`!")
        return True
    return False


async def _regenerar_pagamento(codigo, venda):
    gerar_qr_olx(venda["pix"], f"{OUT_DIR}/qr_{codigo}.png")
    html_pag = pages.pagina_pagamento(venda["anuncio"], venda["taxa"], venda["pix"], codigo, f"/site/{codigo}/qr.png")
    with open(f"{OUT_DIR}/pagamento_{codigo}.html", "w", encoding="utf-8") as f:
        f.write(html_pag)
    html_taxa = pages.pagina_taxa(venda["anuncio"], venda["taxa"], codigo)
    with open(f"{OUT_DIR}/taxa_{codigo}.html", "w", encoding="utf-8") as f:
        f.write(html_taxa)


async def escolher_forma(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    chat_id = q.message.chat_id
    est = ESTADOS.get(chat_id)
    if not est:
        return
    est["forma"] = "pix" if q.data == "forma_pix" else "cartao"
    est["operador_id"] = q.from_user.id
    est["operador_username"] = q.from_user.username or ""
    await q.message.reply_text(f"\u2705 Forma de pagamento: {est['forma'].upper()}")
    try:
        await gerar_tudo(update, context, chat_id, est)
    except Exception as e:
        import traceback
        traceback.print_exc()
        await q.message.reply_text(
            f"\u26a0\ufe0f Erro ao gerar os arquivos:\n`{e}`\n\n"
            f"Digite /novo para tentar de novo.",
            parse_mode="Markdown",
        )


async def gerar_tudo(update, context, chat_id, est):
    anuncio = est["anuncio"]
    taxa = est["taxa"] or 0
    compradora = est["compradora"]
    codigo = est["codigo"]
    MESES = ["janeiro","fevereiro","março","abril","maio","junho",
             "julho","agosto","setembro","outubro","novembro","dezembro"]
    agora = datetime.now()
    data_venda = f"{agora.day} de {MESES[agora.month-1]} de {agora.year} as {agora.strftime('%H:%M')}"

    os.makedirs(OUT_DIR, exist_ok=True)

    # 1) Comprovante OLX (PNG)
    img_olx = gerar_comprovante_olx(anuncio, compradora, codigo, f"{OUT_DIR}/comprovante_olx_{codigo}.png", est.get("desconto") or 0)

    # 2) Recibo Pix (PDF Bradesco)
    recibo_path = f"{OUT_DIR}/recibo_{codigo}.pdf"
    gerar_comprovante_pix(anuncio.preco, est["pix"], compradora, recibo_path, est.get("desconto") or 0)

    # 3) QR Code (com "olx" no meio)
    qr_path = f"{OUT_DIR}/qr_{codigo}.png"
    gerar_qr_olx(est["pix"], qr_path)

    # 4) Paginas HTML (fluxo: venda -> carteira -> dados -> taxa -> pagamento -> comprovante)
    html_venda = pages.pagina_venda(anuncio, compradora, codigo, data_venda)
    html_carteira = pages.pagina_carteira(anuncio, compradora, codigo, data_venda)
    html_dados = pages.pagina_dados(anuncio, taxa, codigo)
    html_taxa = pages.pagina_taxa(anuncio, taxa, codigo)
    html_pag = pages.pagina_pagamento(anuncio, taxa, est["pix"], codigo, f"/site/{codigo}/qr.png")
    html_comp = pages._render("comprovante.html", dict(codigo_venda=codigo))
    html_chat_op = pages.pagina_chat_operador(codigo)

    for nome, h in [("venda", html_venda), ("carteira", html_carteira), ("dados", html_dados),
                    ("taxa", html_taxa), ("pagamento", html_pag), ("comprovante", html_comp), ("chat_operador", html_chat_op)]:
        with open(f"{OUT_DIR}/{nome}_{codigo}.html", "w", encoding="utf-8") as f:
            f.write(h)

    VENDA_POR_CODIGO[codigo] = {
        "chat_id": chat_id,
        "operador_id": est.get("operador_id"),
        "operador_username": est.get("operador_username", ""),
        "taxa": taxa,
        "pix": est["pix"],
        "anuncio": anuncio,
        "compradora": compradora,
        "desconto": est.get("desconto") or 0,
    }

    # 5) Envia pro chat
    with open(img_olx, "rb") as f:
        await context.bot.send_photo(chat_id, f, caption="\U0001f9fe Comprovante da OLX")
    with open(recibo_path, "rb") as f:
        await context.bot.send_document(chat_id, f, caption="\U0001f48e Comprovante Pix (Bradesco)")

    # 6) Link do site
    link = f"{base_url_limpa()}/site/{codigo}"
    await context.bot.send_message(
        chat_id,
        f"\u2705 Pronto!\n\n"
        f"\U0001f517 Link do site: {link}\n\n"
        f"Digite /novo para a proxima venda."
    )

    novo_estado(chat_id)


async def cmd_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if not args:
        await update.message.reply_text("Uso: `/chat CODIGO` (ex: `/chat 23XTIDK64KYT88O`)", parse_mode="Markdown")
        return
    codigo = args[0].strip().upper()
    if codigo not in VENDA_POR_CODIGO:
        await update.message.reply_text(f"\u26a0\ufe0f Codigo `{codigo}` nao encontrado. Gere uma venda primeiro.", parse_mode="Markdown")
        return
    link = f"{base_url_limpa()}/site/{codigo}/chat-operador"
    await update.message.reply_text(
        f"\U0001f4ac Chat da venda `{codigo}`\n\n"
        f"\U0001f517 Abra aqui: {link}\n\n"
        f"Responda como atendente da OLX. As mensagens aparecem na tela da PENA."
    )


async def checar_preenchimentos(context):
    """Verifica se a vitima preencheu os dados e manda a ficha no Telegram."""
    enviados = set()
    while True:
        await asyncio.sleep(3)
        out_dir = OUT_DIR
        if not os.path.exists(out_dir):
            continue
        for arquivo in os.listdir(out_dir):
            if arquivo.startswith("dados_") and arquivo.endswith(".json"):
                codigo = arquivo.replace("dados_", "").replace(".json", "")
                if codigo in enviados:
                    continue
                path = os.path.join(out_dir, arquivo)
                try:
                    with open(path, encoding="utf-8") as f:
                        dados = json.load(f)
                except (json.JSONDecodeError, OSError):
                    continue
                enviados.add(codigo)
                chat_operador = context.bot_data.get("chat_operador")
                if not chat_operador:
                    continue
                venda = VENDA_POR_CODIGO.get(codigo)
                arroba = f"@{venda['operador_username']}" if venda and venda.get("operador_username") else "@"
                msg = (
                    f"\U0001f4e5 *Novo Formul\u00e1rio Recebido*\n\n"
                    f"\U0001f468\u200d\U0001f4bb {arroba}\n"
                    f"\U0001f194 ID: {codigo}\n"
                    f"\U0001f464 Nome: {dados.get('nome', '\u2014')}\n"
                    f"\U0001f9ce CPF: {dados.get('cpf', '\u2014')}\n"
                    f"\U0001f382 Nascimento: {dados.get('nascimento', '\u2014')}\n"
                    f"\U0001f4e7 Email: {dados.get('email', '\u2014')}\n"
                    f"\U0001f4f1 Telefone: {dados.get('telefone', '\u2014')}\n"
                    f"\U0001f3e6 Banco: {dados.get('banco', '\u2014')}\n"
                    f"\U0001f511 Chave PIX: {dados.get('chavepix', '\u2014')}"
                )
                try:
                    await context.bot.send_message(chat_operador, msg, parse_mode="Markdown")
                except Exception as e:
                    print(f"[bot] Erro ao enviar ficha: {e}")
            if arquivo.startswith("chat_") and arquivo.endswith(".json"):
                codigo = arquivo.replace("chat_", "").replace(".json", "")
                try:
                    with open(os.path.join(out_dir, arquivo), encoding="utf-8") as f:
                        mensagens = json.load(f)
                except (json.JSONDecodeError, OSError):
                    continue
                chave = (codigo, len(mensagens))
                if chave in enviados:
                    continue
                enviados.add(chave)
                venda = VENDA_POR_CODIGO.get(codigo)
                if not venda or not mensagens:
                    continue
                ultima = mensagens[-1]
                if ultima.get("de") != "vitima":
                    continue
                arroba = f"@{venda['operador_username']}" if venda.get("operador_username") else ""
                try:
                    await context.bot.send_message(
                        venda["chat_id"],
                        f"PENA ({codigo}) digitou no site: {ultima.get('texto', '')} {arroba}".strip(),
                    )
                except Exception as e:
                    print(f"[bot] Erro chat: {e}")
            if arquivo.startswith("nova_chave_") and arquivo.endswith(".txt"):
                codigo = arquivo.replace("nova_chave_", "").replace(".txt", "")
                venda = VENDA_POR_CODIGO.get(codigo)
                if venda:
                    arroba = f"@{venda['operador_username']}" if venda.get("operador_username") else ""
                    try:
                        await context.bot.send_message(venda["chat_id"], f"\U0001f4f1 PENA ({codigo}) pediu nova chave Pix {arroba}".strip())
                    except Exception:
                        pass
                    os.remove(os.path.join(out_dir, arquivo))


async def main_async():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("novo", novo))
    app.add_handler(CommandHandler("cancelar", cancelar))
    app.add_handler(CommandHandler("ativar", ativar))
    app.add_handler(CommandHandler("desativar", desativar))
    app.add_handler(CommandHandler("qr", cmd_qr))
    app.add_handler(CommandHandler("chat", cmd_chat))
    app.add_handler(CallbackQueryHandler(escolher_forma, pattern="^forma_"))
    app.add_handler(CallbackQueryHandler(qr_callback, pattern="^qr_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, receber))

    chat_op = os.environ.get("CHAT_OPERADOR", "0")
    app.bot_data["chat_operador"] = int(chat_op) if chat_op.isdigit() else None
    for uid in os.environ.get("ADMIN_IDS", "").split(","):
        uid = uid.strip()
        if uid.isdigit():
            ADMIN_IDS.add(int(uid))
    if not ADMIN_IDS and chat_op.isdigit():
        ADMIN_IDS.add(int(chat_op))

    print("Bot rodando...")
    await app.initialize()
    await app.start()
    await app.updater.start_polling(drop_pending_updates=True)
    asyncio.create_task(checar_preenchimentos(app))
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main_async())
