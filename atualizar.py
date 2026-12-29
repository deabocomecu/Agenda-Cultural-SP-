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
PADRAO_SHOW = r"/(?:evento|eventos|show|shows|agenda|programacao|espetaculo|espetaculos|ingressos)/[^/?#]+/?$"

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
    ("Nubank Parque (antigo Allianz)", "https://allianzparque.com.br/", "show", "gosto", "bloco_shows", ""),
    ("Casa Natura Musical", "https://www.casanaturamusical.com.br/", "show", "gosto", "links", PADRAO_SHOW),
    ("Audio", "https://www.audiosp.com.br/", "show", "gosto", "bloco_shows", ""),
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
    url = urllib.parse.quote(url, safe=":/?&=%#@+,;~!*()'[]$")  # endereços com acento (ç, ã) quebravam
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


EXIGE_EVENTO = False
USO_DATAS = {}


def como_evento(d, base):
    if EXIGE_EVENTO and "event" not in str(d.get("@type", "")).lower():
        return None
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


# ---------------------------------------------------------------------------
# LEITOR DE DATAS: aceita todos os formatos que já vimos nos sites e alguns outros.
# Para ensinar um formato novo, é só acrescentar uma linha em TESTES_DATA (no fim do
# bloco) e, se falhar, ajustar as expressões abaixo. O diagnóstico roda esses testes
# em toda execução e mostra o resultado no começo do diagnostico.txt.
# ---------------------------------------------------------------------------
MES3 = {"jan": 1, "fev": 2, "feb": 2, "mar": 3, "abr": 4, "apr": 4, "mai": 5, "may": 5,
        "jun": 6, "jul": 7, "ago": 8, "aug": 8, "set": 9, "sep": 9, "out": 10, "oct": 10,
        "nov": 11, "dez": 12, "dec": 12}
_NOMES = ("janeiro|fevereiro|marco|março|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro|"
          "january|february|march|april|june|july|august|september|october|november|december|"
          "jan|fev|feb|mar|abr|apr|mai|may|jun|jul|ago|aug|set|sep|out|oct|nov|dez|dec")
_M = r"(?:" + _NOMES + r")"
_Y4 = r"20\d{2}"
_Y2 = r"(?:2[5-9]|3[0-2])"
_NA_FRENTE_MES = r"(?!\s*(?:de\s+)?" + _M + r"\b)"
_ANO_OPC = r"(?:\s*(?:de\s+)?(?:" + _Y4 + r"|" + _Y2 + r"(?![\dh:])" + _NA_FRENTE_MES + r"))?"
_LIGA = r"(?:a|à|ao|e|-|–|—|,)"

RE_DATA_ANY = re.compile(
    r"(?<![\d.])(?P<i_y>" + _Y4 + r")-(?P<i_m>\d{2})-(?P<i_d>\d{2})(?!\d)"                                      # 2026-12-13
    r"|(?<![\d.])(?P<f_d>\d{1,2})[/.](?P<f_m>\d{1,2})[/.](?P<f_y>" + _Y4 + r"|" + _Y2 + r")(?![\d/.]\d)"       # 27.11.2026  13/12/26
    r"|(?<!\d)(?P<s_d1>\d{1,2})\s*" + _LIGA + r"\s*(?P<s_d2>\d{1,2})\s*(?:de\s+)?(?P<s_m>" + _M + r")\b\.?"
        r"(?:\s*(?:de\s+)?(?P<s_y>" + _Y4 + r"|" + _Y2 + r"(?![\dh:])" + _NA_FRENTE_MES + r"))?"                # 6 a 10 fev 2027
    r"|(?<!\d)(?P<n_d1>\d{1,2})\s*" + _LIGA + r"\s*(?P<n_d2>\d{1,2})/(?P<n_m>\d{1,2})(?:/(?P<n_y>" + _Y4 + r"|" + _Y2 + r"))?(?![\d/])"  # 12 e 13/12
    r"|(?P<e_m>" + _M + r")\b\.?\s+(?P<e_d>\d{1,2})(?:st|nd|rd|th)?,?\s+(?P<e_y>" + _Y4 + r")"               # December 12, 2026
    r"|(?<!\d)(?P<t_d>\d{1,2})º?\s*(?:de\s+)?(?P<t_m>" + _M + r")\b\.?"
        r"(?:\s*(?:de\s+)?(?P<t_y>" + _Y4 + r"|" + _Y2 + r"(?![\dh:])" + _NA_FRENTE_MES + r"))?"                # 13 dez 26 / 13 de dezembro
    r"|(?<![\d.])(?P<k_d>\d{1,2})/(?P<k_m>\d{1,2})(?:/(?P<k_y>" + _Y4 + r"|" + _Y2 + r"))?(?![\d/])"          # 13/12
    r"|(?<![\d.])(?P<p_d>\d{1,2})\.(?P<p_m>\d{1,2})(?=\s*\|?\s*(?:dom(?:ingo)?|segunda|seg|ter[çc]a|ter|quarta|qua|quinta|qui|sexta|sex|s[aá]bado|s[aá]b)\b)",             # 13.12 DOM
    re.I)
RE_GAP_FIM = re.compile(r"[\s|/,:.]*(?:a|à|ao|até|ate|e|to|through|término|termino|fim|final|–|—|-|\|)?[\s|/,:.]*", re.I)
RE_ANTES_ATE = re.compile(r"(?:até|ate|through|until)\s*(?:o\s+dia\s+|dia\s+)?$", re.I)


def _mk(y, mes, dia):
    try:
        y = int(y)
        y = y + 2000 if y < 100 else y
        if not 2024 <= y <= 2032:
            return None
        return datetime.date(y, int(mes), int(dia))
    except (TypeError, ValueError):
        return None


def _mes(txt):
    return MES3.get(txt.lower()[:3])


def _tokens(txt):
    """Lista de (inicio, fim_ou_None, tem_ano, posicao_ini, posicao_fim, mes_dia_ini, mes_dia_fim)."""
    itens = []
    for m in RE_DATA_ANY.finditer(txt):
        g = m.groupdict()
        ano = None
        if g["i_y"]:
            d = _mk(g["i_y"], g["i_m"], g["i_d"])
            itens.append(("1", d, None, True, m, None, None))
            continue
        if g["f_d"]:
            ano = g["f_y"]
            d = _mk(ano, g["f_m"], g["f_d"])
            itens.append(("1", d, None, True, m, None, None))
            continue
        if g["s_d1"]:
            mes, ano = _mes(g["s_m"]), g["s_y"]
            d1, d2 = int(g["s_d1"]), int(g["s_d2"])
            if mes and d1 < d2:
                itens.append(("2", None, None, bool(ano), m, (mes, d1), (mes, d2), ano))
            continue
        if g["n_d1"]:
            mes, ano = int(g["n_m"]), g["n_y"]
            d1, d2 = int(g["n_d1"]), int(g["n_d2"])
            if 1 <= mes <= 12 and d1 < d2:
                itens.append(("2", None, None, bool(ano), m, (mes, d1), (mes, d2), ano))
            continue
        if g["e_m"]:
            mes = _mes(g["e_m"])
            d = _mk(g["e_y"], mes, g["e_d"]) if mes else None
            itens.append(("1", d, None, True, m, None, None))
            continue
        if g["t_d"]:
            mes, ano = _mes(g["t_m"]), g["t_y"]
            if mes:
                itens.append(("m", None, None, bool(ano), m, (mes, int(g["t_d"])), None, ano))
            continue
        if g["k_d"]:
            mes, ano = int(g["k_m"]), g["k_y"]
            if 1 <= mes <= 12:
                itens.append(("m", None, None, bool(ano), m, (mes, int(g["k_d"])), None, ano))
            continue
        if g["p_d"]:
            mes = int(g["p_m"])
            if 1 <= mes <= 12:
                itens.append(("m", None, None, False, m, (mes, int(g["p_d"])), None, None))
    return itens


