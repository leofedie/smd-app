\# smd-app



Personal finance ledger for the command line: balances, spending and monthly reports from a CSV file.



\## Run it



&#x20;   uv run ledger balance

&#x20;   uv run ledger spending



\## Roadmap



\- Monthly report of income and spending

\- A database instead of a CSV file

\- A web API and a dashboard



\## Author



leofedie




## Run with Docker

The application uses three Docker Compose services:

- `api`: FastAPI and the Python ledger application.
- `db`: PostgreSQL with a persistent named volume.
- `web`: nginx serving the frontend and forwarding API requests.

### Configuration

Copy `.env.example` to `.env`.

On Windows PowerShell:

    Copy-Item .env.example .env

On Linux or macOS:

    cp .env.example .env

Choose a password in `.env` before the first startup.
Do not commit `.env` to Git.

### Start the application

    docker compose up --build

Open the following addresses:

- Web page: http://localhost:8080
- API: http://localhost:8080/api/accounts

### Import the sample data

In a second terminal, run:

    docker compose exec api ledger import

Only import the CSV once into a new, empty database.

### Stop the application

    docker compose down

The PostgreSQL volume preserves the data between restarts.

### Run automated tests locally

    uv run pytest
    uv run ruff check
    uv run ruff format --check
