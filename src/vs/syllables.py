import re

_VOW = "aeiouáéíóúüAEIOUÁÉÍÓÚÜ"
_pat = re.compile(rf"[{_VOW}]+")
 
def _contar_silabas(palabra: str) -> int:
    if not palabra.isalpha():
        return 0 
    
    grupos = _pat.findall(palabra)
    return max(1, len(grupos))

def timeline_silabas(texto: str):

    tokens = re.findall(r"\w+|[^\w\s]", texto, flags=re.UNICODE)
    line = []
    pos = 0
    for t in tokens:
            if not t.strip():
                continue
            n = _contar_silabas(t)
            line.append((t, pos, pos+n, (pos * (pos+n))//2))
            pos += n
    return line