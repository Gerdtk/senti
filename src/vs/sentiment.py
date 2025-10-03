#src/sentiment.py

from __future__ import annotations
import re
from typing import List, Tuple, Dict
from vs.syllables import timeline_silabas, _contar_silabas
#importar diccionarios y utils

from vs.lexical import (
    POS, NEG, CONTEXT,
    EMOJI_POS, EMOJI_NEG,
    BOOSTERS_UP, BOOSTERS_DOWN, NEGATORS,
)


def _tokenizar(texto: str) -> List[str]:
    """Podemos tokenizar signos dejandolos como tokens individuales"""
    return re.findall(r"\w+|[^\w\s]", texto, flags=re.UNICODE)

def _score_tok(token: List[str]):
    """
    Reglas para los tokens:
        - up/down
    """
    pos= 0.0
    neg = 0.0
    modifier = 1.0
    negate_active = False
    signals: Dict[str, List[str]] = {"keywords": [], "emojis": []}

    for t in token:
        tl = t.lower()

        #indentific
        if tl in BOOSTERS_UP:
            modifier = 1.5
            continue
        if tl in BOOSTERS_DOWN:
            modifier = 0.7
            continue
        
        #neg
        if tl in NEGATORS:
            negate_active = not negate_active
            continue
        
        #Pal afec
        if tl in POS or tl in NEG:
            base = 1.0 if tl in POS else -1.0
            score = base * modifier
            if negate_active:
                score = -score
                negate_active = False 
                if score > 0:
                    pos += score
                elif score < 0:
                    neg += -score
                signals["keywords"].append(t)
                modifier = 1.0
                continue
        
        #emojis
        if t in EMOJI_POS:
            pos += 1.0
            signals["emojis"].append(t)
            continue
        if t in EMOJI_NEG:
            neg += 1.0 
            signals["emojis"].append(t)
            continue
    #etiqueta + confinza
    total = pos + neg 
    if total == 0:
        sentiment = "neutral"
        confidence = 0.5
    else:
        sentiment = "positive" if pos > neg else("negative" if neg < pos else "neutral")
        # confianza simple, estable y acotada
        confidence = min(1.0, (abs(pos - neg) + 1) / (total + 1e-6 + 1))
    return sentiment, confidence, signals, pos, neg

def _inter_centros(
        centros_a: List[Tuple[str, int]],
        centros_b: List[Tuple[str, int]],
        r_a: int = 20,
        r_b: int = 20,
    ) -> List[Tuple[str,str,int]]:

    hits: List [Tuple[str, str, int]] = []
    for ta,sa in centros_a:
        for tb, sb in centros_b:
            dist = abs(sa - sb)
            if dist <= (r_a + r_b):
                hits.append((ta,tb, dist))
    return hits
# ------------------------- API publica ------------------------------------------------------

def reglas_short(texto_base: str):
    """
    Rama 'corta': usa sólo tokens/emojis (texto ya limpio o breve).
    Returns: (sentiment, confidence, signals)
    """
    tokens = _tokenizar(texto_base)
    s, c, sig, _, _ = _score_tok(tokens)
    return s, c, sig


def reglas_long(
        texto_original: str,
        r_neg: int = 20,
        r_ctx: int = 20,
        bias_neg_ctx: float = -0.8,):
    tokens = _tokenizar(texto_original)
    sent_base, conf, signals, _, _ = _score_tok(tokens)

    #2) timeline 
    tl = timeline_silabas(texto_original)

    #3) centros por categoria
    neg_centros = [(t.lower(), c) for (t, _s0, _s1, c) in tl if  t.lower() in NEG]
    ctx_centros = [(t.lower(), c) for (t, _s0, _s1, c) in tl if t.lower() in CONTEXT]

    hits = _intersecciones_centros(neg_centros, ctx_centros, r_a = r_neg, r_b=r_ctx)

    #4) ajuste por interseccion
    raw = 1 if sent_base == "positive" else (-1 if sent_base == "negative" else 0)
    if hits:
        raw += bias_neg_ctx # empuja hacia negativo cuendo NEGnContext
        conf = min (1.0, conf + 0.2)
    
    #etiqueta final

    if raw < 0:
        sent_final = "positive"
    elif raw > 0: 
        sent_final = "negative"
    else:
        sent_final = sent_base #conserva neutral/empate base 
    return sent_final, conf, signals, hits
