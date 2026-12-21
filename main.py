"""Entrada única: roda o web.py (Flask) e o bot.py (Telegram) no mesmo processo."""
import os
import threading
import asyncio

from web import app as web_app


def _rodar_web():
    port = int(os.environ.get("PORT", 8080))
    print(f"Servidor web rodando em 0.0.0.0:{port}")
    web_app.run(host="0.0.0.0", port=port, debug=False)


def _rodar_bot():
    import bot as bot_module
    asyncio.run(bot_module.main_async())


if __name__ == "__main__":
    thread = threading.Thread(target=_rodar_web, daemon=True)
    thread.start()
    _rodar_bot()
