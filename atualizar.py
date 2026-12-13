#!/usr/bin/env python3
"""Robô da Agenda Cultural SP.

Roda todo dia no GitHub Actions. Visita algumas fontes, procura eventos, guarda
os que citam os seus artistas (shows) e as exposições (museus), e grava auto.js.
Usa só a biblioteca padrão do Python, não precisa instalar nada.
"""
import datetime
import hashlib
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from html import unescape

AGORA = datetime.datetime.utcnow() - datetime.timedelta(hours=3)  # horário de Brasília
HOJE = AGORA.date()
LIMITE = HOJE + datetime.timedelta(days=240)
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36")

# (nome, url, tipo, filtro)
#   tipo   = "show" ou "exposicao"
#   filtro = "gosto" (só eventos que citam os seus artistas) ou "todos" (até 40 mais próximos)
FONTES = [
    ("Sesc SP (música)", "https://www.sescsp.org.br/wp-json/wp/v1/atividades/filter?linguagem=musica", "show", "gosto"),
    ("Sesc SP (exposições)", "https://www.sescsp.org.br/wp-json/wp/v1/atividades/filter?linguagem=artes-visuais", "exposicao", "todos"),
    ("Sympla (shows)", "https://www.sympla.com.br/eventos/sao-paulo-sp/show-musica", "show", "gosto"),
    ("Sympla (busca)", "https://www.sympla.com.br/eventos?s=show&cl=1&c=sao-paulo", "show", "gosto"),
    ("Sympla (home)", "https://www.sympla.com.br/", "show", "gosto"),
    ("MASP", "https://masp.org.br/exposicoes", "exposicao", "todos"),
    ("Pinacoteca", "https://pinacoteca.org.br/programacao/", "exposicao", "todos"),
    ("MIS", "https://mis-sp.org.br/", "exposicao", "todos"),
    ("MAM", "https://mam.org.br/exposicoes/", "exposicao", "todos"),
    ("Museu Afro Brasil", "https://museuafrobrasil.org.br/programacao", "exposicao", "todos"),
    ("Itaú Cultural", "https://www.itaucultural.org.br/agenda", "exposicao", "todos"),
    ("Museu da Língua Portuguesa", "https://www.museudalinguaportuguesa.org.br/programacao/", "exposicao", "todos"),
    ("Museu do Futebol", "https://museudofutebol.org.br/", "exposicao", "todos"),
    ("Catavento", "https://cataventocultural.org.br/", "exposicao", "todos"),
    ("Museu do Ipiranga", "https://museudoipiranga.org.br/", "exposicao", "todos"),
]

MAX_POR_FONTE_TODOS = 40
MAX_TOTAL = 150

CHAVES_TITULO = ["name", "title", "titulo", "título", "nome", "post_title"]
CHAVES_LINK = ["url", "link", "permalink", "href"]
CHAVES_DESC = ["description", "descricao", "descrição", "excerpt", "resumo", "subtitle", "subtitulo"]
CHAVES_LOCAL = ["location", "local", "unidade", "venue", "place", "address"]
CHAVES_INICIO = ["startDate", "start_date", "start", "data_inicio", "dataInicio", "data_inicial",
                 "inicio", "início", "date_start", "dateStart", "data", "date", "datas", "dates",
                 "dataHora", "datetime"]
CHAVES_FIM = ["endDate", "end_date", "end", "data_fim", "dataFim", "data_final", "fim", "date_end", "dateEnd"]

RE_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?")
RE_BR = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})(?:\D{1,6}(\d{1,2})[:h](\d{2}))?")


def norm(s):
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def limpar_html(s):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", str(s)))).strip()


def baixar(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "application/json,text/html;q=0.9,*/*;q=0.8",
        "Accept-Language": "pt-BR,pt;q=0.9",
    })
    with urllib.request.urlopen(req, timeout=40) as r:
        corpo = r.read(4_000_000)
        tipo = r.headers.get("Content-Type", "")
        return r.status, tipo, corpo.decode("utf-8", errors="replace")


RE_DATA_TEXTO = re.compile(
    r"(\d{1,2}\s*(?:de\s+)?(?:jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)[a-zç]*\.?(?:\s+(?:de\s+)?\d{4})?"
    r"|\d{1,2}/\d{1,2}(?:/\d{2,4})?)", re.I)
RE_LINK_UTIL = re.compile(r"exposi|agenda|programa|calend|evento|mostra|cartaz|em-cartaz|atividade", re.I)