def datas_do_texto(txt, hoje=None):
    """Devolve (inicio, fim|None) a partir de um texto, ou None."""
    hoje = hoje or HOJE
    itens = _tokens(txt)
    if not itens:
        return None

    def resolver(it, ano_ref=None):
        """Transforma o item em (data1, data2|None, tem_ano)."""
        tipo = it[0]
        if tipo == "1":
            return (it[1], None, True) if it[1] else None
        _, _, _, tem_ano, _, md1, md2, ano = it
        def faz(md):
            if ano:
                return _mk(ano, md[0], md[1])
            y = ano_ref if ano_ref else hoje.year
            d = _mk(y, md[0], md[1])
            if d and not ano_ref and d < hoje - datetime.timedelta(days=90):
                d = _mk(y + 1, md[0], md[1])
            return d
        d1 = faz(md1)
        d2 = faz(md2) if md2 else None
        if d1 is None:
            return None
        if d2 and d2 < d1:
            d2 = _mk(d1.year + 1, md2[0], md2[1]) if not ano else None
        return d1, d2, bool(ano)

    a = itens[0]
    # data de 'fim' só ("até 7 de março")
    antes = txt[max(0, a[4].start() - 25): a[4].start()]
    if RE_ANTES_ATE.search(antes) and (len(itens) == 1 or itens[1][4].start() - a[4].end() > 20):
        r = resolver(a)
        if r:
            d = r[1] or r[0]
            return (hoje, d) if d >= hoje else (d, None)

    # se o 1º item é um ano-faltante e o 2º tem ano, usa o ano do 2º como referência
    b = itens[1] if len(itens) > 1 else None
    ra = resolver(a)
    if ra is None:
        return None
    ini, fim, tem_ano = ra
    if fim:
        return ini, fim
    if b is not None:
        gap = txt[a[4].end(): b[4].start()]
        if len(gap) <= 22 and RE_GAP_FIM.fullmatch(gap):
            if not tem_ano and b[0] != "1" and b[3]:
                ref = _mk(b[7], b[5][0], b[5][1])
                if ref:
                    ra2 = resolver(a, ano_ref=ref.year)
                    if ra2 and ra2[0] > ref:
                        ra2 = resolver(a, ano_ref=ref.year - 1)
                    if ra2:
                        ini = ra2[0]
            rb = resolver(b, ano_ref=ini.year)
            if rb:
                f = rb[0]
                if f < ini and not rb[2]:
                    f = _mk(ini.year + 1, b[5][0], b[5][1]) if b[0] != "1" else None
                if f and f >= ini:
                    return ini, f
    return ini, None


def hora_do_texto(txt):
    m = re.search(r"(?<![\d.])([01]?\d|2[0-3])\s*(?:h|:)\s*([0-5]\d)?(?![\d])", txt, re.I)
    if not m:
        return ""
    return f"{int(m.group(1)):02d}:{m.group(2) or '00'}"


# (texto, início esperado, fim esperado) com hoje = 13/12/2026
TESTES_DATA = [
    ("09 OUT 26 25 JAN 27 MARÍLIA MENDONÇA", "2026-10-09", "2027-01-25"),
    ("11 JAN 03 FEV 19h Enquadramento", "2027-01-11", "2027-02-03"),
    ("03/12/26 até 07/03/27 Com 27 obras", "2026-12-03", "2027-03-07"),
    ("22 a 23 mai 2027 Curitiba", "2027-05-22", "2027-05-23"),
    ("6 a 10 fev 2027", "2027-02-06", "2027-02-10"),
    ("13 de dezembro / 11:00 - 12:30", "2026-12-13", None),
    ("Dom, 17 jan 2027 · 16h Salvador", "2027-01-17", None),
    ("13.12 DOM 10H", "2026-12-13", None),
    ("Vanessa Moreno Visita Djavan 13.12 | domingo ingressos sobre o evento", "2026-12-13", None),
    ("Confraria do Pasmado 23.01 | sábado ingressos", "2027-01-23", None),
    ("27.11.2026 — 4.4.2027 COMPRAR INGRESSOS", "2026-11-27", "2027-04-04"),
    ("De 13.08.2026 a 05.03.2027 Funcionamento", "2026-08-13", "2027-03-05"),
    ("início | 28 nov 26 término | 18 abr 27 Data", "2026-11-28", "2027-04-18"),
    ("Em cartaz: de 5 de setembro de 2026 até 7 de março de 2027", "2026-09-05", "2027-03-07"),
    ("07/07/2026 a 31/01/2027 Terça a domingo", "2026-07-07", "2027-01-31"),
    ("de 15 de julho a 10 de agosto de 2027", "2027-07-15", "2027-08-10"),
    ("de 20 de dezembro a 10 de janeiro", "2026-12-20", "2027-01-10"),
    ("até 7 de março de 2027", "2026-12-13", "2027-03-07"),
    ("Em cartaz até 31/01", "2026-12-13", "2027-01-31"),
    ("2027-03-19T20:00:00-03:00", "2027-03-19", None),
    ("December 12, 2026", "2026-12-12", None),
    ("nos dias 12 e 13/12", "2026-12-12", "2026-12-13"),
    ("19 a 21 de março de 2027", "2027-03-19", "2027-03-21"),
    ("Sex 29/01 · 21h", "2027-01-29", None),
    ("sábado, 30 de janeiro de 2027", "2027-01-30", None),
    ("1º de maio de 2027", "2027-05-01", None),
    ("A partir de 20/11/2026 Abertura", "2026-11-20", None),
    ("19 Dezembro 2026 Sábado Chico Chico", "2026-12-19", None),
    ("sem nada de data aqui, só a versão 1.5 e 10 marcas", None, None),
]


def rodar_testes_data():
    """Roda TESTES_DATA com hoje = 13/12/2026. Devolve (acertos, total, falhas)."""
    ref = datetime.date(2026, 12, 13)
    falhas, ok = [], 0
    for txt, ei, ef in TESTES_DATA:
        r = datas_do_texto(txt, hoje=ref)
        got = (r[0].isoformat() if r else None, r[1].isoformat() if r and r[1] else None)
        if got == (ei, ef):
            ok += 1
        else:
            falhas.append(f"  FALHOU: {txt!r} -> {got}, esperado {(ei, ef)}")
    return ok, len(TESTES_DATA), falhas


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
        t = re.sub(r"\s*(?:Ir|Pular) para o conte[úu]do.*$", "", t, flags=re.I).strip()
        if len(t) >= 3 and norm(t) not in ("masp", "mam", "mis", "exposicoes", "programacao", "agenda"):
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


