from conftest import client, PLAYER_A, PLAYER_B


class TestStartupEvent:
    def test_startup_initializes_db(self):
        from main import startup
        startup()


class TestCreateTeam:
    def test_create_team_empty(self):
        r = client.post("/teams", json={"team_name": "Oilers"})
        assert r.status_code == 201
        data = r.json()
        assert data["team_name"] == "Oilers"
        assert data["players"] == []
        assert "team_id" in data

    def test_create_team_with_players(self):
        r = client.post("/teams", json={"team_name": "Penguins", "players": [PLAYER_A, PLAYER_B]})
        assert r.status_code == 201
        assert len(r.json()["players"]) == 2

    def test_create_duplicate_team(self):
        client.post("/teams", json={"team_name": "Oilers"})
        r = client.post("/teams", json={"team_name": "Oilers"})
        assert r.status_code == 409


class TestListTeams:
    def test_list_empty(self):
        r = client.get("/teams")
        assert r.status_code == 200
        assert r.json() == []

    def test_list_multiple(self):
        client.post("/teams", json={"team_name": "Oilers"})
        client.post("/teams", json={"team_name": "Flames"})
        r = client.get("/teams")
        assert r.status_code == 200
        names = {t["team_name"] for t in r.json()}
        assert names == {"Oilers", "Flames"}

    def test_list_includes_players(self):
        client.post("/teams", json={"team_name": "Penguins", "players": [PLAYER_A]})
        r = client.get("/teams")
        assert len(r.json()[0]["players"]) == 1


class TestGetTeam:
    def test_get_existing(self):
        client.post("/teams", json={"team_name": "Oilers"})
        r = client.get("/teams/Oilers")
        assert r.status_code == 200
        assert r.json()["team_name"] == "Oilers"

    def test_get_not_found(self):
        r = client.get("/teams/NonExistent")
        assert r.status_code == 404

    def test_build_team_returns_404_when_team_data_none(self):
        from unittest.mock import patch
        with patch("teamsController.repo.team_exists", return_value=True), \
             patch("teamsController.repo.get_team", return_value=None):
            r = client.get("/teams/FakeTeam")
            assert r.status_code == 404


class TestUpdateTeam:
    def test_update_players(self):
        client.post("/teams", json={"team_name": "Oilers", "players": [PLAYER_A]})
        r = client.put("/teams/Oilers", json={"team_name": "Oilers", "players": [PLAYER_B]})
        assert r.status_code == 200
        players = r.json()["players"]
        assert len(players) == 1
        assert players[0]["name"] == "Mario Lemieux"

    def test_rename_team(self):
        client.post("/teams", json={"team_name": "Oilers"})
        r = client.put("/teams/Oilers", json={"team_name": "Edmonton Oilers", "players": []})
        assert r.status_code == 200
        assert r.json()["team_name"] == "Edmonton Oilers"
        assert client.get("/teams/Oilers").status_code == 404

    def test_rename_conflict(self):
        client.post("/teams", json={"team_name": "Oilers"})
        client.post("/teams", json={"team_name": "Flames"})
        r = client.put("/teams/Oilers", json={"team_name": "Flames", "players": []})
        assert r.status_code == 409

    def test_update_not_found(self):
        r = client.put("/teams/Ghost", json={"team_name": "Ghost", "players": []})
        assert r.status_code == 404


class TestDeleteTeam:
    def test_delete_existing(self):
        client.post("/teams", json={"team_name": "Oilers"})
        r = client.delete("/teams/Oilers")
        assert r.status_code == 204
        assert client.get("/teams/Oilers").status_code == 404

    def test_delete_not_found(self):
        r = client.delete("/teams/Ghost")
        assert r.status_code == 404
