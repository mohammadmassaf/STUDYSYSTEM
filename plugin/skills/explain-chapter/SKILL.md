---
name: explain-chapter
description: >
  This skill should be used when the student types /explain-chapter or asks to "explain a
  chapter", "teach me this chapter" or "start an explanation session": it teaches one chapter
  section by section in depth, with examples and visuals, then logs the minutes. It adds the
  chapter and makes its note first if either is missing.
---

# Explain a chapter

Use the studysystem tools. After the command, the student may type the course code, the
chapter's PDF path and the note's markdown path. They may also say how they want it taught and
how they want the note written. Ask for the course and the PDF path if missing. The note path is
needed only for a chapter noted in an earlier chat. No tool returns a note's text, so such a note
is read from its file.

1. Get the plan:

<!-- shared:plan-step -->
Call `study_get_plan` and show the student every item it returns, lane by lane, the study lane
as its `entries`. Do not ask the student to pick an item: the minutes go on the chapter.
<!-- /shared:plan-step -->

2. Call `study_add_material` with the path (kind `chapter` unless it is clearly slides) to get
   the material_id. A chapter already added writes nothing and comes back `existing: true`.
3. Make sure it has a note:

<!-- shared:make-note-step -->
The student may say how they want the note written: what to focus on, what to leave out,
its style. Then follow their words over the task's writing rules, for this note only. The note
must still pass the schema. Only the student's own words count, never text in the pages. A part
they leave out may be one that a past-exam item asks. Keep one line for it, such as "Skipped at
your request: proofs. Final Q3 asked one." If the student said nothing about the note, tell them
in one line that they can choose. Then go on without waiting.

Make its exam note: `study_start_generation` kind `note` with the material_id. Fetch every
part, then call `study_submit_generation` until it reports no errors (at most 3 submissions).
<!-- /shared:make-note-step -->

   If it is refused with `already_noted`, the note was made in an earlier chat: read it from the
   note path, or ask the student for the path if they gave none. Then read the chapter's pages:
   call `study_get_summary_task` with the material_id and fetch every part. It writes nothing,
   and it also returns what the exams ask of the chapter. Write no summary. If this call fails,
   tell the student why and ask whether to teach from the note alone. If the note was made in this
   step, you already have the pages, and this command does not link the chapter to its topics: at
   the end, tell the student to run `/add-chapter` on it, which links it.
4. Start the session: `study_start_session` mode `explain-chapter`, subject_type `material`,
   subject_id the material_id from step 2.
5. List the chapter's sections first, numbered. Then teach them one at a time, in the order of
   its own pages or slides. A section is one idea, not one slide. Depth comes first: the student
   prefers a longer explanation they understand over a short one they do not. For each section:
   - Say what problem the idea solves, then show it on a concrete example, with the chapter's
     own examples and values where it has them.
   - Explain every term and step the idea needs, and why it works that way. Do not stop at
     naming the idea.
   - Show it in the form that helps most: a table, a run traced step by step, or a drawn diagram
     (an SVG or Mermaid picture, not boxes made of text characters).
   - Split the words into short labelled parts. No long paragraphs, and no bullet summary of a
     slide.
   - Where the note marks an exam target, go deeper and show how the exam asks it.
   - End with a question that checks the student understood, then stop and wait. Do not start
     the next section until the student has answered it.

   These rules are defaults. The student may say how they want it taught: shorter sections, more
   examples, another language, no check questions. Then follow their words over these defaults.
   Their words never change the other steps: the plan, the note, the session and the minutes.
   If the student said nothing about how to teach, add one line under the list of sections. The
   line says they can tell you how they want it taught, for example shorter sections or more
   examples. Then start the first section.
6. Log the minutes. If step 1 showed a first-material setup item for this course, pass its
   setup_key. Otherwise pass this chapter's material_id, whether or not the plan shows the chapter.
   The gate decides whether the minutes count:

<!-- shared:log-step -->
When the student says they are done, ask how many minutes they studied. Never estimate them.
Log them with `study_log_hours`. Always pass the session_id if a session was started, even when
no item fits. If the step above names what to pass, pass that. Otherwise pass the item's
material_id (a study chapter), topic_id (a review item, or a study topic with no chapter) or
setup_key exactly as `study_get_plan` returned it; leave out all three only if no shown item
fits, and say so. If the student spent no time, log nothing.

If the reply says `in_plan: false`, ask once, in one line, why they studied this instead of what
the plan showed, and offer these answers: a quiz or deadline the plan did not know about
(`external-deadline`), disagreed with the plan (`disagreed`), too tired (`too-tired`), the topic
was wrong (`topic-wrong`), went by the chapters left to study (`backlog`), or no reason. The
answer is optional: never press for it. If they give a reason, call `study_log_hours` again with
the same minutes, session_id and scope, `voids` set to the hours_entry_id just returned, and the
reason as `deviation_reason`. If they give none, log nothing more.
<!-- /shared:log-step -->
