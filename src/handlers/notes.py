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


def public_note(item):
    return {
        "id": item["note_id"],
        "title": item["title"],
        "content": item["content"],
    }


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
    last_key = result.get("LastEvaluatedKey")

    return {
        "notes": [public_note(item) for item in result.get("Items", [])],
        "next_after": last_key["note_id"] if last_key else None,
    }


def parse_note_body(raw_body):
    try:
        payload = json.loads(raw_body or "")
    except (TypeError, ValueError):
        raise ValueError("Body must be a JSON object") from None

    if not isinstance(payload, dict):
        raise ValueError("Body must be a JSON object")

    title = payload.get("title")
    content = payload.get("content")

    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 120:
        raise ValueError("Title must be 1 to 120 characters")

    if not isinstance(content, str) or not content.strip() or len(content) > 10000:
        raise ValueError("Content must be 1 to 10000 characters and not blank")

    return title.strip(), content


def create_note(user_id, raw_body):
    try:
        title, content = parse_note_body(raw_body)
    except ValueError as error:
        return response(400, {"message": str(error)})

    item = {
        "user_id": user_id,
        "note_id": str(uuid4()),
        "title": title.strip(),
        "content": content,
    }
    get_table().put_item(
        Item=item,
        ConditionExpression="attribute_not_exists(user_id)",
    )

    return response(201, public_note(item))


def get_note(user_id, note_id):
    result = get_table().get_item(
        Key={"user_id": user_id, "note_id": note_id}
    )
    item = result.get("Item")

    if item is None:
        return response(404, {"message": "Note not found"})

    return response(200, public_note(item))


def update_note(user_id, note_id, raw_body):
    try:
        title, content = parse_note_body(raw_body)
    except ValueError as error:
        return response(400, {"message": str(error)})

    table = get_table()
    try:
        result = table.update_item(
            Key={"user_id": user_id, "note_id": note_id},
            UpdateExpression="SET #title = :title, #content = :content",
            ExpressionAttributeNames={"#title": "title", "#content": "content"},
            ExpressionAttributeValues={":title": title, ":content": content},
            ConditionExpression="attribute_exists(user_id)",
            ReturnValues="ALL_NEW",
        )
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return response(404, {"message": "Note not found"})

    return response(200, public_note(result["Attributes"]))


def delete_note(user_id, note_id):
    table = get_table()
    try:
        table.delete_item(
            Key={"user_id": user_id, "note_id": note_id},
            ConditionExpression="attribute_exists(user_id)",
        )
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return response(404, {"message": "Note not found"})

    return {"statusCode": 204, "body": ""}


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

    if route == ("GET", "/notes/{id}"):
        note_id = (event.get("pathParameters") or {}).get("id")
        if not note_id:
            return response(400, {"message": "Note ID is required"})
        return get_note(user_id, note_id)

    if route == ("PUT", "/notes/{id}"):
        note_id = (event.get("pathParameters") or {}).get("id")
        if not note_id:
            return response(400, {"message": "Note ID is required"})
        return update_note(user_id, note_id, event.get("body"))

    if route == ("DELETE", "/notes/{id}"):
        note_id = (event.get("pathParameters") or {}).get("id")
        if not note_id:
            return response(400, {"message": "Note ID is required"})
        return delete_note(user_id, note_id)

    return response(404, {"message": "Route not found"})
