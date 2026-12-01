import json

NOTES_ROUTES = {
    ("GET", "/notes"),
    ("POST", "/notes"),
    ("GET", "/notes/{id}"),
    ("PUT", "/notes/{id}"),
    ("DELETE", "/notes/{id}"),
}


def response(status_code, message):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"message": message}),
    }


def lambda_handler(event, context):
    request_context = event.get("requestContext") or {}
    authorizer = request_context.get("authorizer") or {}
    claims = authorizer.get("claims") or {}
    user_id = claims.get("sub")

    if not user_id:
        return response(401, "Unauthorized")

    route = (event.get("httpMethod"), event.get("resource"))
    if route not in NOTES_ROUTES:
        return response(404, "Route not found")

    return response(501, "Notes operation not implemented yet")