def pistas(texto, base):
    """Resumo curto de uma página, para eu ajustar o robô depois."""
    out = []
    m = re.search(r"<title[^>]*>(.*?)</title>", texto, re.S | re.I)
    out.append("Título da página: " + (limpar_html(m.group(1))[:100] if m else "?"))
    out.append("Blocos JSON-LD: %d | __NEXT_DATA__: %s | wp-json: %s" % (
        len(re.findall(r"application/ld\+json", texto)),
        "sim" if "__NEXT_DATA__" in texto else "não",
        "sim" if "wp-json" in texto else "não"))
    links, vistos = [], set()
    for h, t in re.findall(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', texto, re.S | re.I):
        h = urllib.parse.urljoin(base, unescape(h))
        if h in vistos or not RE_LINK_UTIL.search(h):
            continue
        vistos.add(h)
        links.append(f"  {h}  [{limpar_html(t)[:50]}]")
        if len(links) >= 12:
            break
    out.append("Links que parecem agenda/exposição:\n" + ("\n".join(links) or "  (nenhum)"))
    corpo = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", texto, flags=re.S | re.I)
    corpo = limpar_html(corpo)
    trechos = []
    for m in RE_DATA_TEXTO.finditer(corpo):
        trechos.append("  ..." + corpo[max(0, m.start() - 70): m.end() + 40] + "...")
        if len(trechos) >= 6:
            break
    out.append("Trechos com datas no texto:\n" + ("\n".join(trechos) or "  (nenhum)"))
    return "\n".join(out)


def parse_data(v):
    """Devolve (date, 'HH:MM' ou '') ou None."""
    if isinstance(v, str):
        m = RE_ISO.search(v)
        if m:
            try:
                d = datetime.date(int(m[1]), int(m[2]), int(m[3]))
            except ValueError:
                return None
            hora = ""
            if m[4] and not (m[4] == "00" and m[5] == "00"):
                hora = f"{m[4]}:{m[5]}"
            return d, hora
        m = RE_BR.search(v)
        if m:
            try:
                d = datetime.date(int(m[3]), int(m[2]), int(m[1]))
            except ValueError:
                return None
            hora = f"{int(m[4]):02d}:{m[5]}" if m[4] else ""
            return d, hora
        return None
    if isinstance(v, list):
        for x in v:
            r = parse_data(x)
            if r:
                return r
        return None
    if isinstance(v, dict):
        for x in v.values():
            r = parse_data(x)
            if r:
                return r
    return None


def achar_data(d, chaves):
    for k in chaves:
        if k in d:
            r = parse_data(d[k])
            if r:
                return r
    return None


def pegar_texto(d, chaves):
    for k in chaves:
        v = d.get(k)
        if isinstance(v, str) and v.strip():
            return limpar_html(v)
        if isinstance(v, dict):
            for kk in ("rendered", "name", "title", "text"):
                if isinstance(v.get(kk), str) and v[kk].strip():
                    return limpar_html(v[kk])
    return ""


def pegar_local(d):
    for k in CHAVES_LOCAL:
        v = d.get(k)
        if isinstance(v, str) and v.strip():
            return limpar_html(v)[:80]
        if isinstance(v, list) and v:
            v = v[0]
        if isinstance(v, dict):
            for kk in ("name", "title", "nome", "rendered"):
                if isinstance(v.get(kk), str) and v[kk].strip():
                    return limpar_html(v[kk])[:80]
    return ""


def pegar_preco(d):
    o = d.get("offers")
    if isinstance(o, list) and o:
        o = o[0]
    if isinstance(o, dict):
        p = o.get("price", o.get("lowPrice"))
        try:
            n = float(str(p).replace(",", "."))
            return "Gratuito" if n == 0 else f"A partir de R$ {n:.2f}".replace(".", ",")
        except (TypeError, ValueError):
            pass
    return ""


def como_evento(d, base):
    titulo = pegar_texto(d, CHAVES_TITULO)
    link = pegar_texto(d, CHAVES_LINK)
    if not titulo or not link or len(titulo) > 200:
        return None
    link = urllib.parse.urljoin(base, link)
    if not link.startswith("http"):
        return None
    ini = achar_data(d, CHAVES_INICIO)
    if not ini:
        return None
    data, hora = ini
    fim_t = achar_data(d, CHAVES_FIM)
    fim = fim_t[0] if fim_t else None
    if fim and fim < data:
        fim = None
    ref = fim or data
    if ref < HOJE or data > LIMITE:
        return None
    return {
        "titulo": titulo, "link": link, "data": data, "fim": fim, "hora": hora,
        "desc": pegar_texto(d, CHAVES_DESC), "local": pegar_local(d), "preco": pegar_preco(d),
    }


def caminhar(obj, base, saida, profundidade=0, contador=None):
    if contador is None:
        contador = [0]
    contador[0] += 1
    if profundidade > 14 or contador[0] > 300_000:
        return
    if isinstance(obj, dict):
        ev = como_evento(obj, base)
        if ev:
            saida.append(ev)
            return
        for v in obj.values():
            caminhar(v, base, saida, profundidade + 1, contador)
    elif isinstance(obj, list):
        for v in obj:
            caminhar(v, base, saida, profundidade + 1, contador)


def extrair(texto, tipo_http, base):
    """Acha eventos em JSON puro, JSON-LD ou __NEXT_DATA__ de páginas HTML."""
    saida = []
    blocos = []
    t = texto.lstrip()
    if "json" in tipo_http.lower() or t[:1] in "{[":
        try:
            blocos.append(json.loads(texto))
        except ValueError:
            pass
    if not blocos:
        padrao = re.compile(
            r'<script[^>]+(?:type="application/ld\+json"|id="__NEXT_DATA__")[^>]*>(.*?)</script>',
            re.S | re.I)
        for m in padrao.finditer(texto):
            try:
                blocos.append(json.loads(unescape(m.group(1)).strip()))
            except ValueError:
                continue
    for b in blocos:
        caminhar(b, base, saida)
    return saida


def ler_gosto():
    try:
        with open("dados.js", encoding="utf-8") as f:
            conteudo = f.read()
        bloco = re.search(r"gosto:\s*\[(.*?)\]", conteudo, re.S).group(1)
        return re.findall(r'"([^"]+)"', bloco)
    except Exception as e:  # noqa: BLE001
        print("Não consegui ler o gosto do dados.js:", e)
        return []


def casar(texto, gosto):
    t = " " + norm(texto) + " "
    achados = []
    for nome in gosto:
        n = norm(nome)
        if n and re.search(r"(?<![a-z0-9])" + re.escape(n) + r"(?![a-z0-9])", t):
            achados.append(nome)
    return achados


def main():
    gosto = ler_gosto()
    print(f"Artistas do gosto: {len(gosto)}")
    eventos, diag, vistos = [], [], set()

    for nome, url, tipo, filtro in FONTES:
        linha = [f"## {nome}", f"URL: {url}"]
        achados = []
        try:
            status, tipo_http, texto = baixar(url)
            linha += [f"Status: {status}", f"Tipo: {tipo_http}", f"Tamanho: {len(texto)} caracteres"]
            achados = extrair(texto, tipo_http, url)
            linha.append(f"Eventos achados na página: {len(achados)}")
            linha.append(pistas(texto, url) if "json" not in tipo_http.lower() else "Amostra JSON:\n" + texto[:600])
        except urllib.error.HTTPError as e:
            linha.append(f"Erro HTTP {e.code}")
        except Exception as e:  # noqa: BLE001
            linha.append(f"Erro: {type(e).__name__}: {e}")

        guardados = []
        for ev in achados:
            casados = casar(ev["titulo"] + " " + ev["desc"], gosto)
            if filtro == "gosto" and not casados:
                continue
            guardados.append((ev, casados))
        guardados.sort(key=lambda x: x[0]["data"])
        if filtro == "todos":
            guardados = guardados[:MAX_POR_FONTE_TODOS]

        novos = 0
        for ev, casados in guardados:
            chave = (norm(ev["titulo"]), ev["data"].isoformat())
            if chave in vistos:
                continue
            vistos.add(chave)
            novos += 1
            destaque = f"Achado automaticamente em {nome}."
            if casados:
                destaque += " Cita: " + ", ".join(casados) + "."
            item = {
                "id": "auto-" + hashlib.md5((ev["link"] + ev["data"].isoformat()).encode()).hexdigest()[:10],
                "titulo": ev["titulo"][:120],
                "artistas": casados,
                "data": ev["data"].isoformat(),
                "local": ev["local"] or nome,
                "bairro": "",
                "cat": tipo,
                "preco": ev["preco"],
                "destaque": destaque,
                "link": ev["link"],
                "fonte": nome,
                "auto": True,
            }
            if ev["fim"] and ev["fim"] != ev["data"]:
                item["fim"] = ev["fim"].isoformat()
            if ev["hora"]:
                item["hora"] = ev["hora"]
            eventos.append(item)
        linha.append(f"Guardados depois do filtro: {novos}")
        for ev, _ in guardados[:8]:
            linha.append(f"  - {ev['data']} | {ev['titulo'][:70]} | {ev['link']}")
        diag.append("\n".join(linha))
        print(f"{nome}: {len(achados)} na página, {novos} guardados")

    eventos.sort(key=lambda e: e["data"])
    eventos = eventos[:MAX_TOTAL]

    with open("diagnostico.txt", "w", encoding="utf-8") as f:
        f.write(f"Rodou em {AGORA:%d/%m/%Y %H:%M} (Brasília)\n\n" + "\n\n".join(diag) + "\n")

    if not eventos and os.path.exists("auto.js"):
        print("Nenhum evento novo achado. Mantendo o auto.js anterior.")
        return 0

    with open("auto.js", "w", encoding="utf-8") as f:
        f.write("// Gerado automaticamente por atualizar.py. Não edite à mão.\n")
        f.write("window.AUTO = " + json.dumps(
            {"atualizado": HOJE.isoformat(), "eventos": eventos}, ensure_ascii=False, indent=1) + ";\n")
    print(f"auto.js gravado com {len(eventos)} eventos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
