"""Chamada ao Ollama Cloud usada somente no servidor."""
import os

from ollama import Client

MODEL = "glm-5.3-flash"


def chat(mensagem: str) -> str:
    """Envia uma mensagem ao modelo e devolve somente o texto da resposta."""
    key = os.environ.get("OLLAMA_API_KEY", "")
    if not key:
        raise RuntimeError("OLLAMA_API_KEY não configurada")

    client = Client(
        host="https://ollama.com",
        headers={"Authorization": "Bearer " + key},
    )
    response = client.chat(
        model=MODEL,
        messages=[{"role": "user", "content": mensagem}],
        stream=False,
    )
    return response["message"]["content"]


if __name__ == "__main__":
    print(chat("Responda apenas: Ollama conectado."))
