import json
import os
from functools import lru_cache
from uuid import uuid4

NOTES_ROUTES = {
    ("GET", "/notes"),
    ("POST", "/notes"),
    ("GET", "/notes/{id}"),
    ("PUT", "/notes/{id}"),
    ("DELETE", "/notes/{id}"),
}

PAGE_SIZE = 25


def response(status_code, payload):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload),
    }


@lru_cache(maxsize=1)
def get_table():
    import boto3

    return boto3.resource("dynamodb").Table(os.environ["NOTES_TABLE_NAME"])


def list_notes(user_id, after=None):
    query = {
        "KeyConditionExpression": "#owner = :owner",
        "ExpressionAttributeNames": {"#owner": "user_id"},
        "ExpressionAttributeValues": {":owner": user_id},
        "Limit": PAGE_SIZE,
    }

    if after:
        query["ExclusiveStartKey"] = {"user_id": user_id, "note_id": after}

    result = get_table().query(**query)

    notes = [
        {"id": item["note_id"], "title": item["title"], "content": item["content"]}
        for item in result.get("Items", [])
    ]

    last_key = result.get("LastEvaluatedKey")
    return {"notes": notes, "next_after": last_key["note_id"] if last_key else None}


def lambda_handler(event, context):
    request_context = event.get("requestContext") or {}
    authorizer = request_context.get("authorizer") or {}
    claims = authorizer.get("claims") or {}
    user_id = claims.get("sub")

    if not user_id:
        return response(401, {"message": "Unauthorized"})

    route = (event.get("httpMethod"), event.get("resource"))
    if route not in NOTES_ROUTES:
        return response(404, {"message": "Route not found"})

    if route == ("GET", "/notes"):
        params = event.get("queryStringParameters") or {}
        return response(200, list_notes(user_id, params.get("after")))

    if route == ("POST", "/notes"):
        return create_note(user_id, event.get("body"))

    return response(501, {"message": "Notes operation not implemented yet"})
