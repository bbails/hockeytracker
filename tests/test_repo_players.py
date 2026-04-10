import repository as repo


class TestAddPlayer:
    def test_add(self):
        repo.create_team("Oilers")
        p = repo.add_player("Oilers", "Wayne", 30, 6.0, 185.0, 99)
        assert p["name"] == "Wayne"
        assert "player_id" in p


class TestGetPlayers:
    def test_empty(self):
        repo.create_team("Oilers")
        assert repo.get_players("Oilers") == []

    def test_returns_players(self):
        repo.create_team("Oilers")
        repo.add_player("Oilers", "Wayne", 30, 6.0, 185.0, 99)
        ps = repo.get_players("Oilers")
        assert len(ps) == 1

    def test_no_team(self):
        assert repo.get_players("Ghost") == []


class TestGetPlayer:
    def test_found(self):
        repo.create_team("Oilers")
        p = repo.add_player("Oilers", "Wayne", 30, 6.0, 185.0, 99)
        result = repo.get_player("Oilers", p["player_id"])
        assert result is not None
        assert result["number"] == 99

    def test_no_team(self):
        assert repo.get_player("Ghost", "fake") is None

    def test_no_player(self):
        repo.create_team("Oilers")
        assert repo.get_player("Oilers", "fake") is None


class TestUpdatePlayer:
    def test_update(self):
        repo.create_team("Oilers")
        p = repo.add_player("Oilers", "Wayne", 30, 6.0, 185.0, 99)
        result = repo.update_player("Oilers", p["player_id"], "Wayne", 31, 6.0, 185.0, 99)
        assert result is not None
        assert result["age"] == 31

    def test_no_team(self):
        assert repo.update_player("Ghost", "fake", "X", 1, 1.0, 1.0, 1) is None

    def test_no_player(self):
        repo.create_team("Oilers")
        assert repo.update_player("Oilers", "fake", "X", 1, 1.0, 1.0, 1) is None


class TestDeletePlayer:
    def test_delete(self):
        repo.create_team("Oilers")
        p = repo.add_player("Oilers", "Wayne", 30, 6.0, 185.0, 99)
        assert repo.delete_player("Oilers", p["player_id"]) is True
        assert repo.get_player("Oilers", p["player_id"]) is None

    def test_no_team(self):
        assert repo.delete_player("Ghost", "fake") is False

    def test_no_player(self):
        repo.create_team("Oilers")
        assert repo.delete_player("Oilers", "fake") is False


class TestPlayerNumberExists:
    def test_exists(self):
        repo.create_team("Oilers")
        repo.add_player("Oilers", "Wayne", 30, 6.0, 185.0, 99)
        assert repo.player_number_exists("Oilers", 99) is True

    def test_not_exists(self):
        repo.create_team("Oilers")
        assert repo.player_number_exists("Oilers", 99) is False

    def test_no_team(self):
        assert repo.player_number_exists("Ghost", 99) is False
