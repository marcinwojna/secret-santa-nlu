# Secret Santa NLU

![CI](https://github.com/marcinwojna/secret-santa-nlu/actions/workflows/ci.yml/badge.svg)

Projekt demonstracyjny na zajęcia z wirtualizacji i konteneryzacji IT w WSB-NLU. Aplikacja losuje, kto komu wręczy prezent. Celem ćwiczenia jest przejście od kodu i testów do automatycznego budowania i sprawdzania kontenera.

**Konto GitHub studenta** — `marcinwojna` · **Wersja aplikacji** — 1.0.0

## Jak korzystać z aplikacji

1. Wpisz od 3 do 50 fikcyjnych imion, każde w osobnym wierszu. Limit wynosi 30 znaków na imię. Program pomija puste wiersze, usuwa skrajne spacje i odrzuca duplikaty bez względu na wielkość liter.
2. Opcjonalnie wpisz wykluczenia, po jednej parze w wierszu, np. `Ala, Bartek`. Zachowaj pisownię imion z listy. Wykluczenie obowiązuje w obu kierunkach.
3. Kliknij **Losuj pary**. Każdy uczestnik raz wręcza i raz otrzymuje prezent. Organizator widzi wszystkie pary. Aplikacja nie przechowuje wyników w bazie. Ponowienie żądania POST może dać inny wynik.
4. Przy błędnych danych formularz zachowuje wpisy i wyświetla komunikat. Serwer zwraca HTTP 400. Stan usługi i wersję aplikacji można odczytać pod adresem `/health`.

### Jak działa losowanie

Algorytm Sattolo wyznacza jeden cykl obejmujący wszystkich uczestników. Imię z pierwotnej listy jest darczyńcą, a imię z tej samej pozycji po przetasowaniu jest odbiorcą. Dla A, B i C możliwe są oba cykle, A → B → C → A oraz A → C → B → A. Nikt nie losuje siebie.

Jeżeli cykl narusza wykluczenie, program ponawia próbę. Po 200 nieudanych próbach zgłasza błąd. Osiągnięcie limitu nie dowodzi, że rozwiązanie nie istnieje. Możesz powtórzyć losowanie lub zmienić ograniczenia.

## Technologie i wymagania

Do uruchomienia lokalnego potrzebujesz Pythona 3.11 lub nowszego, pip i venv. W CI używany jest Python 3.13. Aplikacja korzysta z Flask 3.1.3 i szablonów Jinja2, a testy z pytest 9.2.0. Wariant kontenerowy wymaga Dockera z obsługą kontenerów Linux. Projekt nie wymaga zewnętrznych kluczy API ani płatnych usług.

## Struktura projektu

| Ścieżka | Zawartość |
|---|---|
| `app/__init__.py`, `app/draw.py`, `app/routes.py` | Wersja, losowanie i obsługa żądań HTTP |
| `templates/`, `static/` | Szablony HTML i arkusz stylów |
| `main.py` | Uruchomienie serwera |
| `tests/` | Testy losowania, cykli i formularza |
| `requirements.txt`, `test_requirements.txt` | Zależności aplikacji i testów |
| `Dockerfile`, `.dockerignore` | Budowanie obrazu i ograniczenie kontekstu |
| `.github/workflows/ci.yml` | Automatyzacja w GitHub Actions |
| `.gitignore`, `docs/aplikacja.png` | Reguły Git i zrzut ekranu |

## Uruchomienie lokalne

W katalogu projektu utwórz i aktywuj środowisko. W Bash wykonaj

```bash
python3 -m venv .venv
source .venv/bin/activate
```

W Windows PowerShell wykonaj

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Następnie w aktywnym środowisku zainstaluj zależności i uruchom aplikację.

```bash
python -m pip install -r requirements.txt -r test_requirements.txt
python main.py
```

Otwórz <http://127.0.0.1:5000>. Aby zatrzymać serwer, naciśnij Ctrl+C.

## Testy automatyczne

W aktywnym środowisku wykonaj `python -m pytest -v`. Zestaw obejmuje **18 przypadków testowych**.

- `tests/test_draw.py` — 7 przypadków sprawdza poprawność par, wykluczenia i walidację imion.
- `tests/test_routes.py` — 5 przypadków sprawdza formularz, identyfikator studenta, odpowiedzi HTTP i stan usługi.
- `tests/test_cycles.py` — 6 przypadków sprawdza wszystkie możliwe wybory indeksów dla grup od 3 do 6 osób, ponowienie losowania oraz limit 200 prób. Bez wykluczeń liczby różnych cykli powinny wynieść kolejno 2, 6, 24 i 120.

## Budowanie obrazu i uruchamianie kontenera

```bash
docker build -t secret-santa-nlu:v1 .
docker run -d --name secret-santa-nlu -p 127.0.0.1:8080:5000 secret-santa-nlu:v1
docker ps
docker logs secret-santa-nlu
docker stats --no-stream secret-santa-nlu
docker inspect secret-santa-nlu
```

Otwórz <http://127.0.0.1:8080> i sprawdź <http://127.0.0.1:8080/health>. Obraz używa `python:3.13-slim`. Proces działa jako użytkownik `santa` z UID 10001. Instrukcja `HEALTHCHECK` sprawdza odpowiedź usługi.

### Zatrzymanie i usunięcie kontenera

```bash
docker stop secret-santa-nlu
docker rm secret-santa-nlu
```

## GitHub Actions

Po wysłaniu zmian do `main` oraz dla pull requestów kierowanych do `main` GitHub uruchamia zadanie `build-and-test` na `ubuntu-latest`. Workflow ma uprawnienie `contents: read`.

1. `actions/checkout@v5` pobiera kod.
2. `actions/setup-python@v6` przygotowuje Python 3.13.
3. pip instaluje zależności z obu plików wymagań.
4. pytest uruchamia testy. Błąd powoduje pominięcie budowania obrazu, startu kontenera i kontroli HTTP.
5. Docker buduje obraz `secret-santa-nlu:ci` bez publikacji w rejestrze.
6. Kontener `santa-ci` udostępnia port 8080. Skrypt wykonuje do 15 prób połączenia z `/health`.
7. curl pobiera odpowiedź JSON oraz stronę główną. grep wyszukuje identyfikator `marcinwojna`.
8. Krok z warunkiem `always()` wypisuje logi, próbuje usunąć kontener i wyświetla wynik zadania.

W [eksperymencie B4](https://github.com/marcinwojna/secret-santa-nlu/pull/1) zmiana oczekiwanego kodu HTTP z 200 na 201 spowodowała [błąd testu](https://github.com/marcinwojna/secret-santa-nlu/actions/runs/53157176724). Po przywróceniu 200 [cały proces zakończył się sukcesem](https://github.com/marcinwojna/secret-santa-nlu/actions/runs/53157340712). Wtedy zestaw obejmował 12 testów.

## Zrzut ekranu aplikacji

![Wynik losowania dla sześciu osób z wykluczeniem Ala i Bartek](docs/aplikacja.png)

## Wykorzystanie AI

Student wybrał temat, zaproponował sprawdzanie imion i duplikatów oraz zweryfikował działanie aplikacji. Claude pomógł przygotować pierwotny kod, testy, konfigurację Dockera i CI. ChatGPT pomógł przeprowadzić eksperyment B4, zdiagnozować ograniczenie losowania, poprawić algorytm i uzupełnić testy oraz dokumentację.
