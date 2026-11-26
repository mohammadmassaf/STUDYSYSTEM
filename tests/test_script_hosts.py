"""A host that calls tools from a script (Codex's exec) gets the pictures only by passing each
image block on (D-378). Measured 2026-11-26: a script that printed the whole reply turned 7
pictures into 128,566 tokens of text, cut to 10,000, and no picture reached the model."""

import asyncio

import pytest
from sqlalchemy import create_engine

from studysystem.server import create_server

PICTURE_TOOLS = ("study_start_generation", "study_get_summary_task")


def descriptions() -> dict[str, str]:
    server = create_server(create_engine("sqlite://"))
    return {t.name: t.description or "" for t in asyncio.run(server.list_tools())}


@pytest.mark.parametrize("name", PICTURE_TOOLS)
def test_a_tool_with_pictures_tells_a_script_host_how_to_pass_them(name) -> None:
    text = descriptions()[name]

    assert "image(" in text  # each picture block goes to Codex's image helper
    assert "max_output_tokens" in text  # a part's text is larger than Codex's 10,000 default
    assert "Never print the whole reply" in text


def test_only_the_tools_with_pictures_carry_it() -> None:
    carry = {name for name, text in descriptions().items() if "max_output_tokens" in text}

    assert carry == set(PICTURE_TOOLS)
