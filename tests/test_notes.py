import unittest
from unittest.mock import Mock, patch

from src.handlers import notes


class NotesHandlerTests(unittest.TestCase):
    def test_missing_identity_does_not_query_dynamodb(self):
        event = {"httpMethod": "GET", "resource": "/notes"}

        with patch.object(notes, "get_table") as get_table:
            result = notes.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 401)
        get_table.assert_not_called()

    def test_single_note_lookup_uses_authenticated_owner(self):
        event = {
            "httpMethod": "GET",
            "resource": "/notes/{id}",
            "pathParameters": {"id": "note-01"},
            "queryStringParameters": {"user_id": "user-a"},
            "requestContext": {"authorizer": {"claims": {"sub": "user-b"}}},
        }
        table = Mock()
        table.get_item.return_value = {}

        with patch.object(notes, "get_table", return_value=table):
            result = notes.lambda_handler(event, None)

        self.assertEqual(result["statusCode"], 404)
        table.get_item.assert_called_once_with(
            Key={"user_id": "user-b", "note_id": "note-01"}
        )
