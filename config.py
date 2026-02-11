"""
Constantes e estilos do projeto Lingqs → Anki.
"""

from pathlib import Path

# Ficheiros
HISTORICO_PATH = Path("historico_termos.csv")
TAG_COLUMNS = [f"tag{i}" for i in range(1, 15)]  # tag1 .. tag14

# Genanki (IDs fixos para o modelo e baralho)
MODEL_ID = 1607392319
DECK_ID = 1607392320

# Tema Midnight — Streamlit
BG_PAGE = "#05070a"
CARD_BG = "#10141d"
CARD_BORDER = "#1e293b"
EMERALD = "#10b981"
EMERALD_DARK = "#047857"
SAPPHIRE = "#3b82f6"
TEXT_MAIN = "#e2e8f0"
FONT_PRIMARY = "'Inter', 'Montserrat', 'Segoe UI', sans-serif"

# CSS dos cartões Anki (genanki) — tema Midnight
CARD_CSS = """
.card {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  font-size: 18px;
  text-align: left;
  color: #f1f5f9;
  background: #0f172a;
  padding: 1.4em 1.6em;
  border-radius: 16px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.2);
}
.frente {
  color: #38bdf8;
  font-size: 1.4em;
  font-weight: 600;
  margin-bottom: 0.5em;
  padding-bottom: 0.5em;
  border-bottom: 1px solid #1e293b;
}
.verso-significado {
  font-weight: 700;
  color: #10b981;
  margin-bottom: 0.6em;
}
.verso-frase {
  font-style: italic;
  color: #94a3b8;
  border-top: 1px solid #1e293b;
  padding-top: 0.6em;
  margin-top: 0.6em;
}
.tags {
  font-size: 0.85em;
  color: #94a3b8;
  margin-top: 0.8em;
}
hr#answer {
  border: none;
  border-top: 1px solid #1e293b;
  margin: 0.6em 0;
}
"""


