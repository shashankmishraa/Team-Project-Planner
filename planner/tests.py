import json
import tempfile

from django.test import TestCase

from planner.board_manager import BoardManager
from planner.serializers import BusinessRuleError, NotFoundError, ValidationError
from planner.storage import FileStorage
from planner.team_manager import TeamManager
from planner.user_manager import UserManager


class PlannerManagersTestCase(TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.storage = FileStorage(db_dir=self.temp_dir.name)

        self.user_manager = UserManager()
        self.team_manager = TeamManager()
        self.board_manager = BoardManager()

        self.user_manager.storage = self.storage
        self.team_manager.storage = self.storage
        self.board_manager.storage = self.storage

    def tearDown(self):
        self.temp_dir.cleanup()

    def _create_user(self, name="john", display_name="John"):
        response = self.user_manager.create_user(
            json.dumps({"name": name, "display_name": display_name})
        )
        return json.loads(response)["id"]

    def _create_team(self, admin_id, name="team-1", description="core team"):
        response = self.team_manager.create_team(
            json.dumps({"name": name, "description": description, "admin": admin_id})
        )
        return json.loads(response)["id"]

    def _create_board(self, team_id, name="board-1", description="sprint board"):
        response = self.board_manager.create_board(
            json.dumps({"name": name, "description": description, "team_id": team_id})
        )
        return json.loads(response)["id"]

    def test_full_happy_path_user_team_board_task(self):
        user_id = self._create_user()
        team_id = self._create_team(admin_id=user_id)
        board_id = self._create_board(team_id=team_id)

        task_response = self.board_manager.add_task(
            json.dumps(
                {
                    "title": "setup project",
                    "description": "initialize planner",
                    "user_id": user_id,
                    "board_id": board_id,
                }
            )
        )
        task_id = json.loads(task_response)["id"]
        self.assertTrue(task_id)

        update_response = self.board_manager.update_task_status(
            json.dumps({"id": task_id, "status": "COMPLETE"})
        )
        self.assertEqual(json.loads(update_response)["id"], task_id)

        close_response = self.board_manager.close_board(json.dumps({"id": board_id}))
        self.assertEqual(json.loads(close_response)["id"], board_id)

    def test_user_name_must_be_unique(self):
        self._create_user(name="alice", display_name="Alice One")
        with self.assertRaises(ValidationError):
            self._create_user(name="alice", display_name="Alice Two")

    def test_user_update_cannot_change_name(self):
        user_id = self._create_user(name="locked", display_name="Locked User")
        with self.assertRaises(ValidationError):
            self.user_manager.update_user(
                json.dumps(
                    {
                        "id": user_id,
                        "user": {"name": "new-name", "display_name": "Updated"},
                    }
                )
            )

    def test_team_requires_existing_admin(self):
        with self.assertRaises(NotFoundError):
            self.team_manager.create_team(
                json.dumps(
                    {
                        "name": "ghost-team",
                        "description": "should fail",
                        "admin": "missing-user-id",
                    }
                )
            )

    def test_team_member_cap_50_enforced(self):
        admin_id = self._create_user(name="admin", display_name="Admin")
        team_id = self._create_team(admin_id=admin_id, name="capacity-team")

        user_ids = [admin_id]
        for idx in range(1, 51):
            user_ids.append(self._create_user(name=f"user-{idx}", display_name=f"User {idx}"))

        self.team_manager.add_users_to_team(json.dumps({"id": team_id, "users": user_ids[1:50]}))

        with self.assertRaises(ValidationError):
            self.team_manager.add_users_to_team(json.dumps({"id": team_id, "users": [user_ids[50]]}))

    def test_cannot_remove_team_admin(self):
        admin_id = self._create_user(name="team-admin", display_name="Team Admin")
        team_id = self._create_team(admin_id=admin_id, name="admin-protect-team")

        with self.assertRaises(BusinessRuleError):
            self.team_manager.remove_users_from_team(
                json.dumps({"id": team_id, "users": [admin_id]})
            )

    def test_list_boards_returns_only_open_boards(self):
        admin_id = self._create_user(name="board-filter-user", display_name="Board Filter User")
        team_id = self._create_team(admin_id=admin_id, name="board-filter-team")
        open_board_id = self._create_board(team_id=team_id, name="open-board")
        closed_board_id = self._create_board(team_id=team_id, name="closed-board")

        self.board_manager.close_board(json.dumps({"id": closed_board_id}))

        response = self.board_manager.list_boards(json.dumps({"id": team_id}))
        boards = json.loads(response)

        self.assertEqual(len(boards), 1)
        self.assertEqual(boards[0]["id"], open_board_id)

    def test_task_assignee_must_be_a_team_member(self):
        admin_id = self._create_user(name="member-admin", display_name="Member Admin")
        outsider_id = self._create_user(name="outsider", display_name="Outsider")
        team_id = self._create_team(admin_id=admin_id, name="membership-team")
        board_id = self._create_board(team_id=team_id, name="membership-board")

        with self.assertRaises(BusinessRuleError):
            self.board_manager.add_task(
                json.dumps(
                    {
                        "title": "invalid assignee task",
                        "description": "must fail when assignee is not a member",
                        "user_id": outsider_id,
                        "board_id": board_id,
                    }
                )
            )

    def test_board_name_unique_per_team(self):
        admin_id = self._create_user(name="bob", display_name="Bob")
        team_id = self._create_team(admin_id=admin_id, name="dup-board-team")
        self._create_board(team_id=team_id, name="sprint")
        with self.assertRaises(ValidationError):
            self._create_board(team_id=team_id, name="sprint")

    def test_cannot_add_task_to_closed_board(self):
        admin_id = self._create_user(name="task-user", display_name="Task User")
        team_id = self._create_team(admin_id=admin_id, name="closed-board-team")
        board_id = self._create_board(team_id=team_id, name="closable")

        self.board_manager.close_board(json.dumps({"id": board_id}))

        with self.assertRaises(BusinessRuleError):
            self.board_manager.add_task(
                json.dumps(
                    {
                        "title": "late task",
                        "description": "must fail",
                        "user_id": admin_id,
                        "board_id": board_id,
                    }
                )
            )

    def test_cannot_close_board_with_incomplete_tasks(self):
        admin_id = self._create_user(name="close-user", display_name="Close User")
        team_id = self._create_team(admin_id=admin_id, name="close-rules-team")
        board_id = self._create_board(team_id=team_id, name="close-rules")

        self.board_manager.add_task(
            json.dumps(
                {
                    "title": "incomplete task",
                    "description": "still open",
                    "user_id": admin_id,
                    "board_id": board_id,
                }
            )
        )

        with self.assertRaises(ValidationError):
            self.board_manager.close_board(json.dumps({"id": board_id}))

    def test_json_persistence_files_are_created_in_db_directory(self):
        self._create_user(name="persist-user", display_name="Persist User")
        users_file = self.storage._get_file_path("users")
        self.assertTrue(users_file.exists())

        content = users_file.read_text(encoding="utf-8")
        data = json.loads(content)
        self.assertEqual(len(data), 1)

    def test_empty_string_and_non_string_inputs_are_rejected(self):
        with self.assertRaises(ValidationError):
            self.user_manager.create_user(
                json.dumps({"name": "", "display_name": "Valid Display"})
            )

        with self.assertRaises(ValidationError):
            self.user_manager.create_user(
                json.dumps({"name": 1234, "display_name": "Valid Display"})
            )
