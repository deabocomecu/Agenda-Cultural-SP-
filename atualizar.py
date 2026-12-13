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
import time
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
    ("Sesc SP (música)", "https://www.sescsp.org.br/wp-json/wp/v1/atividades/filter?linguagem=musica", "show", "gosto", "json", ""),
    ("Sesc SP (exposições)", "https://www.sescsp.org.br/wp-json/wp/v1/atividades/filter?linguagem=artes-visuais", "exposicao", "todos", "json", ""),
    ("Sympla (festas e shows)", "https://www.sympla.com.br/eventos?cl=musica-e-balada", "show", "gosto", "links", r"/evento/"),
    ("Sympla (home)", "https://www.sympla.com.br/", "show", "gosto", "links", r"/evento/"),
    ("MASP", "https://masp.org.br/exposicoes", "exposicao", "todos", "links", r"masp\.org\.br/exposicoes/[^/?#]+/?$"),
    ("Pinacoteca", "https://pinacoteca.org.br/programacao/tipo/exposicoes/", "exposicao", "todos", "links", r"pinacoteca\.org\.br/programacao/exposicoes/[^/?#]+/?$"),
    ("MIS (exposições)", "https://mis-sp.org.br/exposicoes/", "exposicao", "todos", "links", r"mis-sp\.org\.br/exposicao/[^/?#]+/?$"),
    ("MIS (programação)", "https://mis-sp.org.br/agenda/", "show", "gosto", "links", r"mis-sp\.org\.br/evento/[^/?#]+/?$"),
    ("MAM", "https://mam.org.br/exposicoes/", "exposicao", "todos", "links", r"mam\.org\.br/exposic[^?#]*/[^/?#]+/?$"),
    ("Museu Afro Brasil", "https://museuafrobrasil.org.br/", "exposicao", "todos", "links", r"museuafrobrasil\.org\.br/[^?#]*exposi[^?#]*/[^/?#]+/?$"),
    ("Itaú Cultural", "https://www.itaucultural.org.br/agenda", "exposicao", "todos", "links", r"/secoes/agenda/"),
    ("Museu da Língua Portuguesa", "https://www.museudalinguaportuguesa.org.br/programacao/", "exposicao", "todos", "links", r"museudalinguaportuguesa\.org\.br/(?:programacao|exposicoes?)/[^/?#]+/?$"),
    ("Museu do Futebol (programação)", "https://museudofutebol.org.br/programacao/", "show", "gosto", "links", r"museudofutebol\.org\.br/evento/"),
    ("Museu do Ipiranga", "https://museudoipiranga.org.br/exposicoes/", "exposicao", "todos", "bloco", ""),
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


def baixar(url, tentativas=2):
    ultimo = None
    for i in range(tentativas):
        req = urllib.request.Request(url, headers={
            "User-Agent": UA,
            "Accept": "application/json,text/html;q=0.9,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9",
        })
        try:
            with urllib.request.urlopen(req, timeout=45) as r:
                corpo = r.read(4_000_000)
                tipo = r.headers.get("Content-Type", "")
                return r.status, tipo, corpo.decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            ultimo = e
            if e.code not in (429, 500, 502, 503, 504) or i == tentativas - 1:
                raise
        except Exception as e:  # noqa: BLE001
            ultimo = e
            if i == tentativas - 1:
                raise
        time.sleep(15)
    raise ultimo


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


MESES = {"jan": 1, "fev": 2, "mar": 3, "abr": 4, "mai": 5, "jun": 6,
         "jul": 7, "ago": 8, "set": 9, "out": 10, "nov": 11, "dez": 12}
_MON = "jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez"
_ANO = r"(?:\s*(?:de\s+)?(20\d{2}|2[5-9]|3[0-2])(?![\dh:]|\s*(?:de\s+)?(?:" + _MON + r")))?"
RE_DATA_ANY = re.compile(
    r"(?<!\d)(?P<d1>\d{1,2})\s*(?:a|e|-|–)\s*(?P<d2>\d{1,2})\s*(?:de\s+)?(?P<m0>" + _MON + r")[a-zç]*\.?" + _ANO.replace("(20", "(?P<y0>20", 1)
    + r"|(?<!\d)(?P<n>\d{1,2})/(?P<nm>\d{1,2})(?:/(?P<ny>20\d{2}|2[5-9]|3[0-2]))?(?![\d/])"
    + r"|(?<!\d)(?P<dd>\d{1,2})\.(?P<dm>\d{1,2})\.(?P<dy>20\d{2}|2[5-9]|3[0-2])(?!\d)"
    + r"|(?<!\d)(?P<p>\d{1,2})\.(?P<pm>\d{1,2})(?=\s*(?:dom|seg|ter|qua|qui|sex|s[aá]b)\b)"
    + r"|(?<!\d)(?P<t>\d{1,2})\s*(?:de\s+)?(?P<tm>" + _MON + r")[a-zç]*\.?" + _ANO.replace("(20", "(?P<ty>20", 1),
    re.I)


