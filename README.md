# Практическая работа 7 — FastAPI и SQLite

API добавляет, показывает, изменяет и удаляет записи студентов. SQLite-файл и таблица создаются при запуске, данные сохраняются между запусками.

**Технологии:** Python, FastAPI, Pydantic, Uvicorn, SQLite.

Создание и активация окружения:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

В macOS/Linux используйте `source .venv/bin/activate`.

Запуск сервера:

```sh
uvicorn main:app --reload --port 8001
```

Swagger UI: [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs).
