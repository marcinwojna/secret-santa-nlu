# Oficjalny, odchudzony obraz bazowy - mniejszy i z mniejsza powierzchnia ataku niz pelny python:3
FROM python:3.13-slim

# Brak plikow .pyc i niebuforowane logi - wygodniejsza diagnostyka kontenera
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000

WORKDIR /app

# Zaleznosci kopiujemy osobno, zeby warstwa z pip trafila do cache
# i nie byla przebudowywana przy kazdej zmianie kodu
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Tylko to, co potrzebne w czasie dzialania - bez testow i historii gita
COPY app/ ./app/
COPY templates/ ./templates/
COPY static/ ./static/
COPY main.py .

# Uzytkownik nieuprzywilejowany: proces w kontenerze nie dziala jako root
RUN useradd --create-home --uid 10001 santa && chown -R santa:santa /app
USER santa

EXPOSE 5000

# Docker sam sprawdza, czy aplikacja odpowiada
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/health').status==200 else 1)"

CMD ["python", "main.py"]