def _ano(y, mes, dia, ref=None):
    if y:
        y = int(y)
        y = y + 2000 if y < 100 else y
    else:
        y = (ref or HOJE).year
    try:
        d = datetime.date(y, mes, dia)
    except ValueError:
        return None
    return d


def datas_do_texto(txt):
    """Acha 'início' e 'fim' em textos como '09 OUT 26 25 JAN 27', '03/12/26 até 07/03/27',
    '6 a 10 fev 2027', '13 de dezembro'. Devolve (inicio, fim|None) ou None."""
    achadas = []
    for m in RE_DATA_ANY.finditer(txt):
        if m.group("d1"):
            mes = MESES[m.group("m0").lower()[:3]]
            ano = m.group("y0")
            d1 = _ano(ano, mes, int(m.group("d1")))
            d2 = _ano(ano, mes, int(m.group("d2")))
            if d1 and d2:
                achadas += [(d1, bool(ano)), (d2, bool(ano))]
        elif m.group("dd"):
            mes = int(m.group("dm"))
            if 1 <= mes <= 12:
                d = _ano(m.group("dy"), mes, int(m.group("dd")))
                if d:
                    achadas.append((d, True))
        elif m.group("p"):
            mes = int(m.group("pm"))
            if 1 <= mes <= 12:
                d = _ano(None, mes, int(m.group("p")))
                if d:
                    achadas.append((d, False))
        elif m.group("n"):
            mes = int(m.group("nm"))
            if 1 <= mes <= 12:
                d = _ano(m.group("ny"), mes, int(m.group("n")))
                if d:
                    achadas.append((d, bool(m.group("ny"))))
        else:
            mes = MESES[m.group("tm").lower()[:3]]
            d = _ano(m.group("ty"), mes, int(m.group("t")))
            if d:
                achadas.append((d, bool(m.group("ty"))))
        if len(achadas) >= 2:
            break
    if not achadas:
        return None
    ini, ini_ano = achadas[0]
    if not ini_ano and ini < HOJE - datetime.timedelta(days=90):
        ini = ini.replace(year=ini.year + 1)
    fim = None
    if len(achadas) > 1:
        fim, fim_ano = achadas[1]
        if not fim_ano and fim < ini:
            fim = fim.replace(year=fim.year + 1)
        if fim < ini:
            fim = None
    return ini, fim


RE_LISTAGEM = re.compile(r"/(?:em-cartaz|futuras|passadas|panoramas)/?$|exposicoes-passadas", re.I)
RE_EXCLUI = re.compile(r"confira a (?:agenda|programa)|evento finalizado|cancelad|oficinas? de |visitas? educativ|"
                       r"visita (?:acompanhada|mediada)|agendamento", re.I)


