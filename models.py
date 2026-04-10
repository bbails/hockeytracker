from pydantic import BaseModel


class PlayerCreate(BaseModel):
    name: str
    age: int
    height: float
    weight: float
    number: int


class Player(PlayerCreate):
    player_id: str


class TeamCreate(BaseModel):
    team_name: str
    players: list[PlayerCreate] = []


class Team(BaseModel):
    team_id: str
    team_name: str
    players: list[Player] = []
