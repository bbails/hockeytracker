from fastapi import APIRouter, HTTPException

import repository as repo
from models import Player, PlayerCreate, Team, TeamCreate

router = APIRouter(prefix="/teams", tags=["teams"])


def _require_team(team_name: str):
    if not repo.team_exists(team_name):
        raise HTTPException(status_code=404, detail="Team not found")


def _build_team(team_name: str) -> Team:
    team_data = repo.get_team(team_name)
    if team_data is None:
        raise HTTPException(status_code=404, detail="Team not found")
    players = [Player(**p) for p in repo.get_players(team_name)]
    return Team(team_id=team_data["team_id"], team_name=team_data["team_name"], players=players)


@router.post("", response_model=Team, status_code=201)
def create_team(body: TeamCreate):
    if repo.team_exists(body.team_name):
        raise HTTPException(status_code=409, detail="Team already exists")
    repo.create_team(body.team_name)
    for p in body.players:
        repo.add_player(body.team_name, **p.model_dump())
    return _build_team(body.team_name)


@router.get("", response_model=list[Team])
def list_teams():
    return [
        Team(
            team_id=t["team_id"],
            team_name=t["team_name"],
            players=[Player(**p) for p in repo.get_players(t["team_name"])],
        )
        for t in repo.get_all_teams()
    ]


@router.get("/{team_name}", response_model=Team)
def get_team(team_name: str):
    _require_team(team_name)
    return _build_team(team_name)


@router.put("/{team_name}", response_model=Team)
def update_team(team_name: str, body: TeamCreate):
    _require_team(team_name)
    if body.team_name != team_name:
        if repo.team_exists(body.team_name):
            raise HTTPException(status_code=409, detail="A team with the new name already exists")
        repo.rename_team(team_name, body.team_name)
    # Replace all players: remove old ones, add new
    for p in repo.get_players(body.team_name):
        repo.delete_player(body.team_name, p["player_id"])
    for p in body.players:
        repo.add_player(body.team_name, **p.model_dump())
    return _build_team(body.team_name)


@router.delete("/{team_name}", status_code=204)
def delete_team(team_name: str):
    _require_team(team_name)
    repo.delete_team(team_name)


# --- Player CRUD ---

@router.post("/{team_name}/players", response_model=Player, status_code=201)
def add_player(team_name: str, body: PlayerCreate):
    _require_team(team_name)
    if repo.player_number_exists(team_name, body.number):
        raise HTTPException(status_code=409, detail="Player number already taken on this team")
    data = repo.add_player(team_name, **body.model_dump())
    return Player(**data)


@router.get("/{team_name}/players", response_model=list[Player])
def list_players(team_name: str):
    _require_team(team_name)
    return [Player(**p) for p in repo.get_players(team_name)]


@router.get("/{team_name}/players/{player_id}", response_model=Player)
def get_player(team_name: str, player_id: str):
    _require_team(team_name)
    data = repo.get_player(team_name, player_id)
    if data is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return Player(**data)


@router.put("/{team_name}/players/{player_id}", response_model=Player)
def update_player(team_name: str, player_id: str, body: PlayerCreate):
    _require_team(team_name)
    data = repo.update_player(team_name, player_id, **body.model_dump())
    if data is None:
        raise HTTPException(status_code=404, detail="Player not found")
    return Player(**data)


@router.delete("/{team_name}/players/{player_id}", status_code=204)
def delete_player(team_name: str, player_id: str):
    _require_team(team_name)
    if not repo.delete_player(team_name, player_id):
        raise HTTPException(status_code=404, detail="Player not found")