def get_streamlit_css() -> str:
    """Retorna o CSS completo para injetar na app Streamlit (tema Midnight)."""
    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:wght@500;600;700&display=swap');
    [data-testid="stAppViewContainer"] {{ background: {BG_PAGE} !important; min-height: 100vh; }}
    [data-testid="stHeader"] {{ background: transparent !important; border: none !important; }}
    .main {{ background: {BG_PAGE} !important; }}
    .block-container {{ font-family: {FONT_PRIMARY} !important; padding: 2rem; max-width: 720px; background: {CARD_BG} !important; border-radius: 20px; border: 1px solid {CARD_BORDER} !important; margin-top: 1.5rem; margin-bottom: 2rem; box-shadow: none !important; }}
    section[data-testid="stSidebar"] {{ background: {BG_PAGE} !important; border: none !important; }}
    section[data-testid="stSidebar"] > div {{ background: {CARD_BG} !important; border-radius: 16px; border: 1px solid {CARD_BORDER} !important; padding: 1rem; font-family: {FONT_PRIMARY} !important; }}
    section[data-testid="stSidebar"] .stButton > button {{ border-radius: 10px; font-size: 0.9rem; padding: 0.4rem 0.8rem; background: #0f172a !important; color: {SAPPHIRE} !important; border: 1px solid {CARD_BORDER} !important; }}
    section[data-testid="stSidebar"] .stButton > button:hover {{ background: rgba(59,130,246,0.15) !important; color: {SAPPHIRE} !important; border-color: {SAPPHIRE} !important; }}
    section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] span {{ color: {TEXT_MAIN} !important; }}
    section[data-testid="stSidebar"] code {{ background: #0f172a !important; color: {TEXT_MAIN} !important; border: 1px solid {CARD_BORDER} !important; }}
    [data-testid="stFileUploader"] {{ background: {CARD_BG} !important; border-radius: 12px; padding: 1rem; border: 1px solid {CARD_BORDER} !important; }}
    [data-testid="stFileUploader"] section {{ background: transparent !important; }}
    [data-testid="stFileUploader"] span {{ color: {TEXT_MAIN} !important; }}
    [data-testid="stFileUploader"] div {{ background: #0f172a !important; border-color: {CARD_BORDER} !important; }}
    [data-testid="stExpander"] {{ background: {CARD_BG} !important; border-radius: 12px; border: 1px solid {CARD_BORDER} !important; }}
    [data-testid="stExpander"] summary {{ color: {TEXT_MAIN} !important; }}
    .saas-metric {{ border-radius: 14px; padding: 1rem 1.25rem; text-align: center; font-family: {FONT_PRIMARY} !important; border: 1px solid {CARD_BORDER} !important; background: #0f172a !important; }}
    .saas-metric .saas-metric-icon {{ font-size: 1.5rem; margin-bottom: 0.35rem; }}
    .saas-metric .saas-metric-value {{ font-size: 1.6rem; font-weight: 700; letter-spacing: -0.02em; color: {TEXT_MAIN} !important; }}
    .saas-metric .saas-metric-label {{ font-size: 0.8rem; color: {TEXT_MAIN} !important; opacity: 0.85; margin-top: 0.2rem; font-weight: 500; }}
    .saas-metric-novos .saas-metric-value {{ color: {EMERALD} !important; }}
    .saas-metric-novos {{ border-color: rgba(16,185,129,0.4) !important; }}
    .block-container .stButton > button {{ width: 100% !important; font-family: {FONT_PRIMARY} !important; font-size: 1.05rem !important; font-weight: 700 !important; padding: 0.85rem 1.5rem !important; border: none !important; border-radius: 12px !important; background: linear-gradient(135deg, {EMERALD_DARK} 0%, {EMERALD} 100%) !important; color: {TEXT_MAIN} !important; transition: filter 0.2s ease, box-shadow 0.2s ease !important; }}
    .block-container .stButton > button:hover {{ filter: brightness(1.1); box-shadow: 0 4px 20px rgba(16,185,129,0.35) !important; color: {TEXT_MAIN} !important; }}
    [data-testid="stProgress"] {{ margin-bottom: 0.5rem; }}
    [data-testid="stProgress"] > div > div {{ height: 6px !important; border-radius: 3px !important; background: {EMERALD} !important; }}
    .saas-title {{ font-family: {FONT_PRIMARY} !important; font-size: 1.75rem; font-weight: 700; color: {TEXT_MAIN} !important; margin-bottom: 0.2rem; }}
    .saas-subtitle {{ font-family: {FONT_PRIMARY} !important; font-size: 0.95rem; color: {TEXT_MAIN} !important; opacity: 0.9; margin-bottom: 1.25rem; }}
    .saas-success {{ font-family: {FONT_PRIMARY} !important; background: {EMERALD_DARK} !important; color: {TEXT_MAIN} !important; padding: 0.85rem 1.25rem; border-radius: 12px; border: 1px solid {EMERALD}; font-weight: 500; font-size: 0.95rem; }}
    .stTextInput input {{ border-radius: 10px !important; font-family: {FONT_PRIMARY} !important; background: #0f172a !important; color: {TEXT_MAIN} !important; border: 1px solid {CARD_BORDER} !important; }}
    .stTextInput input:focus {{ border-color: {EMERALD} !important; box-shadow: 0 0 0 1px {EMERALD} !important; }}
    .stTextInput label {{ color: {TEXT_MAIN} !important; }}
    .block-container p, .block-container label, .block-container span {{ color: {TEXT_MAIN} !important; }}
    .block-container h1, .block-container h2, .block-container h3 {{ color: {TEXT_MAIN} !important; }}
    [data-testid="stAlert"] {{ background: {CARD_BG} !important; border: 1px solid {CARD_BORDER} !important; color: {TEXT_MAIN} !important; }}
    [data-testid="stDataFrame"] {{ border: 1px solid {CARD_BORDER} !important; border-radius: 10px; background: #0f172a !important; }}
    [data-testid="stDataFrame"] th, [data-testid="stDataFrame"] td {{ border-color: {CARD_BORDER} !important; color: {TEXT_MAIN} !important; }}
    .stDataFrame th {{ background: {CARD_BG} !important; color: {TEXT_MAIN} !important; border-color: {CARD_BORDER} !important; }}
    .stDataFrame td {{ background: #0f172a !important; color: {TEXT_MAIN} !important; border-color: {CARD_BORDER} !important; }}
    .stDataFrame tr {{ border-color: {CARD_BORDER} !important; }}
    table {{ border-collapse: collapse; }}
    table th, table td {{ border-bottom: 1px solid {CARD_BORDER} !important; }}
    </style>
    """
