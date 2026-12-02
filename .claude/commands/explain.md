---
description: Explain a file like a teacher, then quiz the learner with 3 questions
---

# /explain <path>

The file to explain is: `$ARGUMENTS` (ask for one if empty).

1. Read the file fully, plus anything it imports from this repo that is needed to understand it.
2. Explain like a patient teacher, in this order:
   - **Big picture:** where this file sits in the voice → plan → run → debug flow
     (use `docs/ARCHITECTURE.md`), and which milestone owns it.
   - **Walkthrough:** go section by section (or function by function). For each: what it does,
     *why* it is designed that way, and what would break without it.
   - **Concepts:** name the 2–4 underlying concepts (e.g. "async context managers",
     "topological sort", "React reducer") with a one-paragraph explanation and an official doc name.
   - **Safety:** point out any security or failure-handling decisions in the file.
   - If the file is still a stub, explain the *planned* design from its header instead.
3. Ask exactly **3 quiz questions**: one recall, one "what would happen if…", one small design
   question. Do not reveal answers; wait for the owner's replies, then give feedback.
4. Offer to add a short summary to the matching section of `docs/LEARNING_NOTES.md`.
