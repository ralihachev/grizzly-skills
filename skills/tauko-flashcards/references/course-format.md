# Course draft format and writing rules

Write the draft as ONE JSON object in a file (e.g. `course-draft.json`). No prose, no markdown fences.
Leave out every `id`: `tauko_cards.py build` assigns them.

```json
{
  "course": {
    "title": "short course title, in the course's language",
    "title_en": "English title if the title isn't English, else omit",
    "subject": "one word: language | programming | science | history | ...",
    "description": "one sentence: what the learner can do after this course",
    "labels": {"recognize": "...", "produce": "...", "cloze": "...", "transform": "...", "qa": "..."},
    "focus_label": "what a unit's focus point is called, e.g. Grammar or Concept",
    "chars": ["special characters a phone keyboard may lack, e.g. ä, ö; else omit"]
  },
  "units": [{
    "title": "...", "subtitle": "...", "level": "...",
    "focus": "the one idea or rule this unit drills",
    "focus_note": "2-4 sentence summary of the unit",
    "lessons": [{"title": "...", "body": "40-80 words that teach one idea", "example": "...", "example_translation": "..."}],
    "vocab": [{"lesson": 1, "term": "...", "meanings": ["...", "synonym"], "example": "...", "example_translation": "..."}],
    "drills": [{"lesson": 1, "type": "qa | cloze | transform", "prompt": "...", "hint": "...",
                "answers": ["canonical answer", "every other correct variant"],
                "translation": "...", "note": "one-line explanation shown after answering",
                "self_grade": false}]
  }]
}
```

## Size

Default: 3 units, 1-3 lessons each, 8-12 cards per unit (a vocab item counts as 2 cards: term → meaning and meaning → term). That's 30-40 cards, enough for a week of short sessions. Go bigger only when the user asks.

## Lesson rules

- Each unit has 1-3 lessons. A lesson teaches ONE idea in 40-80 words of plain language, as if to a smart friend who has never met it, with one concrete example. It is read in under 40 seconds.
- Every card carries `"lesson": N` (1-based) for the lesson that teaches what it asks. Nothing on a card may require knowledge no lesson or earlier card gave.
- List each lesson's cards easiest first: the first one is a quick check that anyone who just read the lesson can answer.

## Card rules

- Every card must be answerable in under 20 seconds. Prefer answers of 1-5 words that can be typed and checked.
- `answers` lists EVERY acceptable answer: synonyms, word orders, spelling variants, with and without articles. `answers[0]` is canonical. The checker already ignores case, trailing punctuation, a typo or two in longer answers, and tells the learner when only accents are off; it does NOT guess synonyms, so list them.
- **cloze**: the prompt contains exactly one `___`; the hint makes the answer unambiguous (base form + what to produce).
- **transform**: the prompt states the instruction and the sentence; answers are full sentences.
- **qa**: a direct question. Use `"self_grade": true` only for open "explain / compare / when would you" questions with no single right answer (at most 1 in 5 cards); put a model answer in `answers[0]`.
- **vocab** only for term ↔ meaning pairs (languages, jargon). `meanings` are short glosses in the learner's language. In meanings, parentheses mark optional words: `"(to) take care"`.
- `labels` are the prompts shown above cards. For a language course write them in that language (e.g. "¿Qué significa?"); otherwise omit `labels`.
- Every fact must be correct. If unsure about a fact, leave that card out.
- Write original content; never copy text from books or courses.

## From the user's own material

If the user gives notes, a document, a page or a codebase to learn from, build the course from that material only, keep its terminology, and still follow every rule above. Note any fact you had to fill in yourself in the review's `changes` list.
