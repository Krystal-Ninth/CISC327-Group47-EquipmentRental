# Equipment Rental Management (ERM)

A small Flask REST API for tracking equipment, renters, and rentals. Data is
stored **in memory** (plain Python objects, no database) and is reset every
time the app restarts — this project is meant to run before you've covered
databases.

## Setup

Use Python 3.10 or newer. For E2E tests, install Playwright and its Chromium
browser. For Docker, install Docker Desktop on Windows/macOS or Docker Engine
on Linux and start the engine. Port 5000 must be available.

Run the commands below from the `equipment-rental-management` folder.

Create and activate a virtual environment on Windows PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS/Linux, activate it with `source .venv/bin/activate`.

Install dependencies and Chromium, then start the local application.

```bash
python -m pip install -r requirements.txt
python -m pip install pytest-playwright
python -m playwright install chromium
python run.py
```

The API runs at `http://127.0.0.1:5000`.

## Web UI

Open `http://127.0.0.1:5000/` in a browser for a basic HTML front end (plain
forms and tables, no JavaScript) to add/delete equipment and renters, and
check equipment in/out:

| Page | Path |
|---|---|
| Home | `/` |
| Equipment | `/ui/equipment` |
| Renters | `/ui/renters` |
| Rentals | `/ui/rentals` |

This UI is separate from the JSON API below — it's there so you can see the
app working without a REST client, and calls the same in-memory store.

## Entities

- **Equipment**: `id, name, category, total_units, available_units`
- **Renter**: `id, name, email, membership_date`
- **Rental**: `id, equipment_id, renter_id, rental_date, due_date, return_date`

## JSON API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/equipment` | List all equipment |
| POST | `/equipment` | Add an equipment item |
| GET | `/equipment/<id>` | Get one equipment item |
| PUT | `/equipment/<id>` | Update an equipment item |
| DELETE | `/equipment/<id>` | Delete an equipment item |
| GET | `/renters` | List all renters |
| POST | `/renters` | Create a renter |
| GET | `/renters/<id>` | Get one renter |
| PUT | `/renters/<id>` | Update a renter |
| DELETE | `/renters/<id>` | Delete a renter |
| POST | `/rentals` | Check out equipment (`equipment_id`, `renter_id`) Returns 400 if item is out-of-service or lacks available units.|
| PUT | `/rentals/<id>/return` | Return rented equipment and attempt a simulated confirmation to the renter |
| GET | `/rentals?renter_id=&equipment_id=` | Look up rentals |
| GET | `/reports/current-rentals` | List all unreturned rentals, including overdue rentals |
| GET | `/reports/overdue-rentals` | List unreturned rentals whose due date is before today |

The current-rentals report excludes returned rentals and returns an empty list when no rentals are active.
The overdue-rentals report excludes returned rentals and rentals due today or later. It returns an empty list when no rentals are overdue. Overdue status is checked by date because the current model does not store a due time.

After a successful API return, `X-Return-Notification` is `sent` if the
simulator recorded the confirmation, or `not-sent` if it failed or there was
no renter record. The return remains successful in either case.

## Tests

Run the existing API and application tests with the virtual environment active.

```bash
python -m pytest tests --ignore=tests/e2e
```

## Browser E2E tests

Keep the local Flask server running in one terminal. Open a second terminal
in the project folder, activate the virtual environment, and run the browser
tests against `http://localhost:5000`.

```bash
python -m pytest tests/e2e -v --headed
```

The tests use Chromium to interact with the web forms and check the results
on the pages. Each test creates its own data. Record the browser automation
and the terminal results together for the assignment screen recording.

## Docker

Run these commands from the project folder containing `Dockerfile` and
`requirements.txt`. Stop the local Flask server with Ctrl+C before starting
the container so port 5000 is free.

Build the image and run the container.

```bash
docker --version
docker build -t cisc327-a4 .
docker run --rm --name cisc327-a4 -p 5000:5000 cisc327-a4
```

The application listens on `0.0.0.0:5000` inside the container. The port
mapping makes the HTML interface available at `http://localhost:5000/` on
the host. Open the Equipment, Renters, or Rentals page to verify access.

In a second terminal, check the running container and run the same E2E
tests from the project folder with the host virtual environment active.

```bash
docker ps --filter name=cisc327-a4
python -m pytest tests/e2e -v --headed
```

Compare the results with the local Flask run and save the terminal results
and Docker build/run screenshots for the report.

Stop the container from another terminal when finished.

```bash
docker stop cisc327-a4
```

The `--rm` option removes the container after it stops. All application data
is stored in memory and is lost when the application or container stops or
restarts. A new container starts with empty data.

