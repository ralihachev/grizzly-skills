# Strict review pass

Run this on every draft before building it. Review as an expert in the subject would, card by card.
It works best as a fresh pass: if you can start a subagent, give it this file and the draft file and
ask for the corrected draft back. Otherwise, re-read the draft file from disk and review it as if
someone else wrote it.

For each card check:

1. Is `answers[0]` correct? Fix it if not.
2. Are other correct answers missing (synonyms, word orders, spelling variants, with/without articles)? Add them.
3. Is the prompt unambiguous, so that only the listed answers are correct? Sharpen the prompt or hint if not.
4. Could a learner answer it in under 20 seconds? Shorten it if not.
5. Is every note, translation and example correct?
6. Is every lesson correct, clear to a newcomer, 40-80 words, and does it teach what its cards ask?
7. Does a cloze prompt contain exactly one `___`?

Remove any card you can't make correct and unambiguous.

Write the corrected course back to the draft file, in the same JSON format, plus a `"changes"` array
of short strings, one per change made (empty if none). The build step ignores `changes`; show the
user a count and the 3 most important ones.
