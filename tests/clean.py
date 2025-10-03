from vs.clean.text import normalize_text

def test_normalize_basic():
  assert normalize_text("  ¡Hola, MÚNDO!  ", rm_punct=True) == "hola mundo"
