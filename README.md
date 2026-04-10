# Hockey Team Tracker

A REST API for managing hockey teams and their players, built with FastAPI and SQLite.

## Project Structure

```
hockeyTracker/
├── main.py               # Application entry point
├── models.py             # Pydantic request/response models
├── teamsController.py    # Route handlers for teams and players
├── repository.py         # SQLite data access layer
├── requirements.txt      # Python dependencies
└── tests/
    ├── conftest.py             # Shared test fixtures
    ├── test_api_teams.py       # API tests for team endpoints
    ├── test_api_players.py     # API tests for player endpoints
    ├── test_repo_teams.py      # Repository tests for team operations
    └── test_repo_players.py    # Repository tests for player operations
```

## Requirements

- Python 3.12+

## Setup

```bash
pip install -r requirements.txt
```

## Running the Server

```bash
python main.py
```

The server starts at `http://localhost:8000`. Interactive API docs are available at `http://localhost:8000/docs`.

## API Endpoints

### Teams

| Method   | Path                | Description                  |
|----------|---------------------|------------------------------|
| `POST`   | `/teams`            | Create a team                |
| `GET`    | `/teams`            | List all teams               |
| `GET`    | `/teams/{team_name}`| Get a team by name           |
| `PUT`    | `/teams/{team_name}`| Update or rename a team      |
| `DELETE` | `/teams/{team_name}`| Delete a team                |

### Players

| Method   | Path                                        | Description            |
|----------|---------------------------------------------|------------------------|
| `POST`   | `/teams/{team_name}/players`                | Add a player           |
| `GET`    | `/teams/{team_name}/players`                | List players on a team |
| `GET`    | `/teams/{team_name}/players/{player_id}`    | Get a player by ID     |
| `PUT`    | `/teams/{team_name}/players/{player_id}`    | Update a player        |
| `DELETE` | `/teams/{team_name}/players/{player_id}`    | Delete a player        |

### Example: Create a Team with Players

```bash
curl -X POST http://localhost:8000/teams \
  -H "Content-Type: application/json" \
  -d '{
    "team_name": "Oilers",
    "players": [
      {"name": "Wayne Gretzky", "age": 30, "height": 6.0, "weight": 185.0, "number": 99}
    ]
  }'
```

### Example: Add a Player

```bash
curl -X POST http://localhost:8000/teams/Oilers/players \
  -H "Content-Type: application/json" \
  -d '{"name": "Mario Lemieux", "age": 28, "height": 6.4, "weight": 230.0, "number": 66}'
```

## Running Tests

```bash
pip install pytest pytest-cov httpx
pytest tests/ -v --cov=. --cov-report=term-missing
```

## Data Storage

Team and player data is persisted in a local SQLite database (`hockey.db`), created automatically on first startup.
