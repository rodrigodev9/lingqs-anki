"""
Processamento de dados: CSV Lingqs → DataFrame pronto para Anki.
Funções puras (sem dependência do Streamlit).
"""

import pandas as pd

from config import TAG_COLUMNS


def safe_str(val) -> str:
    """Converte valor para string, tratando NaN e None."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    return str(val).strip()


def termo_normalizado(val) -> str:
    """String normalizada para comparação: strip + lower. Evita falsas repetições."""
    return safe_str(val).strip().lower()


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
    """Verso do cartão: meaning em negrito, phrase em itálico (HTML para genanki)."""
    meaning = safe_str(meaning)
    phrase = safe_str(phrase)
    parts = []
    if meaning:
        parts.append(f'<div class="verso-significado">{meaning}</div>')
    if phrase:
        parts.append(f'<div class="verso-frase">{phrase}</div>')
    return "\n".join(parts) if parts else ""


def processar_lingqs(df: pd.DataFrame, historico: set[str]) -> tuple[pd.DataFrame, int, int]:
    """
    Processa o DataFrame Lingqs: filtra duplicados, monta Frente/Verso/Tags.
    Retorna (df_para_anki, total_encontrados, repetidos).
    Levanta ValueError se não existir coluna 'term' ou 'Term'.
    """
    if df.empty:
        return pd.DataFrame(), 0, 0

    term_col = None
    for c in ["term", "Term"]:
        if c in df.columns:
            term_col = c
            break
    if term_col is None:
        raise ValueError("O CSV deve ter uma coluna 'term' (ou 'Term').")

    total = len(df)
    df = df.copy()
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
    return df_anki, total, repetidos
