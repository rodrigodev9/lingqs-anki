"""
Interface Streamlit: cabeçalho, sidebar, métricas, upload, botões e feedback.
"""

import pandas as pd
import streamlit as st

from config import HISTORICO_PATH, get_streamlit_css
from anki_deck import construir_baralho_apkg, deck_para_bytes
from historico import carregar_historico, guardar_historico, limpar_historico
from processamento import processar_lingqs


def inject_app_css() -> None:
    """Injeta o CSS do tema Midnight na página."""
    st.markdown(get_streamlit_css(), unsafe_allow_html=True)


def render_header() -> None:
    """Cabeçalho da aplicação."""
    st.markdown(
        '<p class="saas-title">Lingqs → Anki</p>'
        '<p class="saas-subtitle">Converte o teu CSV em baralho Anki (.apkg) sem duplicados.</p>',
        unsafe_allow_html=True,
    )


def render_sidebar() -> set[str]:
    """
    Barra lateral: configurações e histórico.
    Retorna o set de termos já no histórico (para usar no processamento).
    """
    with st.sidebar:
        st.markdown(
            '<p style="font-size:1rem; font-weight:600; color:#e2e8f0; margin-bottom:0.5rem;">⚙️ Configurações</p>',
            unsafe_allow_html=True,
        )
        historico = carregar_historico()
        if historico:
            st.caption(f"📋 {len(historico)} termos no histórico")
            for t in sorted(historico)[:5]:
                st.code(t, language=None)
            if st.button("Limpar histórico", type="secondary", key="limpar_hist"):
                limpar_historico()
                st.rerun()
        else:
            st.caption("Nenhum termo no histórico.")
            if HISTORICO_PATH.exists() and st.button("Limpar histórico", type="secondary", key="limpar_hist2"):
                limpar_historico()
                st.rerun()
    return historico


def render_metrics(total: int, repetidos: int, novos: int) -> None:
    """Três mini-cards de métricas: Total, Repetidos, Novos."""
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
            f'<div class="saas-metric-value">{novos}</div>'
            f'<div class="saas-metric-label">Novos</div></div>',
            unsafe_allow_html=True,
        )


def run_app() -> None:
    """Fluxo principal da aplicação Streamlit."""
    st.set_page_config(
        page_title="Lingqs → Anki",
        layout="centered",
        initial_sidebar_state="expanded",
    )
    inject_app_css()
    render_header()

    historico = render_sidebar()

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

    try:
        df_anki, total, repetidos = processar_lingqs(df, historico)
    except ValueError as e:
        st.error(str(e))
        return

    render_metrics(total, repetidos, len(df_anki))

    if df_anki.empty:
        st.info("Não há termos novos. Todos já constam do histórico.")
        return

    nome_baralho = st.text_input("Nome do baralho Anki", value="Lingqs", key="deck_name")

    if st.button("Gerar baralho .apkg", key="gerar_apkg"):
        progress_bar = st.progress(0.0, text="A construir o baralho...")
        counter_placeholder = st.empty()

        def atualizar_progresso(current: int, total_notes: int) -> None:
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
