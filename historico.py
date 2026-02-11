"""
Gestão do histórico de termos já exportados (anti-duplicados).
"""

import pandas as pd

from config import HISTORICO_PATH
from processamento import termo_normalizado


def carregar_historico() -> set[str]:
    """Carrega termos já exportados do histórico (normalizados: strip + lower)."""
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
    """Adiciona os novos termos ao histórico (guardados normalizados)."""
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


def limpar_historico() -> None:
    """Remove o ficheiro de histórico."""
    if HISTORICO_PATH.exists():
        HISTORICO_PATH.unlink()
