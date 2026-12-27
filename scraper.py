"""Extrai dados de um anuncio da OLX via Apify e fallback local."""
import os
import re
import json
import requests
from bs4 import BeautifulSoup

APIFY_TOKEN = os.environ.get("APIFY_TOKEN", "")
APIFY_ACTOR = os.environ.get("APIFY_ACTOR", "solidcode/olx-brazil-scraper")

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9",
}


class Anuncio:
    def __init__(self):
        self.titulo = ""
        self.preco = 0.0
        self.fotos = []
        self.vendedor = ""
        self.local = ""
        self.descricao = ""
        self.url = ""


def _listing_id(url: str) -> str:
    m = re.search(r"(\d{6,})\s*(?:\?.*)?$", url.strip().rstrip("/"))
    return m.group(1) if m else ""


def _slug(url: str) -> str:
    m = re.search(r"/([^/?#]+?)-\d+\s*(?:\?.*)?$", url.strip().rstrip("/"))
    if not m:
        return ""
    return m.group(1).replace("-", " ").strip()


def _item_para_anuncio(it: dict, url_original: str) -> Anuncio:
    a = Anuncio()
    a.url = it.get("url") or url_original
    a.titulo = (it.get("title") or "").strip()
    try:
        a.preco = float(it.get("price") or 0)
    except Exception:
        a.preco = 0.0
    fotos = it.get("photos") or it.get("images") or it.get("imageUrls") or []
    if isinstance(fotos, str):
        fotos = [fotos]
    if not fotos and it.get("thumbnailUrl"):
        fotos = [it["thumbnailUrl"]]
    if not fotos and it.get("image"):
        img = it["image"]
        fotos = [img] if isinstance(img, str) else list(img)
    a.fotos = [f for f in fotos if isinstance(f, str) and f.startswith("http")]
    seller = it.get("seller") or {}
    a.vendedor = seller.get("name") or ""
    a.local = it.get("locationDisplay") or f"{it.get('city', '')}, {it.get('state', '')}"
    a.descricao = it.get("description") or ""
    return a


def _rodar_actor(run_input: dict) -> list:
    from apify_client import ApifyClient
    client = ApifyClient(token=APIFY_TOKEN)
    run = client.actor(APIFY_ACTOR).call(run_input=run_input)
    return list(client.dataset(run.default_dataset_id).iterate_items())


def _buscar_no_apify(url: str) -> Anuncio:
    lid = _listing_id(url)
    slug = _slug(url)
    entradas = []
    if slug:
        entradas.append({
            "searchQueries": [slug],
            "maxResults": 5,
            "enrichDetails": True,
        })
    entradas.append({
        "searchUrls": [url],
        "maxResults": 1,
        "enrichDetails": True,
    })

    fallback = None
    erros = []
    for entrada in entradas:
        try:
            items = _rodar_actor(entrada)
        except Exception as e:
            erros.append(str(e))
            continue
        for it in items:
            if lid and str(it.get("listingId")) == lid:
                return _item_para_anuncio(it, url)
        if fallback is None and items:
            fallback = items[0]

    if fallback is not None:
        return _item_para_anuncio(fallback, url)
    detalhe = " | ".join(erros) if erros else "nenhum item retornado"
    raise RuntimeError(f"Apify sem anuncio: {detalhe}")


def scrape_apify(url: str) -> Anuncio:
    if not APIFY_TOKEN:
        raise RuntimeError("APIFY_TOKEN vazio - atualize nas variaveis do Render")
    anuncio = _buscar_no_apify(url)
    if not anuncio.fotos:
        try:
            local = scrape_local(url)
            if local.fotos:
                anuncio.fotos = local.fotos
        except Exception:
            pass
    return anuncio


def scrape_local(url: str) -> Anuncio:
    a = Anuncio()
    a.url = url
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "lxml")

    for sc in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(sc.string or sc.get_text())
        except (json.JSONDecodeError, TypeError):
            continue
        for it in (data if isinstance(data, list) else [data]):
            if not isinstance(it, dict):
                continue
            if it.get("@type") in ("Product", "Offer", "Vehicle", "http://schema.org/Product"):
                a.titulo = a.titulo or it.get("name", "")
                offers = it.get("offers") or {}
                if isinstance(offers, list):
                    offers = offers[0] if offers else {}
                if offers.get("price"):
                    a.preco = float(offers["price"])
                imgs = it.get("image") or []
                if isinstance(imgs, str):
                    imgs = [imgs]
                a.fotos.extend(imgs)

    og_titulo = soup.find("meta", property="og:title")
    if og_titulo and not a.titulo:
        a.titulo = og_titulo.get("content", "")
    if not a.titulo:
        h1 = soup.find("h1")
        if h1:
            a.titulo = h1.get_text(" ", strip=True)

    for prop in ("product:price:amount", "og:price:amount"):
        meta = soup.find("meta", property=prop)
        if meta and not a.preco:
            try:
                a.preco = float(meta.get("content", "0").replace(",", "."))
            except Exception:
                pass

    for prop in ("og:image", "twitter:image"):
        for meta in soup.find_all("meta", property=prop):
            src = meta.get("content", "")
            if src.startswith("http"):
                a.fotos.append(src)

    if not a.fotos:
        for img in soup.select("[class*='carousel'] img, [class*='gallery'] img"):
            src = img.get("src") or img.get("data-src")
            if src and src.startswith("http"):
                a.fotos.append(src)

    if not a.preco:
        m = re.search(r'"price"\s*:\s*"?(\d+(?:[.,]\d+)?)"?', r.text)
        if m:
            a.preco = float(m.group(1).replace(",", "."))

    a.fotos = list(dict.fromkeys(a.fotos))
    if not a.titulo:
        raise RuntimeError("OLX bloqueou a leitura local ou o anuncio nao tem titulo")
    return a


def scrape(url: str) -> Anuncio:
    if APIFY_TOKEN:
        try:
            return scrape_apify(url)
        except Exception as e:
            print(f"[scraper] Apify falhou ({e}), tentando local...")
    return scrape_local(url)


def scrape_manual(url: str) -> Anuncio:
    a = Anuncio()
    a.url = url
    return a
