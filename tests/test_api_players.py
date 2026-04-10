from conftest import client, PLAYER_A


class TestAddPlayer:
    def test_add_player(self):
        client.post("/teams", json={"team_name": "Oilers"})
        r = client.post("/teams/Oilers/players", json=PLAYER_A)
        assert r.status_code == 201
        data = r.json()
        assert data["name"] == "Wayne Gretzky"
        assert "player_id" in data

    def test_add_player_team_not_found(self):
        r = client.post("/teams/Ghost/players", json=PLAYER_A)
        assert r.status_code == 404

    def test_add_player_duplicate_number(self):
        client.post("/teams", json={"team_name": "Oilers"})
        client.post("/teams/Oilers/players", json=PLAYER_A)
        r = client.post("/teams/Oilers/players", json=PLAYER_A)
        assert r.status_code == 409


class TestListPlayers:
    def test_list_players(self):
        client.post("/teams", json={"team_name": "Oilers"})
        client.post("/teams/Oilers/players", json=PLAYER_A)
        r = client.get("/teams/Oilers/players")
        assert r.status_code == 200
        assert len(r.json()) == 1

    def test_list_players_team_not_found(self):
        r = client.get("/teams/Ghost/players")
        assert r.status_code == 404


class TestGetPlayer:
    def test_get_player(self):
        client.post("/teams", json={"team_name": "Oilers"})
        pid = client.post("/teams/Oilers/players", json=PLAYER_A).json()["player_id"]
        r = client.get(f"/teams/Oilers/players/{pid}")
        assert r.status_code == 200
        assert r.json()["number"] == 99

    def test_get_player_team_not_found(self):
        r = client.get("/teams/Ghost/players/fake-id")
        assert r.status_code == 404

    def test_get_player_not_found(self):
        client.post("/teams", json={"team_name": "Oilers"})
        r = client.get("/teams/Oilers/players/nonexistent-id")
        assert r.status_code == 404


class TestUpdatePlayer:
    def test_update_player(self):
        client.post("/teams", json={"team_name": "Oilers"})
        pid = client.post("/teams/Oilers/players", json=PLAYER_A).json()["player_id"]
        updated = {**PLAYER_A, "age": 31}
        r = client.put(f"/teams/Oilers/players/{pid}", json=updated)
        assert r.status_code == 200
        assert r.json()["age"] == 31
        assert r.json()["player_id"] == pid

    def test_update_player_team_not_found(self):
        r = client.put("/teams/Ghost/players/fake-id", json=PLAYER_A)
        assert r.status_code == 404

    def test_update_player_not_found(self):
        client.post("/teams", json={"team_name": "Oilers"})
        r = client.put("/teams/Oilers/players/nonexistent-id", json=PLAYER_A)
        assert r.status_code == 404


class TestDeletePlayer:
    def test_delete_player(self):
        client.post("/teams", json={"team_name": "Oilers"})
        pid = client.post("/teams/Oilers/players", json=PLAYER_A).json()["player_id"]
        r = client.delete(f"/teams/Oilers/players/{pid}")
        assert r.status_code == 204
        assert client.get(f"/teams/Oilers/players/{pid}").status_code == 404

    def test_delete_player_team_not_found(self):
        r = client.delete("/teams/Ghost/players/fake-id")
        assert r.status_code == 404

    def test_delete_player_not_found(self):
        client.post("/teams", json={"team_name": "Oilers"})
        r = client.delete("/teams/Oilers/players/nonexistent-id")
        assert r.status_code == 404
