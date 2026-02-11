"""
Lingqs → Anki: converte lingqs.csv em baralho Anki (.apkg).
Filtra duplicados via historico_termos.csv. Tema Midnight.

Entry point: executar com streamlit run app_anki.py
"""

from ui import run_app

if __name__ == "__main__":
    run_app()
