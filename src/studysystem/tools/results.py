"""How a service call leaves a tool (D-36).

The SDK treats any exception it does not know as a crash and sends the host one generic line, so
a `StudyError` survives only as a return value: an error result whose text is the D-17 dict as
JSON, with the same dict as structured content. A success goes out the same way, unflagged.
Anything else still raises - a crash stays a crash, and its text stays on the server. One
exception: SQLite giving up on its lock wait is not a crash but a busy database, so it leaves as
`database_busy` with a retry fix (D-144).

A generation task goes out the same way, with a picture block after the JSON for each page that
has one (D-17, D-49).

`refusal` is the one exit before a tool runs: the database is not the one this build expects
(D-338).
"""

import json
from collections.abc import Callable

from mcp.types import CallToolResult, ImageContent, TextContent
from sqlalchemy.exc import OperationalError

from studysystem.errors import StudyError, busy
from studysystem.services.generation import Task

# D-378: in Codex the model calls tools from a JavaScript script, and what the script prints is cut
# at 10,000 tokens. Printed whole, a part's pictures became 128,566 tokens of text, and none
# reached the model. Its `image()` helper passes a picture block on as a picture.
SCRIPT_HOST_PICTURES = (
    " In a host whose tools run from a script, such as Codex's exec, fetch each part with "
    "exactly this script, changing only the arguments. Line 1, alone on its line: "
    '`// @exec: {"max_output_tokens": 25000}`. Line 2: `const r = await '
    "tools.mcp__studysystem__<this tool's name>({...});`. Line 3: `for (const c of r.content) "
    '{ if (c.type === "text") text(c.text); if (c.type === "image") image(c); }`. The image(c) '
    "call is what makes the pictures reach you. Never print the whole reply: its pictures turn "
    "into text, and the host cuts it."
)


def _result(body: dict, *, is_error: bool) -> CallToolResult:
    return CallToolResult(
        content=[TextContent(type="text", text=json.dumps(body))],
        structured_content=body,
        is_error=is_error,
    )


def error_result(err: StudyError) -> CallToolResult:
    return _result(err.to_dict(), is_error=True)


def refusal(check: Callable[[], None]) -> CallToolResult | None:
    """The error result when `check` raises, in the shape `run` gives it; None when it passes."""
    try:
        check()
    except StudyError as err:
        return error_result(err)
    except OperationalError as err:
        return error_result(busy(err))
    return None


def run(call: Callable[[], dict]) -> CallToolResult:
    """Every tool body goes through this: `return run(lambda: service(...))`. The lambda keeps
    `current_user()` inside the try, so `no_user` reaches the host in the same shape."""
    try:
        return _result(call(), is_error=False)
    except StudyError as err:
        return error_result(err)
    except OperationalError as err:
        return error_result(busy(err))


def run_task(call: Callable[[], Task]) -> CallToolResult:
    """`run` for a generation task: the payload as JSON, then its pictures in order - the same
    blocks `measure` counted into `bytes_sent`."""
    try:
        task = call()
    except StudyError as err:
        return error_result(err)
    except OperationalError as err:
        return error_result(busy(err))
    pictures = [
        ImageContent(type="image", data=p.data, mime_type=p.mime_type) for p in task.pictures
    ]
    return CallToolResult(
        content=[TextContent(type="text", text=json.dumps(task.payload)), *pictures],
        structured_content=task.payload,
        is_error=False,
    )