def titulo_da_pagina(texto):
    m = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]+)"', texto, re.I) or \
        re.search(r'<meta[^>]+content="([^"]+)"[^>]+property="og:title"', texto, re.I)
    candidatos = []
    if m:
        candidatos.append(limpar_html(m.group(1)))
    for h in re.findall(r"<h1[^>]*>(.*?)</h1>", texto, re.S | re.I):
        candidatos.append(limpar_html(h))
    m2 = re.search(r"<title[^>]*>(.*?)</title>", texto, re.S | re.I)
    if m2:
        candidatos.append(limpar_html(m2.group(1)))
    for t in candidatos:
        t = re.split(r"\s[|–—]\s|\s-\s", t)[0].strip()
        t = re.sub(r"^Exposi[çc][õoãa]e?s?:\s*", "", t)
        if len(t) > 5 and norm(t) not in ("masp", "mam", "mis", "exposicoes", "programacao", "agenda"):
            return t
    return ""


def texto_apos_h1(texto):
    corpo = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", texto, flags=re.S | re.I)
    i = re.search(r"<h1", corpo, re.I)
    corpo = corpo[i.start():] if i else corpo
    return limpar_html(corpo)[:900]


RE_PISTA_DATA = re.compile(r"\d{1,2}[./]\d{1,2}[./]\d{2,4}|\d{1,2}\s*(?:de\s+)?[a-zç]{3,9}\.?\s*(?:de\s+)?20\d{2}|20(?:26|27)", re.I)


def trechos_data(corpo, n=3):
    out = []
    for m in RE_PISTA_DATA.finditer(corpo):
        out.append("..." + corpo[max(0, m.start() - 80): m.end() + 60] + "...")
        if len(out) >= n:
            break
    return " || ".join(out) or "(nenhuma data no texto)"


def texto_corpo(texto):
    corpo = re.sub(r"<(script|style|nav|header|footer)[^>]*>.*?</\1>", " ", texto, flags=re.S | re.I)
    return limpar_html(corpo)


def coletar_links(url, padrao, listagem, maximo, tipo="show"):
    """Pega links da página-lista e abre cada um para ler título e datas."""
    host = urllib.parse.urlparse(url).netloc.replace("www.", "")
    rx = re.compile(padrao)
    candidatos, vistos = [], set()
    for h, t in re.findall(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', listagem, re.S | re.I):
        h = urllib.parse.urljoin(url, unescape(h)).split("?")[0] if "sympla" not in host else \
            urllib.parse.urljoin(url, unescape(h)).split("?")[0]
        if h in vistos or not rx.search(h) or host not in h.replace("www.", ""):
            continue
        vistos.add(h)
        candidatos.append((h, limpar_html(t)))
    achados, sem_data, erros = [], [], 0
    for link, texto_card in candidatos[:maximo]:
        if RE_EXCLUI.search(texto_card) or RE_LISTAGEM.search(link):
            continue
        time.sleep(1)
        try:
            _, _, pag = baixar(link, tentativas=1)
        except Exception:  # noqa: BLE001
            erros += 1
            continue
        # 1) dados estruturados (JSON-LD) da página do evento
        ev = None
        if "sympla" in host:  # só o Sympla tem JSON-LD de evento confiável
            for e in extrair(pag, "text/html", link):
                ev = e
                break
        if ev is None:
            titulo = titulo_da_pagina(pag)
            if not titulo:
                slug = link.rstrip("/").rsplit("/", 1)[-1].replace("-", " ")
                titulo = slug.capitalize()
            if RE_EXCLUI.search(titulo):
                continue
            d = datas_do_texto(texto_card) or datas_do_texto(texto_apos_h1(pag))
            if not d or (tipo == "exposicao" and not d[1]):
                corpo = texto_corpo(pag)
                alt = None
                for km in re.finditer(r"em cartaz|data\b|per[ií]odo", corpo, re.I):
                    alt = datas_do_texto(corpo[km.end(): km.end() + 160])
                    if alt and alt[1]:
                        break
                if not (alt and alt[1]):
                    alt = datas_do_texto(corpo[:6000])
                if alt and alt[1]:
                    d = alt
            if not d or (tipo == "exposicao" and not d[1]):
                sem_data.append((link, titulo + " :: " + trechos_data(limpar_html(re.sub(r"<(script|style)[^>]*>.*?</\\1>", " ", pag, flags=re.S | re.I)))))
                continue
            ini, fim = d
            if tipo == "exposicao" and fim and (fim - ini).days < 6:
                continue
            ref = fim or ini
            if ref < HOJE or ini > LIMITE:
                continue
            m = re.search(r"(\d{1,2})[h:](\d{2})?", texto_card)
            ev = {"titulo": titulo, "link": link, "data": ini, "fim": fim,
                  "hora": "", "desc": "", "local": "", "preco": ""}
        if RE_EXCLUI.search(ev["titulo"]):
            continue
        if "sympla" in host:
            if "sao paulo" not in norm(pag[:200000]) or not re.search(r"são paulo\s*[·\-,|•]\s*sp|sao paulo\s*[·\-,|•]\s*sp",
                                                                       pag[:200000], re.I):
                continue
        achados.append(ev)
    return achados, len(candidatos), sem_data, erros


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

    fontes = list(FONTES)
    for art in gosto:
        fontes.append(("Sympla busca: " + art, "https://www.sympla.com.br/eventos?s=" + urllib.parse.quote(art), "show", "gosto", "links", r"/evento/"))
    for nome, url, tipo, filtro, modo, padrao in fontes:
        linha = [f"## {nome}", f"URL: {url}"]
        achados = []
        try:
            status, tipo_http, texto = baixar(url)
            linha += [f"Status: {status}", f"Tipo: {tipo_http}", f"Tamanho: {len(texto)} caracteres"]
            if modo == "links":
                achados, ncand, sem_data, nerr = coletar_links(url, padrao, texto, 8 if nome.startswith("Sympla busca") else 25, tipo)
                linha.append(f"Links candidatos: {ncand} | páginas sem data: {len(sem_data)} | falhas ao abrir: {nerr} | eventos achados: {len(achados)}")
                for l, t in sem_data[:4]:
                    linha.append(f"  (sem data) {l} | {t[:300]}")
                if ncand == 0 and not nome.startswith("Sympla busca"):
                    linha.append(pistas(texto, url))
            elif modo == "bloco":
                achados = []
                corpo = texto_corpo(texto)
                for m in re.finditer(r"exposi[çc][ãa]o\s+\w+\s+(.{3,90}?)\s+(\d{2}/\d{2}/\d{4})\s*a\s*(\d{2}/\d{2}/\d{4})", corpo, re.I):
                    d = datas_do_texto(m.group(2) + " a " + m.group(3))
                    if d and d[1] and d[1] >= HOJE:
                        achados.append({"titulo": m.group(1).strip(), "link": url, "data": d[0], "fim": d[1],
                                        "hora": "", "desc": "", "local": "", "preco": ""})
                linha.append(f"Eventos achados no bloco de texto: {len(achados)}")
                if not achados:
                    linha.append(pistas(texto, url))
            else:
                achados = extrair(texto, tipo_http, url)
                linha.append(f"Eventos achados na página: {len(achados)}")
            if modo == "json":
                linha.append("Amostra:\n" + texto[:600])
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
