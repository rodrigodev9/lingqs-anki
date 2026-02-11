"""
App Streamlit + genanki: converte lingqs.csv em baralho Anki (.apkg).
Filtra duplicados via historico_termos.csv. Modelo com estilo moderno e limpo.
"""

import tempfile
from pathlib import Path

import genanki
import pandas as pd
import streamlit as st

# Constantes
HISTORICO_PATH = Path("historico_termos.csv")
TAG_COLUMNS = [f"tag{i}" for i in range(1, 15)]  # tag1 .. tag14

# IDs fixos para o modelo e baralho (genanki exige que sejam estáveis)
MODEL_ID = 1607392319
DECK_ID = 1607392320

# Paleta Midnight Mode
BG_PAGE = "#05070a"
CARD_BG = "#10141d"
CARD_BORDER = "#1e293b"
EMERALD = "#10b981"
EMERALD_DARK = "#047857"
SAPPHIRE = "#3b82f6"
TEXT_MAIN = "#e2e8f0"
FONT_PRIMARY = "'Inter', 'Montserrat', 'Segoe UI', sans-serif"

# CSS do cartão Anki (genanki) — tema Midnight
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


def inject_app_css():
    """Midnight Mode: fundo #05070a, cartões #10141d, bordas discretas #1e293b, sem brancos."""
    st.markdown(
        f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:wght@500;600;700&display=swap');
    /* Fundo total: quase preto com toque de azul */
    [data-testid="stAppViewContainer"] {{ background: {BG_PAGE} !important; min-height: 100vh; }}
    [data-testid="stHeader"] {{ background: transparent !important; border: none !important; }}
    .main {{ background: {BG_PAGE} !important; }}
    /* Cartões: #10141d, borda muito fina e discreta #1e293b */
    .block-container {{ font-family: {FONT_PRIMARY} !important; padding: 2rem; max-width: 720px; background: {CARD_BG} !important; border-radius: 20px; border: 1px solid {CARD_BORDER} !important; margin-top: 1.5rem; margin-bottom: 2rem; box-shadow: none !important; }}
    /* Sidebar: tons escuros, nunca branco */
    section[data-testid="stSidebar"] {{ background: {BG_PAGE} !important; border: none !important; }}
    section[data-testid="stSidebar"] > div {{ background: {CARD_BG} !important; border-radius: 16px; border: 1px solid {CARD_BORDER} !important; padding: 1rem; font-family: {FONT_PRIMARY} !important; }}
    section[data-testid="stSidebar"] .stButton > button {{ border-radius: 10px; font-size: 0.9rem; padding: 0.4rem 0.8rem; background: #0f172a !important; color: {SAPPHIRE} !important; border: 1px solid {CARD_BORDER} !important; }}
    section[data-testid="stSidebar"] .stButton > button:hover {{ background: rgba(59,130,246,0.15) !important; color: {SAPPHIRE} !important; border-color: {SAPPHIRE} !important; }}
    section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label, section[data-testid="stSidebar"] span {{ color: {TEXT_MAIN} !important; }}
    section[data-testid="stSidebar"] code {{ background: #0f172a !important; color: {TEXT_MAIN} !important; border: 1px solid {CARD_BORDER} !important; }}
    /* Upload: fundo escuro, nunca branco */
    [data-testid="stFileUploader"] {{ background: {CARD_BG} !important; border-radius: 12px; padding: 1rem; border: 1px solid {CARD_BORDER} !important; }}
    [data-testid="stFileUploader"] section {{ background: transparent !important; }}
    [data-testid="stFileUploader"] span {{ color: {TEXT_MAIN} !important; }}
    [data-testid="stFileUploader"] div {{ background: #0f172a !important; border-color: {CARD_BORDER} !important; }}
    /* Expander */
    [data-testid="stExpander"] {{ background: {CARD_BG} !important; border-radius: 12px; border: 1px solid {CARD_BORDER} !important; }}
    [data-testid="stExpander"] summary {{ color: {TEXT_MAIN} !important; }}
    /* Mini-cards métricas */
    .saas-metric {{ border-radius: 14px; padding: 1rem 1.25rem; text-align: center; font-family: {FONT_PRIMARY} !important; border: 1px solid {CARD_BORDER} !important; background: #0f172a !important; }}
    .saas-metric .saas-metric-icon {{ font-size: 1.5rem; margin-bottom: 0.35rem; }}
    .saas-metric .saas-metric-value {{ font-size: 1.6rem; font-weight: 700; letter-spacing: -0.02em; color: {TEXT_MAIN} !important; }}
    .saas-metric .saas-metric-label {{ font-size: 0.8rem; color: {TEXT_MAIN} !important; opacity: 0.85; margin-top: 0.2rem; font-weight: 500; }}
    .saas-metric-novos .saas-metric-value {{ color: {EMERALD} !important; }}
    .saas-metric-novos {{ border-color: rgba(16,185,129,0.4) !important; }}
    /* Botão Gerar: gradiente verde escuro → esmeralda, texto em negrito */
    .block-container .stButton > button {{ width: 100% !important; font-family: {FONT_PRIMARY} !important; font-size: 1.05rem !important; font-weight: 700 !important; padding: 0.85rem 1.5rem !important; border: none !important; border-radius: 12px !important; background: linear-gradient(135deg, {EMERALD_DARK} 0%, {EMERALD} 100%) !important; color: {TEXT_MAIN} !important; transition: filter 0.2s ease, box-shadow 0.2s ease !important; }}
    .block-container .stButton > button:hover {{ filter: brightness(1.1); box-shadow: 0 4px 20px rgba(16,185,129,0.35) !important; color: {TEXT_MAIN} !important; }}
    /* Barra de progresso: esmeralda */
    [data-testid="stProgress"] {{ margin-bottom: 0.5rem; }}
    [data-testid="stProgress"] > div > div {{ height: 6px !important; border-radius: 3px !important; background: {EMERALD} !important; }}
    /* Texto: cinza muito claro, nunca branco puro */
    .saas-title {{ font-family: {FONT_PRIMARY} !important; font-size: 1.75rem; font-weight: 700; color: {TEXT_MAIN} !important; margin-bottom: 0.2rem; }}
    .saas-subtitle {{ font-family: {FONT_PRIMARY} !important; font-size: 0.95rem; color: {TEXT_MAIN} !important; opacity: 0.9; margin-bottom: 1.25rem; }}
    /* Sucesso: verde esmeralda suave */
    .saas-success {{ font-family: {FONT_PRIMARY} !important; background: {EMERALD_DARK} !important; color: {TEXT_MAIN} !important; padding: 0.85rem 1.25rem; border-radius: 12px; border: 1px solid {EMERALD}; font-weight: 500; font-size: 0.95rem; }}
    /* Inputs: fundo escuro com !important */
    .stTextInput input {{ border-radius: 10px !important; font-family: {FONT_PRIMARY} !important; background: #0f172a !important; color: {TEXT_MAIN} !important; border: 1px solid {CARD_BORDER} !important; }}
    .stTextInput input:focus {{ border-color: {EMERALD} !important; box-shadow: 0 0 0 1px {EMERALD} !important; }}
    .stTextInput label {{ color: {TEXT_MAIN} !important; }}
    /* Texto geral: cinza claro */
    .block-container p, .block-container label, .block-container span {{ color: {TEXT_MAIN} !important; }}
    .block-container h1, .block-container h2, .block-container h3 {{ color: {TEXT_MAIN} !important; }}
    /* Info / warning / success boxes: fundos escuros */
    [data-testid="stAlert"] {{ background: {CARD_BG} !important; border: 1px solid {CARD_BORDER} !important; color: {TEXT_MAIN} !important; }}
    /* Tabelas e pré-visualização: linhas de separação quase invisíveis */
    [data-testid="stDataFrame"] {{ border: 1px solid {CARD_BORDER} !important; border-radius: 10px; background: #0f172a !important; }}
    [data-testid="stDataFrame"] th, [data-testid="stDataFrame"] td {{ border-color: {CARD_BORDER} !important; color: {TEXT_MAIN} !important; }}
    .stDataFrame th {{ background: {CARD_BG} !important; color: {TEXT_MAIN} !important; border-color: {CARD_BORDER} !important; }}
    .stDataFrame td {{ background: #0f172a !important; color: {TEXT_MAIN} !important; border-color: {CARD_BORDER} !important; }}
    .stDataFrame tr {{ border-color: {CARD_BORDER} !important; }}
    table {{ border-collapse: collapse; }}
    table th, table td {{ border-bottom: 1px solid {CARD_BORDER} !important; }}
    </style>
    """,
        unsafe_allow_html=True,
    )


def safe_str(val) -> str:
    """Converte valor para string, tratando NaN e None."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    return str(val).strip()


def termo_normalizado(val) -> str:
    """String normalizada para comparação: strip + lower. Evita falsas repetições."""
    return safe_str(val).strip().lower()


def carregar_historico() -> set:
    """Carrega termos já exportados do histórico (todos como string, strip + lower)."""
    if not HISTORICO_PATH.exists():
        return set()
    try:
        df = pd.read_csv(HISTORICO_PATH, encoding="utf-8")
        if "term" not in df.columns:
            return set()
        df["term"] = df["term"].astype(str)
        return set(termo_normalizado(t) for t in df["term"] if termo_normalizado(t))
    except Exception:
        return set()


def guardar_historico(termos_novos: list[str]) -> None:
    """Adiciona os novos termos ao histórico (guardados normalizados: strip + lower)."""
    termos_norm = list(dict.fromkeys(termo_normalizado(t) for t in termos_novos if termo_normalizado(t)))
    if not termos_norm:
        return
    novo_df = pd.DataFrame({"term": termos_norm})
    if HISTORICO_PATH.exists():
        try:
            existente = pd.read_csv(HISTORICO_PATH, encoding="utf-8")
            if "term" in existente.columns:
                existente["term"] = existente["term"].astype(str)
                existente["term"] = existente["term"].apply(termo_normalizado)
                novo_df = pd.concat([existente, novo_df], ignore_index=True)
                novo_df = novo_df.drop_duplicates(subset=["term"], keep="first")
        except Exception:
            pass
    novo_df.to_csv(HISTORICO_PATH, index=False, encoding="utf-8")


def agrupar_tags(row: pd.Series) -> str:
    """Agrupa tag1..tag14 numa única string, sem repetidos e sem nulos."""
    tags = set()
    for col in TAG_COLUMNS:
        if col in row.index:
            val = safe_str(row[col])
            if val:
                tags.add(val)
    return " ".join(sorted(tags))


def verso_html(meaning: str, phrase: str) -> str:
    """Verso do cartão: meaning1 em negrito, linha horizontal, phrase em itálico."""
    meaning = safe_str(meaning)
    phrase = safe_str(phrase)
    parts = []
    if meaning:
        parts.append(f'<div class="verso-significado">{meaning}</div>')
    if phrase:
        parts.append(f'<div class="verso-frase">{phrase}</div>')
    return "\n".join(parts) if parts else ""


def criar_modelo() -> genanki.Model:
    """Modelo genanki com campos Frente, Verso, Tags e CSS tema Midnight."""
    return genanki.Model(
        model_id=MODEL_ID,
        name="Lingqs Frente-Verso",
        fields=[
            {"name": "Frente"},
            {"name": "Verso"},
            {"name": "Tags"},
        ],
        templates=[
            {
                "name": "Cartão 1",
                "qfmt": '<div class="card"><div class="frente">{{Frente}}</div></div>',
                "afmt": '{{FrontSide}}<hr id="answer"><div class="card">{{Verso}}</div>{{#Tags}}<div class="tags">{{Tags}}</div>{{/Tags}}',
            },
        ],
        css=CARD_CSS,
    )


def processar_lingqs(df: pd.DataFrame, historico: set) -> tuple[pd.DataFrame, int, int]:
    """
    Processa o DataFrame: filtra duplicados, monta Frente/Verso/Tags.
    Retorna (df_para_anki, total_encontrados, repetidos).
    """
    if df.empty:
        return pd.DataFrame(), 0, 0

    term_col = None
    for c in ["term", "Term"]:
        if c in df.columns:
            term_col = c
            break
    if term_col is None:
        st.error("O CSV deve ter uma coluna 'term' (ou 'Term').")
        return pd.DataFrame(), len(df), 0

    total = len(df)
    df = df.copy()
    # Garantir coluna term como string e normalizar para comparação (strip + lower)
    df[term_col] = df[term_col].astype(str).replace("nan", "").str.strip()
    df["_term_norm"] = df[term_col].apply(termo_normalizado)

    mask_novos = ~df["_term_norm"].isin(historico)
    df_novos = df[mask_novos].copy()
    repetidos = total - len(df_novos)

    if df_novos.empty:
        return pd.DataFrame(), total, repetidos

    meaning_col = "meaning1" if "meaning1" in df_novos.columns else "meaning"
    phrase_col = "phrase"
    if meaning_col not in df_novos.columns:
        meaning_col = next((c for c in df_novos.columns if "meaning" in c.lower()), None)
    if phrase_col not in df_novos.columns:
        phrase_col = next((c for c in df_novos.columns if "phrase" in c.lower()), None)

    front = df_novos[term_col].apply(safe_str)
    back = df_novos.apply(
        lambda row: verso_html(
            row.get(meaning_col, "") if meaning_col else "",
            row.get(phrase_col, "") if phrase_col else "",
        ),
        axis=1,
    )
    tags = df_novos.apply(agrupar_tags, axis=1)

    df_anki = pd.DataFrame({
        "Frente": front,
        "Verso": back,
        "Tags": tags,
    })

    # Não guardar no histórico aqui; só após o utilizador gerar/descarregar o .apkg
    return df_anki, total, repetidos


def deck_para_bytes(deck: genanki.Deck) -> bytes:
    """Escreve o baralho genanki num ficheiro temporário e devolve os bytes."""
    tmp_path = None
    data = b""
    try:
        with tempfile.NamedTemporaryFile(suffix=".apkg", delete=False) as f:
            tmp_path = f.name
        pkg = genanki.Package(deck)
        pkg.write_to_file(tmp_path)
        with open(tmp_path, "rb") as rf:
            data = rf.read()
    finally:
        if tmp_path and Path(tmp_path).exists():
            Path(tmp_path).unlink(missing_ok=True)
    return data


def construir_baralho_apkg(
    df_anki: pd.DataFrame,
    nome_baralho: str = "Lingqs",
    progress_callback=None,
) -> tuple[genanki.Deck, list[str]]:
    """
    Constrói o baralho genanki. Se progress_callback(current, total) for dado, chama-o em cada nota.
    Retorna (deck, lista de termos para histórico).
    """
    model = criar_modelo()
    deck = genanki.Deck(DECK_ID, nome_baralho)
    total = len(df_anki)
    termos_frente = []

    for i, (_, row) in enumerate(df_anki.iterrows()):
        frente = safe_str(row["Frente"])
        verso = safe_str(row["Verso"])
        tags_str = safe_str(row["Tags"])
        note = genanki.Note(model=model, fields=[frente, verso, tags_str])
        deck.add_note(note)
        termos_frente.append(frente)
        if progress_callback is not None:
            progress_callback(i + 1, total)

    return deck, termos_frente


def main():
    st.set_page_config(page_title="Lingqs → Anki", layout="centered", initial_sidebar_state="expanded")
    inject_app_css()

    # ---------- Cabeçalho limpo ----------
    st.markdown(
        '<p class="saas-title">Lingqs → Anki</p>'
        '<p class="saas-subtitle">Converte o teu CSV em baralho Anki (.apkg) sem duplicados.</p>',
        unsafe_allow_html=True,
    )

    # ---------- Sidebar: Configurações + reset discreto ----------
    with st.sidebar:
        st.markdown(
            '<p style="font-size:1rem; font-weight:600; color:#1e293b; margin-bottom:0.5rem;">⚙️ Configurações</p>',
            unsafe_allow_html=True,
        )
        historico = carregar_historico()
        if historico:
            st.caption(f"📋 {len(historico)} termos no histórico")
            amostra = sorted(historico)[:5]
            for t in amostra:
                st.code(t, language=None)
            if st.button("Limpar histórico", type="secondary", key="limpar_hist"):
                if HISTORICO_PATH.exists():
                    HISTORICO_PATH.unlink()
                st.rerun()
        else:
            st.caption("Nenhum termo no histórico.")
            if HISTORICO_PATH.exists() and st.button("Limpar histórico", type="secondary", key="limpar_hist2"):
                HISTORICO_PATH.unlink()
                st.rerun()

    uploaded = st.file_uploader("Ficheiro CSV (ex.: lingqs.csv)", type=["csv"])

    if uploaded is None:
        st.info("Faz upload do ficheiro lingqs.csv para começar.")
        return

    try:
        df = pd.read_csv(uploaded, encoding="utf-8")
    except Exception as e:
        st.error(f"Erro ao ler o CSV: {e}")
        return

    if df.empty:
        st.warning("O ficheiro está vazio.")
        return

    df_anki, total, repetidos = processar_lingqs(df, historico)

    # ---------- Métricas: 3 mini-cards (Total=Azul, Repetidos=Laranja, Novos=Verde) ----------
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            f'<div class="saas-metric saas-metric-total">'
            f'<div class="saas-metric-icon">📄</div>'
            f'<div class="saas-metric-value">{total}</div>'
            f'<div class="saas-metric-label">Total</div></div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f'<div class="saas-metric saas-metric-repetidos">'
            f'<div class="saas-metric-icon">🔄</div>'
            f'<div class="saas-metric-value">{repetidos}</div>'
            f'<div class="saas-metric-label">Repetidos</div></div>',
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            f'<div class="saas-metric saas-metric-novos">'
            f'<div class="saas-metric-icon">✨</div>'
            f'<div class="saas-metric-value">{len(df_anki)}</div>'
            f'<div class="saas-metric-label">Novos</div></div>',
            unsafe_allow_html=True,
        )

    if df_anki.empty:
        st.info("Não há termos novos. Todos já constam do histórico.")
        return

    nome_baralho = st.text_input("Nome do baralho Anki", value="Lingqs", key="deck_name")

    # ---------- Barra de progresso (fina) + Botão Gerar .apkg (grande, verde esmeralda) ----------
    if st.button("Gerar baralho .apkg", key="gerar_apkg"):
        progress_bar = st.progress(0.0, text="A construir o baralho...")
        counter_placeholder = st.empty()

        def atualizar_progresso(current: int, total_notes: int):
            progress_bar.progress(current / total_notes, text=f"Cartão {current} de {total_notes}")
            counter_placeholder.caption(f"**{current}** / {total_notes} cartões")

        deck, termos_para_historico = construir_baralho_apkg(
            df_anki,
            nome_baralho or "Lingqs",
            progress_callback=atualizar_progresso,
        )
        apkg_bytes = deck_para_bytes(deck)
        progress_bar.progress(1.0, text="Baralho pronto.")
        counter_placeholder.caption(f"**{len(df_anki)}** cartões gerados.")

        if apkg_bytes:
            guardar_historico(termos_para_historico)
            st.balloons()
            st.markdown(
                '<div class="saas-success">✅ Baralho criado. Descarrega o ficheiro abaixo.</div>',
                unsafe_allow_html=True,
            )
            st.download_button(
                label="Descarregar .apkg",
                data=apkg_bytes,
                file_name="lingqs_anki.apkg",
                mime="application/octet-stream",
                key="download_apkg",
            )

    with st.expander("Pré-visualizar primeiras linhas"):
        st.dataframe(
            df_anki[["Frente", "Verso", "Tags"]].head(10),
            use_container_width=True,
            hide_index=True,
        )


if __name__ == "__main__":
    main()
