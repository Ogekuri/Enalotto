#!/usr/bin/env python3
## @file pushover.py
# @brief Pushover delivery of the `execute` notification.
# @details Posts one form-encoded HTTPS request to the hardcoded Pushover
#          messages endpoint carrying the credentials and priority read
#          from the configuration (REQ-072, CTN-015). Transport failures,
#          timeouts, HTTP errors, unparsable responses, and JSON `status`
#          values other than 1 raise `PushoverError` carrying the
#          encountered reason (REQ-074).
import http.client
import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

## @brief Pushover messages API endpoint (REQ-072, CTN-015).
PUSHOVER_ENDPOINT: str = "https://api.pushover.net/1/messages.json"

## @brief Pushover response `status` value reporting acceptance (REQ-074).
_ACCEPTED_STATUS: int = 1

## @brief Hardcoded HTTPS timeout of the Pushover request in seconds
#        (CTN-015).
HTTP_TIMEOUT_SECONDS: int = 10
## @brief Maximum body characters quoted from a rejected response.
_DETAIL_LIMIT: int = 200

## @brief Transport failures converted into `PushoverError`.
_TRANSPORT_ERRORS: tuple[type[BaseException], ...] = (
    urllib.error.URLError,
    TimeoutError,
    OSError,
    http.client.HTTPException,
)


@dataclass(frozen=True)
class Credentials:
    """@brief Pushover delivery credentials and priority (REQ-053)."""

    ## @brief Pushover application API token (REQ-054).
    token: str
    ## @brief Pushover user or group key (REQ-054).
    user: str
    ## @brief Pushover message priority token (REQ-055).
    priority: str


class PushoverError(Exception):
    """@brief Pushover delivery failure carrying a user-facing diagnostic."""


def build_form(credentials: Credentials, title: str, message: str) -> bytes:
    """@brief Encode the notification fields as a form-urlencoded body.

    @details Field order follows REQ-072: `token`, `user`, `title`,
             `message`, `priority`; values are percent-encoded so any
             text is transmitted verbatim.
    @param credentials {Credentials} Token, user key, and priority.
    @param title {str} Notification title.
    @param message {str} Notification message body.
    @return {bytes} ASCII `application/x-www-form-urlencoded` body.
    @satisfies REQ-072
    """
    return urllib.parse.urlencode(
        {
            "token": credentials.token,
            "user": credentials.user,
            "title": title,
            "message": message,
            "priority": credentials.priority,
        }
    ).encode("ascii")


def _rejected_detail(payload: Any) -> str:
    """@brief Render the reason list of a rejected JSON response.

    @param payload {Any} Parsed Pushover JSON response.
    @return {str} Semicolon-joined `errors` entries; `unknown reason`
            when the payload carries no error list.
    """
    errors = payload.get("errors") if isinstance(payload, dict) else None
    if isinstance(errors, list) and errors:
        return "; ".join(str(error) for error in errors)
    return "unknown reason"


def _http_error_detail(error: urllib.error.HTTPError) -> str:
    """@brief Render the reason carried by an HTTP error response.

    @details Reads the error body, prefers the JSON `errors` list, and
             degrades to the bounded raw text when the body is not JSON.
    @param error {urllib.error.HTTPError} HTTP error response.
    @return {str} Rejection reason.
    """
    try:
        body = error.read().decode("utf-8", errors="replace")
    except (OSError, http.client.HTTPException):
        return "no response body"
    try:
        return _rejected_detail(json.loads(body))
    except ValueError:
        return body[:_DETAIL_LIMIT] or "no response body"


def send_notification(credentials: Credentials, title: str, message: str) -> None:
    """@brief POST one notification to Pushover and verify acceptance.

    @details Sends the form body built by `build_form` with the hardcoded
             timeout; an HTTP error status, a transport failure, an
             unparsable body, or a JSON `status` other than 1 raises
             (REQ-074). Nothing is printed.
    @param credentials {Credentials} Token, user key, and priority.
    @param title {str} Notification title.
    @param message {str} Notification message body.
    @return {None}
    @throws {PushoverError} When Pushover rejects the notification or
            the request fails; the message carries the reason.
    @satisfies REQ-072 REQ-074 CTN-015
    """
    request = urllib.request.Request(
        PUSHOVER_ENDPOINT,
        data=build_form(credentials, title, message),
    )
    try:
        with urllib.request.urlopen(  # nosec B310 - hardcoded HTTPS endpoint (REQ-072).
            request, timeout=HTTP_TIMEOUT_SECONDS
        ) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        raise PushoverError(
            f"Pushover rejected the notification: HTTP {error.code} "
            f"{_http_error_detail(error)}"
        ) from error
    except (*_TRANSPORT_ERRORS, ValueError) as error:
        raise PushoverError(
            f"Pushover request failed: {error}"
        ) from error
    status = payload.get("status") if isinstance(payload, dict) else None
    if status != _ACCEPTED_STATUS:
        raise PushoverError(
            f"Pushover rejected the notification: "
            f"{_rejected_detail(payload)}"
        )
