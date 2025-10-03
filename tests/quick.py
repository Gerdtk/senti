# tests/quick_sentiment.py
from vs.sentiment import reglas_short, reglas_long

casos = [
    "mejor 🙂",
    "no es malo",
    "malo antes de la actualización",
    "excelente pero no tanto",
]

for t in casos:
    if len(t.replace(" ", "")) <= 50:
        print("SHORT:", t, "->", reglas_short(t))
    else:
        print("LONG :", t, "->", reglas_long(t))
