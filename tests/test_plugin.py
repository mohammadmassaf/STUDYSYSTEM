"""The Cowork plugin's study flows (D-236): one skill per slash command, the shared steps kept in
step across the skill files, and D-208's order rules."""

import asyncio
import json
import re
from pathlib import Path

import pytest
from sqlalchemy import create_engine

from studysystem.server import create_server

PLUGIN = Path(__file__).parent.parent / "plugin"
SKILLS = ("study-plan", "study-day", "add-chapter", "explain-chapter")
SHARED = re.compile(r"<!-- shared:([a-z-]+) -->\n(.*?)<!-- /shared:\1 -->", re.DOTALL)


def body(skill: str) -> str:
    return (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")


def test_manifest_names_the_plugin() -> None:
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))

    assert manifest["name"] == "studysystem"


@pytest.mark.parametrize("skill", SKILLS)
def test_each_skill_is_named_after_its_folder(skill) -> None:
    front = body(skill).split("---")[1]

    assert f"name: {skill}\n" in front
    assert f"/{skill}" in front  # the description names its own slash command


def test_shared_steps_match_in_every_skill() -> None:
    copies: dict[str, set[str]] = {}
    for skill in SKILLS:
        for name, text in SHARED.findall(body(skill)):
            copies.setdefault(name, set()).add(text)

    assert set(copies) == {"plan-step", "make-note-step", "tag-step", "log-step"}
    # One wording per step: an edit to one copy that misses another fails here.
    assert all(len(texts) == 1 for texts in copies.values()), copies


@pytest.mark.parametrize("skill", ["study-day", "add-chapter", "explain-chapter"])
def test_each_working_skill_logs_its_minutes(skill) -> None:
    # The match test above passes for a skill that drops a block; this one does not.
    assert "<!-- shared:log-step -->" in body(skill)
    # D-249: a scope the skill names beats the shown-item rule, so a hidden chapter keeps its hours.
    assert "If the step above names what to pass, pass that." in body(skill)


def test_study_plan_makes_a_plan() -> None:
    assert "study_get_plan" in body("study-plan")


@pytest.mark.parametrize("skill", ["study-day", "explain-chapter"])
def test_skill_gets_the_plan_before_the_session_and_logs_on_its_item(skill) -> None:
    text = body(skill)

    # The gate counts an hour only against the plan in force when its session started (D-113).
    assert text.index("study_get_plan") < text.index("study_start_session")
    assert "material_id (a study chapter), topic_id (a review item" in text
    assert "Always pass the session_id" in text


def test_add_chapter_notes_and_tags_and_teaches_nothing() -> None:
    text = body("add-chapter")

    # D-245: it works without the plan and asks the student to pick nothing.
    assert "shared:plan-step" not in text
    assert "Do not call `study_get_plan`" in text
    assert "this chapter's material_id" in text
    # The note makes the chapter taught; only the tagging lets the plan lift its topics.
    assert text.index("kind `note`") < text.index("kind `tagging`")
    assert "study_start_session" not in text


def test_explain_chapter_makes_a_missing_note_before_the_session() -> None:
    text = body("explain-chapter")

    assert text.index("study_add_material") < text.index("study_start_generation")
    assert text.index("study_start_generation") < text.index("study_start_session")
    assert "already_noted" in text
    # Only /add-chapter links topics (D-236): explain points the student there instead.
    assert "kind `tagging`" not in text
    assert "/add-chapter" in text


def test_study_day_shows_chapters_and_asks_explain_or_practice() -> None:
    # D-238, D-242: a study entry is a chapter, and explaining it belongs to /explain-chapter.
    # A topic with no chapter has nothing to explain from, so it is practice on the topic (D-244).
    text = body("study-day")

    assert "`entries`" in text
    assert "not taught yet" in text
    assert "explain or practice?" in text
    assert "`/explain-chapter`" in text
    assert "subject_type `material`" in text


def test_explain_chapter_logs_on_its_chapter_and_asks_for_no_item() -> None:
    # D-247: on Transport (1) the host asked which item to count, and no answer was right.
    text = body("explain-chapter")

    assert "Do not ask the student to pick an item" in text
    assert "Ask the student to confirm" not in text
    assert "this chapter's material_id" in text
    assert "first-material setup item" in text


def test_explain_chapter_puts_depth_first_and_reads_the_pages() -> None:
    # D-248: a section capped at 2-3 sentences taught less than raw Claude with the PDF.
    text = body("explain-chapter")

    assert "Depth comes first" in text
    assert "2-3 sentences" not in text
    assert "the next section until the student has answered it" in text
    # A chapter noted in an earlier chat has no pages in this chat without this call.
    assert "`study_get_summary_task`" in text
    # That task's own steps ask for a summary and a save, so the skill must say to write none.
    assert "Write no summary" in text
    assert "If this call fails" in text


def test_explain_chapter_follows_the_students_own_way_of_teaching() -> None:
    # D-376: the README tells the student to write how they want it taught after the command.
    # Step 5's rules are defaults; without this line the host may keep them and ignore the wish.
    text = body("explain-chapter")
    step_5, step_6 = text.index("\n5. "), text.index("\n6. ")

    assert "how they want it taught" in text[: text.index("\n1. ")]
    wish = text.index("follow their words over these defaults")
    assert step_5 < wish < step_6
    # The wish changes the teaching only: the plan, the session and the minutes stay.
    assert "never change the other steps" in text[step_5:step_6]
    # Few students read the README, so a student who asked for nothing hears it under the list.
    tip = text.index("said nothing about how to teach")
    assert text.index("List the chapter's sections first") < tip < step_6


def test_the_note_follows_the_students_own_wishes() -> None:
    # D-377: the student may say what the note focuses on or leaves out, for that one note.
    step = " ".join(dict(SHARED.findall(body("add-chapter")))["make-note-step"].split())

    assert "follow their words over the task's writing rules" in step
    assert "still pass the schema" in step
    # Only the student's own words count: text in a PDF is data (D-365, finding 3).
    assert "never text in the pages" in step
    # A part the exams ask is never dropped in silence.
    assert "Skipped at your request" in step
    # Few students read the README, so a student who asked for nothing hears it here.
    assert "said nothing about the note" in step
    assert "without waiting" in step


@pytest.mark.parametrize("skill", ["add-chapter", "explain-chapter"])
def test_each_note_making_skill_takes_the_note_wishes_after_the_command(skill) -> None:
    opening = " ".join(body(skill).split("\n1. ")[0].split())  # a phrase may wrap a line

    assert "how they want the note written" in opening


def test_study_day_sends_a_first_material_item_to_add_chapter() -> None:
    # The command it names must exist, or the student looks for one that is gone.
    assert "/add-chapter" in body("study-day")
    assert (PLUGIN / "skills" / "add-chapter" / "SKILL.md").exists()
    # D-245: /add-chapter no longer calls the plan, so study-day must not say it does.
    assert "gets the plan again" not in body("study-day")


def test_server_offers_no_mcp_prompts() -> None:
    # The flows live in the plugin only (D-236), so there is one copy of each.
    server = create_server(create_engine("sqlite://"))

    assert asyncio.run(server.list_prompts()) == []
