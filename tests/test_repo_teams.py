import repository as repo


class TestTeamExists:
    def test_false_when_empty(self):
        assert repo.team_exists("Oilers") is False

    def test_true_after_create(self):
        repo.create_team("Oilers")
        assert repo.team_exists("Oilers") is True


class TestCreateTeam:
    def test_returns_uuid(self):
        tid = repo.create_team("Oilers")
        assert isinstance(tid, str) and len(tid) == 36


class TestGetTeam:
    def test_existing(self):
        repo.create_team("Oilers")
        t = repo.get_team("Oilers")
        assert t is not None
        assert t["team_name"] == "Oilers"
        assert "team_id" in t

    def test_missing(self):
        assert repo.get_team("Nope") is None


class TestGetAllTeams:
    def test_empty(self):
        assert repo.get_all_teams() == []

    def test_multiple(self):
        repo.create_team("A")
        repo.create_team("B")
        names = {t["team_name"] for t in repo.get_all_teams()}
        assert names == {"A", "B"}


class TestRenameTeam:
    def test_rename(self):
        repo.create_team("Old")
        repo.rename_team("Old", "New")
        assert repo.team_exists("New") is True
        assert repo.team_exists("Old") is False


class TestDeleteTeam:
    def test_delete(self):
        repo.create_team("Oilers")
        repo.delete_team("Oilers")
        assert repo.team_exists("Oilers") is False

    def test_cascade_deletes_players(self):
        repo.create_team("Oilers")
        repo.add_player("Oilers", "Wayne", 30, 6.0, 185.0, 99)
        repo.delete_team("Oilers")
        assert repo.get_players("Oilers") == []


class TestTransactionRollback:
    def test_rollback_on_error(self):
        repo.create_team("Oilers")
        try:
            with repo._transaction() as conn:
                conn.execute("INSERT INTO teams (team_id, team_name) VALUES ('x', 'Bad')")
                raise ValueError("force rollback")
        except ValueError:
            pass
        assert repo.team_exists("Bad") is False
