"""Punkt wejscia aplikacji Secret Santa NLU."""
import os

from app.routes import utworz_aplikacje

aplikacja = utworz_aplikacje()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    aplikacja.run(host="0.0.0.0", port=port)
