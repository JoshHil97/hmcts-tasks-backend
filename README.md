# HMCTS Task API

This is a small FastAPI application built as part of a technical test.  
Its purpose is to allow caseworkers to create tasks and store them in a database.

The API supports creating a task with the following fields:

- Title (required)
- Description (optional)
- Status (todo, in_progress, done)
- Due date and time

A successful request returns the newly created task, including its ID and creation timestamp.

The application uses SQLite via SQLModel for persistence and includes basic request validation, error handling, and unit tests.

---

## Requirements

- Python 3.10+
- pip
- virtualenv (optional but recommended)

---

## Installation

1. Create and activate a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install fastapi "uvicorn[standard]" sqlmodel pytest
   ```

---

## Running the application

Start the development server:

```bash
uvicorn main:app --reload --port 8000
```

The interactive API documentation is available at:

```
http://127.0.0.1:8000/docs
```

---

## Running the tests

```bash
python -m pytest
```

All tests are located in the `tests/` directory.

---

## Project Structure

```
hmcts-tasks-backend/
│
├── main.py               # FastAPI application
├── tasks.db              # SQLite database (auto-created)
├── tests/
│    └── test_tasks.py    # Unit tests
└── README.md
```

---

## Notes

- This project intentionally includes only task creation, as the brief did not require full CRUD functionality.
- SQLite was chosen for simplicity, but the application could be adapted to other databases with minimal changes.
