# Turkish Proverbs API

[![CI](https://github.com/ahmttyrlmz/turkish-proverbs-api/actions/workflows/ci.yml/badge.svg)](https://github.com/ahmttyrlmz/turkish-proverbs-api/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A REST API that provides Turkish proverbs together with their literal translations, English equivalents and explanations of their meaning.

Proverbs carry a great deal of cultural context and rarely translate word for word. Each entry in this dataset therefore contains three layers: what the proverb literally says, the closest English proverb (where one exists), and what it actually means.

```json
{
  "id": 5,
  "turkish": "Ayağını yorganına göre uzat.",
  "literal": "Stretch your legs according to your quilt.",
  "english_equivalent": "Cut your coat according to your cloth.",
  "meaning": "Live within your means.",
  "tags": ["money", "wisdom"]
}
```

## Features

- Search across Turkish and English text, with words in any order
- Accent-insensitive search: `sukut` finds *sükût*, so no Turkish keyboard is needed
- Filtering by tag and by whether an English equivalent exists
- Random proverb endpoint, optionally limited to a tag
- Interactive documentation generated with OpenAPI
- Tests, linting and a Docker build that run on every push

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/proverbs` | List and search proverbs (`q`, `tag`, `has_equivalent`, `limit`, `offset`) |
| GET | `/proverbs/{id}` | Get a single proverb |
| GET | `/proverbs/random` | Get a random proverb (`tag` optional) |
| GET | `/tags` | List all tags with the number of proverbs in each |
| GET | `/health` | Health check |

Examples:

```bash
curl "http://localhost:8000/proverbs?q=friend"
curl "http://localhost:8000/proverbs?tag=patience&limit=5"
curl "http://localhost:8000/proverbs/random"
```

## Running locally

With Python 3.10 or newer:

```bash
git clone https://github.com/ahmttyrlmz/turkish-proverbs-api.git
cd turkish-proverbs-api
pip install -r requirements.txt
uvicorn app.main:app --reload
```

With Docker:

```bash
docker build -t turkish-proverbs-api .
docker run -p 8000:8000 turkish-proverbs-api
```

The interactive documentation is then available at <http://localhost:8000/docs>.

## Project structure

```text
app/
├── main.py           API routes
├── models.py         response schemas (Pydantic)
├── repository.py     data loading, search and filtering
└── data/
    └── proverbs.json the dataset
tests/
└── test_api.py       endpoint and dataset tests
```

## Design decisions

- **FastAPI and Pydantic** provide request validation and generate the OpenAPI documentation from the same type hints, so the documentation cannot drift from the code.
- **A JSON file instead of a database.** The dataset is small and read-only, so it is loaded into memory at startup. The repository class isolates data access, which means a database could replace the file without changing the routes.
- **Search normalisation.** Text is lowercased using Turkish rules (`I` → `ı`, `İ` → `i`) and diacritics are removed before matching.
- **The dataset is tested.** A test verifies that every entry is valid, that identifiers are unique and sequential, and that no proverb appears twice.

## Running the tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Dataset scope

The initial dataset contains 30 entries. Literal translations and explanations are editorial interpretations; English equivalents are approximate. Individual reference sources have not yet been recorded. Contributions should include verifiable references and avoid copying copyrighted dictionary definitions.

## Contributing

New proverbs are welcome. Add an entry to `app/data/proverbs.json` with the next available `id`, fill in every field (use `null` for `english_equivalent` if there is no real equivalent), and run `pytest` before opening a pull request.

## License

[MIT](LICENSE)