def achar_datas_pagina(texto_card, pag, tipo, link):
    """Procura as datas de uma página de evento/exposição, do jeito mais confiável ao menos.
    Devolve ((inicio, fim|None), como_achou) ou (None, '')."""
    global EXIGE_EVENTO
    parcial = [None]

    def bom(d, como=""):
        if not d:
            return False
        if tipo == "exposicao" and not d[1]:
            return False
        if d[1] and d[0] == HOJE and d[1] > HOJE:  # só achou "até dd/mm": tenta algo melhor antes
            if parcial[0] is None:
                parcial[0] = (d, como + "(só fim)")
            return False
        return True
    h1 = texto_apos_h1(pag)
    d = datas_do_texto(texto_card)
    if bom(d, "card"):
        return d, "card"
    d = datas_do_texto(h1)
    if bom(d, "h1"):
        return d, "h1"
    i = re.search(r"<h1", pag, re.I)
    trecho = pag[i.start(): i.start() + 8000] if i else pag[:8000]
    tempos = re.findall(r'<time[^>]+datetime="([^"]+)"', trecho, re.I)
    if tempos:
        a = parse_data(tempos[0])
        b = parse_data(tempos[1]) if len(tempos) > 1 else None
        if a:
            d = (a[0], b[0] if b and b[0] >= a[0] else None)
            if bom(d, "time"):
                return d, "time"
    EXIGE_EVENTO = True
    try:
        evs = extrair(pag, "text/html", link)
    finally:
        EXIGE_EVENTO = False
    for e in evs:
        d = (e["data"], e["fim"])
        if bom(d, "json-ld"):
            return d, "json-ld"
    corpo = texto_corpo(pag)
    for km in re.finditer(r"em cartaz|data\b|per[ií]odo|quando", corpo, re.I):
        d = datas_do_texto(corpo[km.end(): km.end() + 180])
        if bom(d, "palavra-chave"):
            return d, "palavra-chave"
    d = datas_do_texto(corpo[:6000])
    if bom(d, "corpo"):
        return d, "corpo"
    if parcial[0]:
        return parcial[0]
    if tipo == "exposicao":  # "A partir de 20/11/2026": exposição em curso, sem data de fim
        for km in re.finditer(r"a partir d[eo](?:\s+dia)?|abertura:?\s*(?:dia)?", corpo, re.I):
            d = datas_do_texto(corpo[km.end(): km.end() + 40])
            if d and d[0] >= HOJE - datetime.timedelta(days=120):
                return (d[0], None), "a-partir-de"
    return None, ""


def titulo_por_slug(pag, link):
    """Quando a página não tem título útil, acha no texto o nome que bate com o endereço
    (mantém acentos; ignora 'o', 'de', 'e'... e hífens)."""
    lig = {"o", "a", "os", "as", "de", "da", "do", "das", "dos", "e", "em", "no", "na", "um", "uma"}
    slug = [norm(w) for w in link.rstrip("/").rsplit("/", 1)[-1].split("-") if w]
    sw = [w for w in slug if w not in lig]
    corpo = texto_corpo(pag)
    toks = corpo.split()
    subs = []  # (subtoken normalizado, índice do token original)
    for i, t in enumerate(toks):
        for p in re.split(r"[-–—/]", t):
            p = norm(p)
            if p and p not in lig:
                subs.append((p, i))
    n = len(sw)
    for k in range(len(subs) - n + 1):
        if n and [x[0] for x in subs[k:k + n]] == sw:
            i0, fim = subs[k][1], subs[k + n - 1][1] + 1
            while fim < len(toks) and fim - i0 < 14 and not re.search(r"\d", toks[fim]) \
                    and toks[fim].upper() not in ("COMPRAR", "COMPARTILHE", "INGRESSOS"):
                fim += 1
            t = " ".join(toks[i0:fim]).strip(" :–—-")
            return t.title() if t.isupper() else t
    return " ".join(link.rstrip("/").rsplit("/", 1)[-1].split("-")).capitalize()


