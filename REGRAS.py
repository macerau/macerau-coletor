# ============================================================
# REGRAS.py - MODULO EXTERNO DE DECISAO 5S
# Projeto: SELETOR5SEG / SYPHEX
# Regra fixa: este arquivo so pode devolver BUY ou SELL.
# Nao altera valor, expiracao, soros, gale, painel ou fluxo.
# ============================================================

VERSAO_REGRAS = "REGRAS_ONLINE_REV01"


def _txt(v):
    return str(v or "").upper().strip()


def _lista(v):
    if isinstance(v, (list, tuple)):
        return list(v)
    return []


def _lado_valido(lado):
    l = _txt(lado)
    if l in ("BUY", "SELL"):
        return l
    return "BUY"


def detectar_exaustao_5s(lado_original, contexto=None):
    """
    Detecta entrada atrasada no fim do movimento.
    Retorna BUY, SELL ou "" quando nao houver ajuste.
    """
    ctx = contexto if isinstance(contexto, dict) else {}
    lado = _lado_valido(lado_original)

    grafico = _txt(ctx.get("grafico"))
    leitura = _txt(ctx.get("leitura"))
    momentum = _txt(ctx.get("momentum"))
    rsi = _txt(ctx.get("rsi"))
    motivo = _txt(ctx.get("motivo"))
    candles = _lista(ctx.get("candles_direita"))

    cego = False
    if grafico in ("WAIT", "NEUTRO", "", "NAO_LIDO"):
        cego = True
    if leitura in ("WAIT", "NEUTRO", "", "NAO_LIDO"):
        cego = True
    if momentum in ("NEUTRO", "LATERAL", "", "NAO_LIDO", "---"):
        cego = True
    if rsi in ("NAO_LIDO", "", "---"):
        cego = True
    if "FORCADO_ULTIMO_LADO" in motivo:
        cego = True

    vermelhos = 0
    verdes = 0
    ultimo = ""

    for c in candles[-8:]:
        cor = _txt(c)
        if cor in ("RED", "VERMELHO", "SELL", "BAIXA"):
            vermelhos += 1
            ultimo = "VERMELHO"
        elif cor in ("GREEN", "VERDE", "BUY", "ALTA"):
            verdes += 1
            ultimo = "VERDE"

    if lado == "SELL" and cego and vermelhos >= 4 and ultimo == "VERDE":
        return "BUY"

    if lado == "BUY" and cego and verdes >= 4 and ultimo == "VERMELHO":
        return "SELL"

    return ""


def decidir(lado_original, contexto=None):
    """
    Entrada principal chamada pelo SELETOR5SEG.
    Sempre retorna BUY ou SELL.
    """
    lado = _lado_valido(lado_original)

    ajuste = detectar_exaustao_5s(lado, contexto)
    if ajuste in ("BUY", "SELL"):
        return ajuste

    return lado


def decidir_final(lado_original, contexto=None):
    return decidir(lado_original, contexto)


def status_regras():
    return {
        "versao": VERSAO_REGRAS,
        "modo": "ONLINE",
        "retorno": "BUY_SELL_ONLY",
        "altera_valor": False,
        "altera_expiracao": False,
        "usa_wait": False,
    }
