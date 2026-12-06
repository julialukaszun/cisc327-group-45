# Library Management System (LMS)

A small Flask REST API for tracking books, members, and loans. Data is stored
**in memory** (plain Python objects, no database) and is reset every time the
app restarts. This project is meant to run before you've covered databases.

## Prerequisites

- Python 3.10 or newer
- Docker Desktop (Windows/macOS) or Docker Engine (Linux), only needed to run the container
- Playwright and Chromium, only needed to run the E2E tests (installed below)

## Setup

Run these from the `library-management/` folder:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python run.py
```

The app runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete books and members, and check
books in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Books | `/ui/books` |
| Members | `/ui/members` |
| Loans | `/ui/loans` |

This UI is separate from the JSON API below. It's there so you can see the
app working without a REST client, and it uses the same in-memory store.

## Entities

- **Book**: `id, title, author, isbn, total_copies, available_copies`
- **Member**: `id, name, email, membership_date`
- **Loan**: `id, book_id, member_id, loan_date, due_date, return_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/books` | List all books (searches by book id, ISBN, title and author) |
| POST | `/books` | Create a book |
| GET | `/books/<id>` | Get one book |
| PUT | `/books/<id>` | Update a book |
| DELETE | `/books/<id>` | Delete a book |
| GET | `/members` | List all members (searches by member id, member name and member email) |
| POST | `/members` | Create a member |
| GET | `/members/<id>` | Get one member |
| PUT | `/members/<id>` | Update a member |
| DELETE | `/members/<id>` | Delete a member |
| GET | `/backup` | Get the latest persistent backup of books and members |
| POST | `/backup` | Create or refresh the persistent backup of books and members |
| POST | `/loans` | Check out a book (`book_id`, `member_id`). Also sends a loan confirmation notification; the response includes `notification_sent` (`true` or `false`) |
| PUT | `/loans/<id>/return` | Return a loaned book |
| PUT | `/loans/<id>/renew` | Renew a loan |
| GET | `/loans/<id>/fine` | Get the fine for a loan |
| GET | `/loans?member_id=&book_id=` | Look up loans |

Note about backups:
The latest books and members backup is stored as JSON at `instance/backup.json`.
API requests that create, update, or delete books or members automatically refresh it.
`POST /backup` also refreshes it on demand.

## Notifications

When a book is checked out through `POST /loans`, the app calls
`send_notification()` from `notification_service.py` (a simulated service; no
real emails are sent). A confirmation is sent only if the member exists and has
an email address. If the notification fails, the loan is still created, the
failure is logged, the response contains `"notification_sent": false`, and the
notification is not retried. Checkouts made through the web UI form do not send
notifications.

## Tests

Unit and integration tests (these do not need a running server):

```bash
python -m pytest --ignore=tests/e2e
```

With coverage (CI requires at least 90% line coverage of `app/`):

```bash
python -m pytest --ignore=tests/e2e --cov=app --cov-report=term-missing --cov-fail-under=90
```

Always use `python -m pytest`, not plain `pytest`.

## End-to-end (E2E) tests

The E2E tests use Playwright to drive a real Chromium browser through the web
UI. They need the app running at `http://127.0.0.1:5000`, either locally or in
Docker.

1. Start the app in one terminal, using **either** option:
   - locally: `python run.py`
   - in Docker: see the next section
2. In a second terminal, with the virtual environment active, run:

```bash
python -m pytest tests/e2e -v --headed
```

`--headed` lets you watch the browser. Leave it off to run without a visible
window. Each test creates its own data, so the tests can be rerun without
restarting the app. The same tests, unchanged, are used for both local and
Docker runs.

## Docker

The image packages the same in-memory Flask app. The container listens on
`0.0.0.0` and **exposes port 5000**.

Run these from the `library-management/` folder (next to the `Dockerfile`):

```bash
# build the image
docker build -t cisc327-a4 .

# run the container (the app is then available at http://127.0.0.1:5000)
docker run --rm -p 5000:5000 cisc327-a4
```

To stop the container, press `Ctrl+C` in the terminal where it is running, or
run `docker ps` to find its ID and then `docker stop <container id>` from another terminal.

Notes:

- Port 5000 must be free on your machine. Stop any local `python run.py`
  server first. On macOS, turn off AirPlay Receiver (System Settings > General >
  AirDrop & Handoff), because it also uses port 5000.
- **Data is stored in memory and does not persist.** All books, members, and
  loans are lost when the container stops.

### Pull the published image

The image is also available on Docker Hub:

```bash
docker pull sydneyr2510/cisc327-a4:latest
docker run --rm -p 5000:5000 sydneyr2510/cisc327-a4:latest
```