def imagem_da_pagina(pag, base):
    """Imagem de divulgação da página (a mesma que aparece quando se compartilha o link)."""
    for rx in (r'<meta[^>]+property=["\']og:image(?::secure_url)?["\'][^>]+content=["\']([^"\']+)',
               r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image',
               r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)'):
        m = re.search(rx, pag[:200000], re.I)
        if m:
            u = urllib.parse.urljoin(base, unescape(m.group(1)).strip())
            if u.startswith("http") and not re.search(r"\.svg(\?|$)|logo", u, re.I):
                return u[:400]
    return ""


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
                titulo = titulo_por_slug(pag, link)
            if RE_EXCLUI.search(titulo):
                continue
            d, como = achar_datas_pagina(texto_card, pag, tipo, link)
            if not d:
                sem_data.append((link, titulo + " :: DEPOIS DO TÍTULO: " + texto_apos_h1(pag)[:260] + " || DATAS NO TEXTO: " + trechos_data(limpar_html(re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", pag, flags=re.S | re.I)))))
                continue
            USO_DATAS[como] = USO_DATAS.get(como, 0) + 1
            if como == "a-partir-de":
                d = (d[0], None)
            ini, fim = d
            if tipo == "exposicao" and fim and (fim - ini).days < 6:
                continue
            ref = fim or ini
            if ref < HOJE or ini > LIMITE:
                continue
            ev = {"titulo": titulo, "link": link, "data": ini, "fim": fim,
                  "hora": hora_do_texto(texto_card) if tipo == "show" else "", "desc": "", "local": "", "preco": ""}
        if RE_EXCLUI.search(ev["titulo"]):
            continue
        if "sympla" in host:
            if "sao paulo" not in norm(pag[:200000]) or not re.search(r"são paulo\s*[·\-,|•]\s*sp|sao paulo\s*[·\-,|•]\s*sp",
                                                                       pag[:200000], re.I):
                continue
        ev["img"] = imagem_da_pagina(pag, link)
        achados.append(ev)
    return achados, len(candidatos), sem_data, erros


RE_BLOCO_SHOW = re.compile(
    r"(?<!\d)(\d{1,2})\s+(janeiro|fevereiro|mar[çc]o|abril|maio|junho|julho|agosto|setembro|outubro|novembro|dezembro)"
    r"(?:\s+(?:de\s+)?(20\d{2}))?\s+(domingo|segunda(?:-feira)?|ter[çc]a(?:-feira)?|quarta(?:-feira)?|quinta(?:-feira)?|sexta(?:-feira)?|s[áa]bado)\b",
    re.I)


RE_SHOW_CURTO = re.compile(r"\bSHOW\s+(\d{1,2})\s+(Jan|Fev|Mar|Abr|Mai|Jun|Jul|Ago|Set|Out|Nov|Dez)(?:\s*&\s*\d{1,2}\s+(?:Jan|Fev|Mar|Abr|Mai|Jun|Jul|Ago|Set|Out|Nov|Dez))?\s+", re.I)


def shows_curtos(corpo, url):
    """Agendas escritas assim: 'SHOW 17 Dez SLAYER ... SHOW 19 Dez LIONEL RICHIE ...' (Nubank Parque)."""
    achados = []
    ms = list(RE_SHOW_CURTO.finditer(corpo))
    for i, m in enumerate(ms):
        fim_txt = ms[i + 1].start() if i + 1 < len(ms) else m.end() + 60
        titulo = corpo[m.end(): min(fim_txt, m.end() + 80)]
        titulo = re.split(r"\s(?:Ver agenda|Ver todos|Ingressos?|Comprar|Saiba|Confira|Conhe[çc]a|Fale|Siga|Mais atra[çc][õo]es|Aberto|Esgotado|Encerrado)\b|--|<!", titulo)[0].strip(" -–—|:")
        if len(titulo) < 3:
            continue
        d = datas_do_texto(f"{m.group(1)} {m.group(2)}")
        if not d or d[0] < HOJE or d[0] > LIMITE:
            continue
        achados.append({"titulo": titulo, "link": url, "data": d[0], "fim": None,
                        "hora": "", "desc": "", "local": "Nubank Parque", "preco": ""})
    return achados


def shows_em_bloco(corpo, url):
    """Agendas escritas assim: '19 Dezembro Sábado Chico Chico 31 Dezembro Quinta Réveillon...'."""
    achados = []
    ms = list(RE_BLOCO_SHOW.finditer(corpo))
    for i, m in enumerate(ms):
        fim_txt = ms[i + 1].start() if i + 1 < len(ms) else m.end() + 70
        titulo = corpo[m.end(): min(fim_txt, m.end() + 70)]
        titulo = re.split(r"\s(?:Programa[çc][ãa]o|Ingressos?|Comprar|Saiba|Eventos?|Mais|Fale|Siga|Ver todos|Confira)\b|--|<!", titulo)[0].strip(" -–—|:")
        if len(titulo) < 3:
            continue
        d = datas_do_texto(f"{m.group(1)} {m.group(2)} {m.group(3) or ''}")
        if not d or d[0] < HOJE or d[0] > LIMITE:
            continue
        achados.append({"titulo": titulo, "link": url, "data": d[0], "fim": None,
                        "hora": "", "desc": "", "local": "", "preco": ""})
    return achados


# Drill, trap e bailes: nomes confirmados em páginas reais (Metrópoles, Shotgun, Sympla, Last.fm).
GOSTO_DRILL = ["Vandal", "Leall", "L7NNON", "Papatinho", "Nice Flaco",
               "Orochi", "Cabelinho", "MC Poze do Rodo", "Bielzin", "PL Quest",
               "Kira2k", "Ryzen", "Younggus",
               "Rameme", "Ramemes", "Delcu", "Christopher Luz", "Vita Trindade", "Katy da Voz", "Mahina Starlight", "Rafa Duartt",
               # do seu Spotify (artistas seguidos, playlists TRAP BR / Funk e mais ouvidos)
               "MC Igu", "Recayd Mob", "Yung Buda", "Dfideliz", "Akira Presidente", "Lil Whind", "Matuê", "MC Ryan SP", "MC Hariel",
               "Mu540", "DJ Dayeh", "Mac Júlia", "Heavy Baile", "Brasil Grime Show", "Gloria Groove", "Pabllo Vittar", "Lia Clark", "Tropkillaz",
               "Rincon Sapiência", "Emicida", "Criolo", "Baco Exu do Blues", "Mano Brown", "Facção Central", "RZO", "Black Alien", "Drik Barbosa", "Tassia Reis", "Rico Dalasam",
               "Travis Scott", "A$AP Rocky", "Don Toliver", "Baby Keem", "Megan Thee Stallion", "Ice Spice", "Playboi Carti", "Masego", "Erykah Badu", "Doechii", "Gorillaz",
               "Baile do Gato", "Kat Klub", "Sadbaile", "Baile do Ramemes", "Club da DZ7"]


GOSTO_SPOTIFY = [
    # rock e metal
    "Blind Guardian", "Black Label Society", "Sepultura", "Slayer", "Pantera", "Metallica", "Megadeth", "Rammstein", "Avenged Sevenfold", "Alice In Chains",
    "Deftones", "Rage Against The Machine", "Audioslave", "Nervosa", "Zakk Wylde", "Danko Jones", "Wolfmother", "Eagles Of Death Metal", "Mudvayne", "Turisas", "Wardruna", "Massacration", "Kiko Loureiro",
    # punk e rock nacional
    "Ratos De Porão", "Raimundos", "Garotos Podres", "Dead Kennedys", "Misfits", "Refused", "Scalene", "Far From Alaska", "Cachorro Grande", "Titãs", "Los Hermanos", "Maglore", "Boogarins", "Vespas Mandarinas", "Vivendo do Ócio", "Nando Reis", "Angine de Poitrine",
    # rock e indie gringo
    "Arctic Monkeys", "Kings of Leon", "The Black Keys", "Jack White", "The Dead Weather", "The Last Shadow Puppets", "Interpol", "Kaiser Chiefs", "The Libertines", "Arcade Fire", "The Subways", "The Vaccines", "Franz Ferdinand", "Florence + The Machine", "The Black Crowes", "Nick Cave & The Bad Seeds", "Gorillaz", "Tenacious D", "Eddie Vedder", "Josh Homme", "Jimmy Page", "Bauhaus", "Bob Dylan", "Eric Clapton",
    # samba, MPB e brasileira
    "Caetano Veloso", "Gilberto Gil", "Chico Buarque", "Seu Jorge", "Maria Rita", "Jorge Ben Jor", "Diogo Nogueira", "Martinho Da Vila", "Liniker", "Mart'nália", "Zeca Baleiro", "Tom Zé", "Marcelo Jeneci", "Moreno Veloso", "Zeca Veloso", "Arlindo Cruz", "Péricles", "Alcione", "Ney Matogrosso", "Hermeto Pascoal", "BaianaSystem", "Nação Zumbi", "Leci Brandão", "Clarice Falcão", "Duda Beat", "Os Mutantes", "Novos Baianos", "João Gomes", "Xand Avião", "Leandro & Leonardo", "Roupa Nova", "Matuto S.A.", "Kyan",
    # rap, r&b e pop gringo
    "Beyoncé", "Bad Bunny", "SZA", "Kali Uchis", "Doja Cat", "Bruno Mars", "Justin Timberlake", "Snoop Dogg", "50 Cent", "JAŸ-Z", "Cardi B", "21 Savage", "J. Cole", "Wu-Tang Clan", "Beastie Boys", "Cypress Hill", "Run The Jewels", "Ice Cube", "Thundercat", "Leon Thomas", "Metro Boomin", "Denzel Curry", "Joey Bada$$", "A$AP Ferg", "Skrillex", "Adele",
]


FESTAS_ORGANIZADOR = {"Kat Klub", "Baile do Gato", "Sadbaile", "Baile do Ramemes"}
RE_TRIBUTO = re.compile(r"especial|tributo|cover|anthems|\bnight\b|noite|\bpor\b|cogumelindie|\bvs\.?\b|\bsó\b", re.I)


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


# ---------------------------------------------------------------------------
# NOTÍCIAS (Google Notícias, RSS). Para criar um tema novo, acrescente uma linha.
# O Google Notícias só entrega manchete, jornal e data; o resumo aparece quando o RSS traz um.
# ---------------------------------------------------------------------------
NOTICIAS_TEMAS = [
    ("exposicoes", "Exposições", 'exposição "São Paulo" (MASP OR Pinacoteca OR MAM OR MIS OR "Itaú Cultural" OR Sesc OR Bienal)'),
    ("cinema", "Cinema", 'cinema (estreia OR estreias OR "festival de cinema" OR "Mostra Internacional de Cinema" OR "Cinemateca")'),
    ("shows", "Shows", 'show "São Paulo" (turnê OR "festival" OR ingressos OR "venda de ingressos")'),
    ("teatro", "Teatro", 'teatro "São Paulo" (peça OR estreia OR temporada)'),
    ("popular", "Imprensa popular", 'cultura (site:brasildefato.com.br OR site:vermelho.org.br OR site:mst.org.br OR site:averdade.org.br OR site:jacobin.com.br OR site:opoderpopular.org.br OR site:opiniaosocialista.com.br OR site:anovademocracia.com.br)'),
    ("popular", "Imprensa popular (geral)", '(site:brasildefato.com.br OR site:mst.org.br OR site:averdade.org.br OR site:opoderpopular.org.br OR site:opiniaosocialista.com.br OR site:anovademocracia.com.br OR site:vermelho.org.br OR site:jacobin.com.br) "São Paulo"'),
    ("comer", "Restaurantes (crítica)", 'restaurante "São Paulo" (crítica OR "onde comer" OR inaugura OR "novo restaurante" OR "melhores") (africano OR africana OR vegano OR vegana OR brasileira OR amazônica OR nordestina OR "comida de rua" OR japonesa)'),
    ("comer", "Restaurantes (jornais especializados)", '(site:guia.folha.uol.com.br OR site:vejasp.abril.com.br OR site:paladar.estadao.com.br OR site:timeout.com OR site:guide.michelin.com OR site:revistamenu.com.br OR site:vogue.globo.com) restaurante "São Paulo"'),
    ("comer", "Restaurantes (Michelin)", '"estrela Michelin" restaurante "São Paulo"'),
    ("comer", "Restaurantes (cozinhas do mundo)", 'restaurante "São Paulo" (japonês OR japonesa OR coreano OR coreana OR árabe OR libanês OR italiano OR italiana) (melhores OR novo OR inaugura OR "onde comer")'),
    ("comer", "Pizzarias e hamburguerias", '(pizzaria OR pizzarias OR hamburgueria OR hambúrguer) "São Paulo" (melhores OR ranking OR inaugura OR nova OR "onde comer")'),
    ("comer", "Restaurantes em alta", 'restaurante "São Paulo" (peruano OR peruana OR tailandês OR tailandesa OR mexicano OR mexicana OR nordestino OR mineiro OR "em alta" OR "bombando" OR "fila")'),
    ("editais", "Editais e fomento", '(edital OR editais OR "inscrições abertas" OR fomento OR chamamento) cultura "São Paulo" (ProAC OR PROMAC OR "Lei de Fomento" OR "Secretaria de Cultura" OR "Paulo Gustavo" OR "Aldir Blanc" OR "VAI")'),
    ("editais", "Editais: literatura e quadrinhos", '(edital OR prêmio OR "inscrições abertas" OR bolsa) (literatura OR livro OR livros OR escritores OR escritoras OR quadrinhos OR "histórias em quadrinhos" OR HQ) "São Paulo"'),
    ("editais", "Editais: cinema e audiovisual", '(edital OR "inscrições abertas" OR fomento) (cinema OR audiovisual OR "festival de cinema" OR "curta-metragem" OR roteiro) "São Paulo"'),
    ("editais", "Editais: teatro, música e festivais", '(edital OR "inscrições abertas" OR fomento OR "chamada pública") (teatro OR festival OR música OR dança OR circo) "São Paulo" cultura'),
    ("drill", "Drill e trap brasileiro", '(drill OR "trap" OR "rap nacional") (show OR festival OR baile OR lançamento OR "cena underground") "São Paulo"'),
    ("drill", "Bailes de São Paulo", '("Baile do Gato" OR "Kat Klub" OR Sadbaile OR "Baile do Ramemes" OR "Weird Baile" OR "festa de funk") (festa OR line-up OR lineup OR ingressos OR "São Paulo") -PM -polícia'),
    ("revistas", "Revistas culturais", '(site:quatrocincoum.folha.uol.com.br OR site:revistacult.uol.com.br OR site:revistazum.com.br OR site:piseagrama.org OR site:select.art.br OR site:dasartes.com.br OR site:continente.com.br OR site:revistapiaui.folha.uol.com.br OR Serrote IMS OR "Revista Bravo")'),
]
MAX_NOTICIAS_TEMA = 12
# matérias do tema "comer" precisam falar de comida (o Google traz de tudo dos jornais de guia)
FILTRO_TEMA = {"comer": re.compile(r"restaurante|\bbar(es)?\b|boteco|cozinha|culin|gastronom|chef|card[aá]pio|rod[ií]zio|l[aá]men|ramen|sushi|japon|pizza|padaria|caf[eé]|rotisseria|a[cç]ougue|emp[oó]rio|prato|menu|degusta|comida|vegan|feijoada|hamb[uú]rguer|bistr[oô]|brasserie|trattoria|churrasc", re.I)}
FILTRO_TEMA["drill"] = re.compile(r"drill|trap|rap\b|baile|funk|hip.?hop|Kat Klub|MC\b", re.I)
FILTRO_TEMA["editais"] = re.compile(r"edital|editais|inscri|fomento|pr[eê]mio|chamamento|chamada p[uú]blica|bolsa|ProAC|PROMAC|Aldir|Paulo Gustavo|credenciamento|sele[cç][aã]o|concurso", re.I)
# palavras que denunciam matéria fora do assunto (esporte, crime, vaga de emprego, outras cidades)
OUTRAS_CIDADES = r"Rio de Janeiro|\bRio\b|Copacabana|Nova York|Curitiba|Uberl[aâ]ndia|Belo Horizonte|Salvador|Recife|Bras[ií]lia|Lisboa|Goi[aáâ]s|Tocantins|Bahia|Paran[aáà]|\bDF\b|Campo Grande|\bMS\b|Mato Grosso|Pernambuco|Cear[aá]|Maranh[aã]o|Amazonas|Minas Gerais|Santa Catarina|Rio Grande do Sul|Fortaleza|Natal\\b|Porto Alegre|Manaus|Bel[eé]m|Florian[oó]polis|Goi[aâ]nia|Cuiab[aá]|S[aã]o Lu[ií]s|Vit[oó]ria"
FILTRO_NEG = {  # sempre corta
    "comer": re.compile(r"assalto|roubo|furto|morto|morre|tiro\b|assassin|preso\b|pol[ií]cia|MasterChef|Bob Esponja|Tartarugas Ninja", re.I),
    "drill": re.compile(r"matou|mata\b|drogas|denunciam|moradores|suspeito|som alto|reunir|dispers|\bPM\b|pol[ií]cia|policial|dispers|recolhe|encerra|apreend|preso\b|presos\b|morto|morre|tiro\b|assassin|crime|B[uú]zios|Piracicaba|futebol|\bjogo\b", re.I),
    "editais": re.compile(r"concurso p[uú]blico|concursos?\b|vagas?\b|professor titular|cargos?\b|cursos? gratuitos?", re.I),
    "artistas": re.compile(r"ao vivo|onde assistir|\bx\b|DAZN|palpite|escala[cç]|futebol|handebol|basquete|v[oô]lei|\bjogo\b(?! gratuito)|McDonald|Burger King|brindes", re.I),
}
FILTRO_CIDADE = {  # corta se cita outra cidade e não cita São Paulo
    t: re.compile(OUTRAS_CIDADES, re.I) for t in ("comer", "editais", "drill", "cinema", "teatro", "exposicoes", "shows")
}
EXIGE_SP = {"editais": re.compile(r"S[aã]o Paulo|\bSP\b|paulist|ProAC|PROMAC|MITsp|Rouanet|Paulo Gustavo|Aldir Blanc|PNAB|federal|nacional", re.I)}
JANELA_NOTICIAS = {"revistas": "120d", "editais": "60d"}  # revistas saem devagar: olhar mais para trás
MAX_POR_FONTE = {"popular": 3, "revistas": 3, "comer": 3, "editais": 3, "drill": 3, "exposicoes": 4, "cinema": 4, "shows": 4, "teatro": 4}
MAX_POR_TEMA = {"popular": 10, "revistas": 15, "comer": 10, "editais": 10, "drill": 10}  # por busca


def _limpa_html(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    t = t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&quot;", '"').replace("&#39;", "'")
    return re.sub(r"\s+", " ", t).strip()


def ler_rss_noticias(xml_texto, tema):
    import xml.etree.ElementTree as ET
    import email.utils
    itens = []
    raiz = ET.fromstring(xml_texto)
    for it in raiz.iter("item"):
        titulo = _limpa_html(it.findtext("title"))
        link = (it.findtext("link") or "").strip()
        fonte_el = it.find("source")
        fonte = _limpa_html(fonte_el.text) if fonte_el is not None and fonte_el.text else ""
        if fonte and titulo.endswith(" - " + fonte):
            titulo = titulo[: -len(fonte) - 3].strip()
        elif " - " in titulo and not fonte:
            titulo, fonte = titulo.rsplit(" - ", 1)
        try:
            dt = email.utils.parsedate_to_datetime(it.findtext("pubDate") or "")
            data = dt.date().isoformat()
        except Exception:  # noqa: BLE001
            data = HOJE.isoformat()
        resumo = _limpa_html(it.findtext("description"))
        if fonte and resumo.endswith(fonte):
            resumo = resumo[: -len(fonte)].strip()
        if norm(resumo)[:40] == norm(titulo)[:40] or len(resumo) < 40:
            resumo = ""
        if titulo and link:
            itens.append({"t": titulo[:180], "f": fonte[:60], "d": data, "u": link, "tema": tema, "r": resumo[:300]})
    return itens


def coletar_noticias(gosto):
    temas = list(NOTICIAS_TEMAS)
    for i in range(0, len(GOSTO_DRILL), 9):
        ou_d = " OR ".join('"' + g + '"' for g in GOSTO_DRILL[i:i + 9])
        temas.append(("drill", "Artistas e bailes de drill", "(" + ou_d + ") (show OR baile OR festa OR lançamento OR música)"))
    if gosto:
        ou = " OR ".join('"' + g + '"' for g in gosto)
        temas.append(("artistas", "Seus artistas", "(" + ou + ") (show OR turnê OR Brasil)"))
    todos, linhas, vistos = [], [], set()
    for tema, nome, q in temas:
        url = ("https://news.google.com/rss/search?q=" + urllib.parse.quote(q + " when:" + JANELA_NOTICIAS.get(tema, "30d"))
               + "&hl=pt-BR&gl=BR&ceid=BR:pt-419")
        linha = f"## Notícias: {nome}"
        try:
            _, _, xml_texto = baixar(url)
            itens = ler_rss_noticias(xml_texto, tema)
            itens.sort(key=lambda x: x["d"], reverse=True)
            novos = []
            for x in itens:
                ch = norm(x["t"])[:60]
                if ch in vistos or x["t"].lower().startswith("posts com a tag"):
                    continue
                if tema in FILTRO_TEMA and not FILTRO_TEMA[tema].search(x["t"] + " " + x["r"]):
                    continue
                if len(x["t"].strip()) < 14:
                    continue  # título curto demais (ex.: só "São Paulo")
                if tema in FILTRO_NEG and FILTRO_NEG[tema].search(x["t"]):
                    continue
                if tema in FILTRO_CIDADE and FILTRO_CIDADE[tema].search(x["t"] + " " + x["f"]) \
                        and not re.search(r"S[aã]o Paulo|\bSP\b|paulist", x["t"]):
                    continue
                if tema in EXIGE_SP and not EXIGE_SP[tema].search(x["t"] + " " + x["r"]):
                    continue
                if sum(1 for y in novos if y["f"] == x["f"]) >= MAX_POR_FONTE.get(tema, 99):
                    continue  # varia as fontes: não deixa um jornal ocupar a lista toda
                vistos.add(ch)
                novos.append(x)
                if len(novos) >= MAX_POR_TEMA.get(tema, MAX_NOTICIAS_TEMA):
                    break
            todos += novos
            linha += f"\nLidas: {len(itens)} | guardadas: {len(novos)}"
            for x in novos[:3]:
                linha += f"\n  - {x['d']} | {x['f']} | {x['t'][:80]}"
        except Exception as e:  # noqa: BLE001
            linha += f"\nErro: {type(e).__name__}: {e}"
        linhas.append(linha)
    return todos, linhas


def gravar_noticias(itens):
    if not itens:
        print("Nenhuma notícia achada. Mantendo noticias.js anterior.")
        return
    with open("noticias.js", "w", encoding="utf-8") as f:
        f.write("// Gerado automaticamente por atualizar.py. Não edite à mão.\n")
        f.write("window.NOTICIAS = " + json.dumps({"atualizado": HOJE.isoformat(), "itens": itens},
                                                   ensure_ascii=False, indent=1) + ";\n")
    print(f"noticias.js gravado com {len(itens)} notícias.")


# ---------------------------------------------------------------------------
# TMDB: filmes em cartaz e em breve no Brasil, com pôster, ordenados pelo seu gosto.
# Precisa da chave gratuita guardada no GitHub Secrets com o nome TMDB_KEY. Sem chave, pula.
# Seu gosto vem do arquivo gosto_filmes.json (suas notas do Letterboxd).
# ---------------------------------------------------------------------------
TMDB_KEY = os.environ.get("TMDB_KEY", "").strip()


def tmdb_get(caminho, **params):
    params.setdefault("language", "pt-BR")
    cab = {"User-Agent": UA, "Accept": "application/json"}
    if TMDB_KEY.startswith("eyJ"):
        cab["Authorization"] = "Bearer " + TMDB_KEY
    else:
        params["api_key"] = TMDB_KEY
    req = urllib.request.Request("https://api.themoviedb.org/3" + caminho + "?" + urllib.parse.urlencode(params), headers=cab)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def pesos_de_genero(avaliados, achar_generos):
    """avaliados: [(nome, ano, nota)]. Devolve {id_genero: peso} entre -1 e 1 e o conjunto de ids já vistos."""
    soma, cont, vistos = {}, {}, set()
    media = sum(float(n) for _, _, n in avaliados) / max(1, len(avaliados))  # sua média: o que está acima dela conta como gosto
    for nome, ano, nota in avaliados:
        info = achar_generos(nome, ano)
        if not info:
            continue
        vistos.add(info["id"])
        w = float(nota) - media
        for g in info["generos"]:
            soma[g] = soma.get(g, 0) + w
            cont[g] = cont.get(g, 0) + 1
    # gênero com poucos filmes nas suas notas não conta (evita exagero por 1 ou 2 filmes)
    return {g: soma[g] / (cont[g] + 3) for g in soma if cont[g] >= 3}, vistos


def pontuar_filme(f, pesos, nomes_genero):
    gs = f.get("genre_ids", [])
    if not gs:
        return 0.0, ""
    sc = sum(pesos.get(g, 0) for g in gs) / len(gs)
    bons = [nomes_genero.get(g, "") for g in sorted(gs, key=lambda g: -pesos.get(g, 0)) if pesos.get(g, 0) > 0.1]
    motivo = ("Você costuma gostar de: " + ", ".join(b for b in bons[:3] if b) + ".") if bons else ""
    return sc, motivo


def coletar_tmdb():
    if not TMDB_KEY:
        return None, ["## TMDB", "Sem chave (TMDB_KEY). Tudo bem: o passo é opcional."]
    linhas = ["## TMDB"]
    try:
        with open("gosto_filmes.json", encoding="utf-8") as f:
            gosto_f = json.load(f)
    except Exception as e:  # noqa: BLE001
        return None, linhas + [f"Não consegui ler gosto_filmes.json: {e}"]
    nomes_genero = {g["id"]: g["name"] for g in tmdb_get("/genre/movie/list")["genres"]}

    def achar(nome, ano):
        try:
            r = tmdb_get("/search/movie", query=nome, year=ano).get("results", [])
            time.sleep(0.15)
        except Exception:  # noqa: BLE001
            return None
        return {"id": r[0]["id"], "generos": r[0].get("genre_ids", [])} if r else None

    pesos, vistos = pesos_de_genero([tuple(x) for x in gosto_f["avaliados"]], achar)
    quer = set()
    for nome, ano in gosto_f.get("watchlist", []):
        i = achar(nome, ano)
        if i:
            quer.add(i["id"])
    cands = {}
    for caminho, grupo in (("/movie/now_playing", "cartaz"), ("/movie/upcoming", "breve")):
        for pg in (1, 2, 3):
            try:
                dados = tmdb_get(caminho, region="BR", page=pg)
            except Exception as e:  # noqa: BLE001
                linhas.append(f"Erro em {caminho} p{pg}: {e}")
                break
            for f in dados.get("results", []):
                cands.setdefault(f["id"], dict(f, grupo=grupo))
            time.sleep(0.15)
    filmes = []
    for f in cands.values():
        try:
            d = datetime.date.fromisoformat(f.get("release_date") or "")
        except ValueError:
            continue
        if d < HOJE - datetime.timedelta(days=60) or d > LIMITE or not f.get("poster_path"):
            continue
        sc, motivo = pontuar_filme(f, pesos, nomes_genero)
        if f["id"] in vistos:
            tag, motivo = "Já visto", "Está nas suas notas do Letterboxd."
        elif f["id"] in quer:
            tag, motivo = "Na sua watchlist", "Você marcou no Letterboxd para ver."
        elif sc >= 0.10 and (not f.get("vote_average") or f["vote_average"] >= 6.0):
            tag = "Combina com você"
        elif sc >= -0.05:
            tag = "Talvez"
        else:
            tag = "Fora do seu gosto"
        filmes.append({"id": f["id"], "t": f.get("title", "")[:100], "d": d.isoformat(), "p": f["poster_path"],
                       "s": (f.get("overview") or "")[:240], "g": [nomes_genero.get(g, "") for g in f.get("genre_ids", [])][:3],
                       "n": round(f.get("vote_average") or 0, 1), "sc": round(sc, 2), "tag": tag, "motivo": motivo,
                       "grupo": f["grupo"], "u": "https://www.themoviedb.org/movie/" + str(f["id"])})
    filmes.sort(key=lambda x: (x["d"] < HOJE.isoformat(), x["tag"] != "Combina com você", x["d"]))
    filmes = [x for x in filmes if x["tag"] != "Fora do seu gosto"][:60]
    top = sorted(pesos.items(), key=lambda kv: -kv[1])
    linhas.append("Pesos de gênero (maior = você gosta mais): " + ", ".join(f"{nomes_genero.get(g, g)}={w:.2f}" for g, w in top[:6]))
    linhas.append(f"Filmes candidatos: {len(cands)} | guardados: {len(filmes)}")
    for x in filmes[:5]:
        linhas.append(f"  - {x['d']} | {x['tag']} | {x['t']}")
    return filmes, linhas


def gravar_tmdb(filmes):
    if not filmes:
        return
    with open("tmdb.js", "w", encoding="utf-8") as f:
        f.write("// Gerado automaticamente por atualizar.py. Não edite à mão.\n")
        f.write("window.TMDB = " + json.dumps({"atualizado": HOJE.isoformat(), "filmes": filmes}, ensure_ascii=False, indent=1) + ";\n")
    print(f"tmdb.js gravado com {len(filmes)} filmes.")


# ---------------------------------------------------------------------------
# EDITAIS E INCENTIVOS À CULTURA (Prefeitura de São Paulo)
# O robô lê a página de editais da Secretaria Municipal de Cultura, abre cada edital
# e procura o prazo de inscrição. Editais já encerrados ficam de fora.
# ---------------------------------------------------------------------------
URL_EDITAIS = "https://prefeitura.sp.gov.br/cultura/editais/"
MAX_EDITAIS = 45
RE_JA_PROCESSADO = re.compile(r"deferid|homologa|resultado (?:final|preliminar)|habilitad|encerrad|classificad|contemplad|prorrogad", re.I)
RE_NAO_EDITAL = re.compile(r"servi[çc]os|organograma|servidores|endere[çc]os|prote[çc][ãa]o de dados|concursos|acesso [àa]|ouvidoria|contato|fale conosco|transpar[eê]ncia|institucional|quem somos|hist[óo]ria", re.I)


def links_de_editais(html, base):
    achados, vistos = [], set()
    for m in re.finditer(r'<a[^>]+href="([^"#]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
        href, texto = m.group(1), limpar_html(m.group(2))
        if "/web/cultura/w/" not in href and "/cultura/w/" not in href:
            continue
        if len(texto) < 8 or re.search(r"^(leia mais|saiba mais|ver mais|voltar|editais)$", texto, re.I):
            continue
        url = urllib.parse.urljoin(base, href).split("?")[0]
        if url in vistos:
            continue
        vistos.add(url)
        achados.append((texto[:140], url))
    return achados


def prazo_do_edital(corpo):
    """Procura o trecho sobre inscrições e tenta ler as datas dali."""
    for m in re.finditer(r"inscri[çc][õo]es?[^.]{0,160}", corpo, re.I):
        trecho = m.group(0)
        d = datas_do_texto(trecho[:110])
        if d:
            fim = d[1] or d[0]
            if not re.search(r"\d{1,2}\s+de\s+[a-zçã]+\s+de\s+20\d\d|\d{1,2}[/.]\d{1,2}[/.](?:20)?\d\d", trecho[:110], re.I) and (fim - HOJE).days > 100:
                continue  # sem ano e longe demais: provavelmente é um prazo antigo que o leitor jogou para o ano que vem
            return trecho.strip()[:200], d[0], fim
    m = re.search(r"inscri[çc][õo]es?[^.]{0,160}", corpo, re.I)
    return (m.group(0).strip()[:200] if m else ""), None, None


def coletar_editais():
    linhas = ["## Editais e incentivos (Prefeitura de São Paulo)", f"URL: {URL_EDITAIS}"]
    itens = []
    status, _, html = baixar(URL_EDITAIS)
    links = links_de_editais(html, URL_EDITAIS)
    linhas.append(f"Status: {status} | links de editais na página: {len(links)}")
    abertos = encerrados = sem_prazo = falhas = descartados = 0
    for titulo, url in links[:MAX_EDITAIS]:
        try:
            time.sleep(1.5)
            _, _, pag = baixar(url, tentativas=2)
        except Exception as e:  # noqa: BLE001
            falhas += 1
            linhas.append(f"  (falhou) {url[:90]} | {type(e).__name__} {getattr(e, 'code', '')}")
            continue
        corpo = texto_corpo(pag)
        if RE_NAO_EDITAL.search(titulo) or not re.search(r"inscri", corpo, re.I) \
                or not re.search(r"edital|chamamento|credenciamento|sele[cç][aã]o|fomento|pr[eê]mio", titulo + " " + corpo[:2500], re.I):
            descartados += 1
            continue
        trecho, ini, fim = prazo_do_edital(corpo)
        if not fim and (RE_JA_PROCESSADO.search(corpo[:3500]) or not re.search(r"2026|2027", corpo)):
            descartados += 1  # sem prazo e com cara de resultado, lista de habilitados ou edital antigo
            continue
        t = titulo_da_pagina(pag) or titulo
        if len(t) < 8:
            t = titulo
        if fim and fim < HOJE:
            encerrados += 1
            continue
        if not fim:
            sem_prazo += 1
        else:
            abertos += 1
        itens.append({"id": "ed-" + hashlib.md5(url.encode()).hexdigest()[:10], "t": t[:150], "u": url,
                      "prazo": trecho, "ini": ini.isoformat() if ini else "", "fim": fim.isoformat() if fim else ""})
        time.sleep(0.6)
    linhas.append(f"Com prazo aberto: {abertos} | sem prazo lido: {sem_prazo} | encerrados (fora da lista): {encerrados} | não eram editais: {descartados} | falhas: {falhas}")
    for x in itens[:8]:
        linhas.append(f"  - {x['fim'] or 'sem data'} | {x['t'][:70]} | {x['prazo'][:80]}")
    return itens, ["\n".join(linhas)]


def gravar_editais(itens):
    if not itens:
        print("Nenhum edital achado. Mantendo editais.js anterior.")
        return
    itens.sort(key=lambda x: (x["fim"] == "", x["fim"]))
    with open("editais.js", "w", encoding="utf-8") as f:
        f.write("// Gerado automaticamente por atualizar.py. Não edite à mão.\n")
        f.write("window.EDITAIS = " + json.dumps({"atualizado": HOJE.isoformat(), "itens": itens},
                                                  ensure_ascii=False, indent=1) + ";\n")
    print(f"editais.js gravado com {len(itens)} editais.")


def main():
    gosto = ler_gosto()
    gosto = gosto + [g for g in GOSTO_DRILL + GOSTO_SPOTIFY if g not in gosto]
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
                    linha.append(f"  (sem data) {l} | {t[:700]}")
                if ncand == 0 and not nome.startswith("Sympla busca"):
                    linha.append(pistas(texto, url))
            elif modo == "bloco_shows":
                achados = shows_em_bloco(texto_corpo(texto), url) + shows_curtos(texto_corpo(texto), url)
                linha.append(f"Shows achados no texto da agenda: {len(achados)}")
                if not achados:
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

        if filtro == "gosto":
            for ev in achados[:6]:
                linha.append(f"  [lido] {ev['data']:%d/%m/%Y} {ev.get('hora') or ''} | {ev['titulo'][:60]}")
        guardados = []
        for ev in achados:
            casados = casar(ev["titulo"] + " " + ev["desc"], gosto)
            if nome.startswith("Sympla busca: ") and nome[14:] in FESTAS_ORGANIZADOR:
                casados = casados or [nome[14:]]  # a busca pela própria festa/casa já é o filtro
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
            if ev.get("img"):
                item["img"] = ev["img"]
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

    try:
        filmes, diag_t = coletar_tmdb()
        diag.append("\n".join(diag_t))
        gravar_tmdb(filmes)
    except Exception as e:  # noqa: BLE001
        diag.append(f"## TMDB\nErro: {type(e).__name__}: {e}")
    try:
        noticias, diag_n = coletar_noticias(ler_gosto())
        diag += diag_n
        gravar_noticias(noticias)
    except Exception as e:  # noqa: BLE001
        diag.append(f"## Notícias\nErro: {type(e).__name__}: {e}")

    try:
        editais, diag_e = coletar_editais()
        diag += diag_e
        gravar_editais(editais)
    except Exception as e:  # noqa: BLE001
        diag.append(f"## Editais\nErro: {type(e).__name__}: {e}")

    with open("diagnostico.txt", "w", encoding="utf-8") as f:
        ok_t, tot_t, falhas_t = rodar_testes_data()
        cab = f"Rodou em {AGORA:%d/%m/%Y %H:%M} (Brasília)\n"
        cab += f"Teste do leitor de datas: {ok_t}/{tot_t} formatos ok\n" + "\n".join(falhas_t) + "\n"
        cab += "Como as datas foram achadas: " + (", ".join(f"{k}={v}" for k, v in sorted(USO_DATAS.items())) or "nenhuma") + "\n\n"
        f.write(cab + "\n\n".join(diag) + "\n")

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
    if "--testar" in sys.argv:
        ok_t, tot_t, falhas_t = rodar_testes_data()
        print(f"Leitor de datas: {ok_t}/{tot_t} ok")
        print("\n".join(falhas_t))
        sys.exit(0 if ok_t == tot_t else 1)
    sys.exit(main())
