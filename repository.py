import sqlite3
import uuid
from contextlib import contextmanager

DB_PATH = "hockey.db"


def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def _transaction():
    conn = _get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with _transaction() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS teams (
                team_id   TEXT PRIMARY KEY,
                team_name TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS players (
                player_id TEXT PRIMARY KEY,
                team_id   TEXT NOT NULL,
                name      TEXT NOT NULL,
                age       INTEGER NOT NULL,
                height    REAL NOT NULL,
                weight    REAL NOT NULL,
                number    INTEGER NOT NULL,
                FOREIGN KEY (team_id) REFERENCES teams(team_id)
                    ON DELETE CASCADE
            )
            """
        )


# --- Team operations ---

def _get_team_id(conn: sqlite3.Connection, team_name: str) -> str | None:
    row = conn.execute(
        "SELECT team_id FROM teams WHERE team_name = ?", (team_name,)
    ).fetchone()
    return row["team_id"] if row else None


def team_exists(team_name: str) -> bool:
    with _transaction() as conn:
        return _get_team_id(conn, team_name) is not None


def create_team(team_name: str) -> str:
    team_id = str(uuid.uuid4())
    with _transaction() as conn:
        conn.execute(
            "INSERT INTO teams (team_id, team_name) VALUES (?, ?)",
            (team_id, team_name),
        )
    return team_id


def get_team(team_name: str) -> dict | None:
    with _transaction() as conn:
        row = conn.execute(
            "SELECT team_id, team_name FROM teams WHERE team_name = ?",
            (team_name,),
        ).fetchone()
        return {"team_id": row["team_id"], "team_name": row["team_name"]} if row else None


def get_all_teams() -> list[dict]:
    with _transaction() as conn:
        rows = conn.execute("SELECT team_id, team_name FROM teams").fetchall()
        return [{"team_id": r["team_id"], "team_name": r["team_name"]} for r in rows]


def rename_team(team_name: str, new_name: str) -> None:
    with _transaction() as conn:
        conn.execute(
            "UPDATE teams SET team_name = ? WHERE team_name = ?",
            (new_name, team_name),
        )


def delete_team(team_name: str) -> None:
    with _transaction() as conn:
        conn.execute("DELETE FROM teams WHERE team_name = ?", (team_name,))


# --- Player operations ---

def _row_to_player_dict(row: sqlite3.Row) -> dict:
    return {
        "player_id": row["player_id"],
        "name": row["name"],
        "age": row["age"],
        "height": row["height"],
        "weight": row["weight"],
        "number": row["number"],
    }


def get_players(team_name: str) -> list[dict]:
    with _transaction() as conn:
        team_id = _get_team_id(conn, team_name)
        if team_id is None:
            return []
        rows = conn.execute(
            "SELECT * FROM players WHERE team_id = ?", (team_id,)
        ).fetchall()
        return [_row_to_player_dict(r) for r in rows]


def get_player(team_name: str, player_id: str) -> dict | None:
    with _transaction() as conn:
        team_id = _get_team_id(conn, team_name)
        if team_id is None:
            return None
        row = conn.execute(
            "SELECT * FROM players WHERE team_id = ? AND player_id = ?",
            (team_id, player_id),
        ).fetchone()
        return _row_to_player_dict(row) if row else None


def add_player(team_name: str, name: str, age: int, height: float, weight: float, number: int) -> dict:
    player_id = str(uuid.uuid4())
    with _transaction() as conn:
        team_id = _get_team_id(conn, team_name)
        conn.execute(
            """
            INSERT INTO players (player_id, team_id, name, age, height, weight, number)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (player_id, team_id, name, age, height, weight, number),
        )
    return {
        "player_id": player_id,
        "name": name,
        "age": age,
        "height": height,
        "weight": weight,
        "number": number,
    }


def update_player(team_name: str, player_id: str, name: str, age: int, height: float, weight: float, number: int) -> dict | None:
    with _transaction() as conn:
        team_id = _get_team_id(conn, team_name)
        if team_id is None:
            return None
        cur = conn.execute(
            """
            UPDATE players
               SET name = ?, age = ?, height = ?, weight = ?, number = ?
             WHERE team_id = ? AND player_id = ?
            """,
            (name, age, height, weight, number, team_id, player_id),
        )
        if cur.rowcount == 0:
            return None
    return {
        "player_id": player_id,
        "name": name,
        "age": age,
        "height": height,
        "weight": weight,
        "number": number,
    }


def delete_player(team_name: str, player_id: str) -> bool:
    with _transaction() as conn:
        team_id = _get_team_id(conn, team_name)
        if team_id is None:
            return False
        cur = conn.execute(
            "DELETE FROM players WHERE team_id = ? AND player_id = ?",
            (team_id, player_id),
        )
        return cur.rowcount > 0


def player_number_exists(team_name: str, number: int) -> bool:
    with _transaction() as conn:
        team_id = _get_team_id(conn, team_name)
        if team_id is None:
            return False
        row = conn.execute(
            "SELECT 1 FROM players WHERE team_id = ? AND number = ?",
            (team_id, number),
        ).fetchone()
        return row is not None
