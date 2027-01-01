# Secret Santa NLU

![CI](https://github.com/marcinwojna/secret-santa-nlu/actions/workflows/ci.yml/badge.svg)

Aplikacja webowa do losowania par w zabawie Secret Santa, przygotowana jako projekt
zaliczeniowy z przedmiotu **Wirtualizacja i konteneryzacja IT** w WSB-NLU.

- **Konto studenta na GitHubie:** `marcinwojna`
- **Wersja:** v1.0.0

## Cel projektu

Przejscie pelnego, uproszczonego cyklu zycia aplikacji: od kodu zrodlowego,
przez wersjonowanie w Git i testy automatyczne, po konteneryzacje i automatyczne
budowanie obrazu w procesie CI.

## Charakter projektu

Projekt ma charakter **demonstracyjny i edukacyjny**. Nie jest przeznaczony do
zastosowan produkcyjnych. Wszystkie dane uczestnikow wprowadzane w aplikacji sa
fikcyjne, a aplikacja nie zapisuje ich nigdzie trwale - losowanie odbywa sie
w pamieci i znika po odswiezeniu strony. Aplikacja nie korzysta z zewnetrznych
kluczy API ani z platnych uslug.

## Funkcjonalnosci

1. **Losowanie par Secret Santa** - kazdy uczestnik obdarowuje dokladnie jedna
   osobe i sam jest obdarowany raz, przy czym nikt nie moze wylosowac samego siebie.
2. **Wykluczenia par** - mozliwosc wskazania osob, ktore nie moga sie wylosowac
   (np. malzenstwa), wraz z wykryciem sytuacji, w ktorej zadne losowanie nie spelnia
   wszystkich ograniczen.
3. **Walidacja danych wejsciowych** - minimum trzech uczestnikow, unikatowe imiona,
   limit dlugosci imienia, kontrola formatu wykluczen, czytelne komunikaty bledow
   i odpowiedzi HTTP 400.
4. **Endpoint `/health`** - zwraca status aplikacji w formacie JSON; wykorzystywany
   przez `HEALTHCHECK` w obrazie Docker oraz przez workflow CI.

### Jak dziala losowanie

Uklad par to **nieporzadek** (ang. *derangement*) - permutacja bez punktu stalego.
Zamiast losowac w kolko i odrzucac zle wyniki, aplikacja uzywa **algorytmu Sattolo**,
ktory generuje losowy cykl obejmujacy wszystkich uczestnikow. Taki cykl z definicji
nie ma punktu stalego, wiec warunek "nikt nie losuje siebie" jest spelniony zawsze,
a nie tylko statystycznie. Wykluczenia obsluguje ponawianie losowania z limitem prob.

## Wykorzystane technologie

| Technologia | Zastosowanie |
|---|---|
| Python 3.13 | jezyk aplikacji |
| Flask 3.1.3 | serwer i routing |
| Jinja2 | szablony HTML |
| pytest 9.2 | testy automatyczne |
| Docker | konteneryzacja |
| GitHub Actions | proces CI |

## Wymagania systemowe

- Python 3.11 lub nowszy (lokalnie) albo Docker 20.10+ (w kontenerze)
- Okolo 200 MB miejsca na obraz kontenera
- System Linux, macOS lub Windows

## Struktura projektu

```
secret-santa-nlu/
├── app/
│   ├── __init__.py          # numer wersji aplikacji
│   ├── draw.py              # logika losowania i walidacja
│   └── routes.py            # trasy Flask i obsluga formularza
├── templates/
│   ├── base.html            # szablon bazowy, naglowek i stopka
│   └── index.html           # formularz i tabela wynikow
├── static/
│   └── style.css            # arkusz stylow
├── tests/
│   ├── test_draw.py         # testy logiki losowania
│   └── test_routes.py       # testy warstwy webowej
├── .github/workflows/ci.yml # workflow GitHub Actions
├── Dockerfile               # definicja obrazu kontenera
├── .dockerignore            # pliki pomijane przy budowaniu obrazu
├── .gitignore               # pliki pomijane przez Git
├── main.py                  # punkt wejscia aplikacji
├── requirements.txt         # zaleznosci aplikacji
└── test_requirements.txt    # zaleznosci testow
```

## Uruchomienie lokalne

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r test_requirements.txt
PYTHONPATH=. python main.py
```

Aplikacja odpowiada pod adresem <http://127.0.0.1:5000>.

## Testy automatyczne

```bash
PYTHONPATH=. pytest -v
```

Zestaw liczy **12 testow** w dwoch plikach:

- `tests/test_draw.py` - sprawdza, ze przy stu roznych ziarnach generatora nikt nie
  losuje samego siebie, ze kazdy wystepuje dokladnie raz po obu stronach, ze zbyt mala
  liczba uczestnikow i powtorzone imiona sa odrzucane, ze puste wiersze sa pomijane,
  ze wykluczenia sa respektowane i ze niemozliwy uklad wykluczen konczy sie bledem.
- `tests/test_routes.py` - sprawdza endpoint `/health`, obecnosc identyfikatora konta
  studenta na stronie, poprawne losowanie przez formularz oraz kody 400 dla zbyt malej
  liczby uczestnikow i dla zlego formatu wykluczen.

## Budowanie obrazu Docker

```bash
docker build -t secret-santa-nlu:v1 .
```

Obraz opiera sie na `python:3.13-slim`, instaluje zaleznosci w osobnej warstwie
(dzieki czemu zmiana kodu nie wymusza ponownej instalacji), kopiuje wylacznie pliki
potrzebne w czasie dzialania i uruchamia proces jako uzytkownik nieuprzywilejowany
`santa` (UID 10001). Zawiera rowniez instrukcje `HEALTHCHECK` odpytujaca `/health`.

## Uruchamianie i zatrzymywanie kontenera

```bash
# uruchomienie w tle, port tylko na petli zwrotnej
docker run -d --name secret-santa-nlu -p 127.0.0.1:8080:5000 secret-santa-nlu:v1

# podglad
docker ps
docker logs secret-santa-nlu
docker stats --no-stream secret-santa-nlu

# zatrzymanie i usuniecie
docker stop secret-santa-nlu
docker rm secret-santa-nlu
```

Aplikacja w kontenerze odpowiada pod adresem <http://localhost:8080>.

## GitHub Actions

Workflow `.github/workflows/ci.yml` uruchamia sie po kazdym `push` do galezi `main`
oraz przy kazdym pull requescie do `main`. Ma nadane minimalne uprawnienia
(`contents: read`) i nie publikuje obrazu w zadnym rejestrze zewnetrznym.

Kolejne kroki zadania `build-and-test`:

1. **Pobranie kodu zrodlowego** - `actions/checkout@v4`.
2. **Przygotowanie Pythona** - `actions/setup-python@v5` w wersji 3.13.
3. **Instalacja zaleznosci** - aplikacji oraz testow.
4. **Testy automatyczne** - `pytest -v`; niepowodzenie przerywa caly workflow.
5. **Budowanie obrazu Docker** - `docker build`.
6. **Uruchomienie kontenera** - z odpytywaniem `/health` w petli przez 15 sekund,
   zamiast sztywnego `sleep`.
7. **Sprawdzenie dostepnosci aplikacji** - `curl` na `/health` oraz na strone glowna,
   z weryfikacja, ze zawiera identyfikator konta studenta.
8. **Wynik i sprzatanie** - logi kontenera i jego usuniecie; krok wykonuje sie zawsze
   (`if: always()`), takze gdy wczesniejszy etap zakonczyl sie bledem.

## Zrzut ekranu aplikacji

![Secret Santa NLU - wynik losowania](docs/aplikacja.png)

Ekran po losowaniu dla szesciu uczestnikow z jednym wykluczeniem (Ala - Bartek).
Nikt nie wylosowal samego siebie, a kazde imie wystepuje dokladnie raz jako
darczynca i raz jako obdarowany.

## Wykorzystanie AI

Zgodnie z wymaganiami cwiczenia projekt powstal z uzyciem generatywnej sztucznej
inteligencji (Claude). AI przygotowalo kod aplikacji, testy, `Dockerfile`,
`.dockerignore`, workflow CI oraz niniejsza dokumentacje. Rola studenta obejmowala
wybor tematu i zakresu aplikacji, weryfikacje wygenerowanego kodu, uruchomienie
i przetestowanie calosci oraz wprowadzenie wlasnej modyfikacji. Szczegolowe zestawienie
tego, co powstalo z AI, a co samodzielnie, wraz z przykladami propozycji wymagajacych
poprawienia, znajduje sie w sprawozdaniu oddawanym na CloudA.
