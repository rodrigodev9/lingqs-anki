"""
Construção do baralho Anki (.apkg) com genanki.
"""

import tempfile
from pathlib import Path

import genanki
import pandas as pd

from config import CARD_CSS, DECK_ID, MODEL_ID
from processamento import safe_str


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
    Constrói o baralho genanki a partir do DataFrame.
    Se progress_callback(current, total) for dado, chama-o em cada nota.
    Retorna (deck, lista de termos para guardar no histórico).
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
