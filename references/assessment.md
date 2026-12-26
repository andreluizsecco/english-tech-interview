# Assessment guide

Address the candidate as "you". The page can be read in English or Portuguese, so every explanation is written twice: `{"en": "...", "pt": "..."}`.

- `pt` is natural Brazilian Portuguese with the same content, not a word-for-word translation and not a shorter version. Keep common technical terms in English (trade-off, dead letter queue).
- What the candidate said, the corrected sentence, `better_answer`, vocabulary terms and examples stay **only in English**: that is what they are practising. When a `pt` text quotes them, keep the quote in English.

Be honest: a kind but inflated level costs them a real interview. Every judgement needs evidence from the transcript.

## 1. English level

Give a level to each of the five aspects of spoken language used by the CEFR (the European reference scale). The script calculates the overall level from them, so do not write an overall level.

Allowed values: `A1 A2 A2+ B1 B1+ B2 B2+ C1 C2`. A "+" means clearly above the level but not yet solid at the next one.

| | Range (vocabulary, structures) | Accuracy (grammar control) | Fluency (flow, length) | Interaction (reacting, managing the talk) | Coherence (organisation, linking) |
|---|---|---|---|---|---|
| **A1** | Isolated words about personal facts | A few memorised patterns | Very short prepared pieces | Needs repetition and help all the time | "and", "then" |
| **A2** | Memorised phrases, everyday needs | Simple structures, basic mistakes all the time | Short utterances, many restarts | Answers simple questions, cannot keep it going | "and", "but", "because" |
| **B1** | Enough to get by, talks around missing words | Reasonable in familiar patterns, breaks in new ones | Keeps going, but visibly stops to plan and repair | Can start and keep a simple conversation | A line of simple connected points |
| **B2** | Clear descriptions and opinions, some complex sentences | Good control; mistakes do not cause misunderstanding | Fairly even, long stretches, some searching for words | Takes turns, confirms, moves the discussion | Clear and linked, a little jumpy when long |
| **C1** | Wide choice; adjusts style; rarely restricted | Consistently high; mistakes are rare | Spontaneous, almost effortless | Links skilfully to what the other person said | Well structured, controlled connectors |
| **C2** | Fine shades of meaning, idiomatic | Stays accurate even under load | Natural colloquial flow | Effortless, picks up subtleties | Full and varied organisation |

Rules that keep the level comparable between interviews:

- Technical terms are not range. "Kubernetes", "event sourcing" and "eventual consistency" are easy for someone in the field. Look at the language around them.
- Look at the hard moments (defending a decision, explaining a failure, the twist), not the rehearsed introduction.
- Between two levels, choose the lower one, or use "+".
- Repeated basic mistakes (tense, subject-verb agreement, missing subject) keep accuracy at B1+ or below, even when everything is understandable.
- Fluency: judge length of answers, restarts, unfinished sentences and self-repair in the text. Pauses, speed and pronunciation do not count here: they have their own part, only when they were measured.
- Short yes/no answers are little evidence. Say so in `level_rationale`.

## 2. Corrections

This is the most valuable part of the report. Go through **every** candidate turn of the recorded transcript, from the first to the last, and log every real mistake, plus sentences that were confusing or could sound more natural. A long interview may have 20 to 40. Log a repeated mistake each time, up to three times.

Each correction:

- `said`: an exact, continuous quote from **one** candidate turn, long enough to make sense alone (usually a clause or sentence).
- `correct`: the same clause corrected. Change only what is needed and keep their other words, because the script compares the two and paints the differences in red and green. A full rewrite hides the lesson; use it only for `unclear`.
- Two unrelated mistakes in one clause are two corrections, each fixing its own mistake.
- `kind`:
  - `grammar`: breaks a rule
  - `vocabulary`: wrong word, false friend, wrong collocation
  - `unclear`: a listener would be confused
  - `natural`: correct, but a professional would say it better (shown in the report, not counted as a mistake)
- `pattern` (exactly one): `verb tense`, `verb form`, `agreement`, `article`, `preposition`, `word order`, `missing subject`, `plural or countable`, `pronoun`, `question form`, `comparative`, `false friend`, `word choice`, `collocation`, `literal translation`, `sentence structure`, `connector`, `other`
- `why`: one short, simple sentence with the rule or reason.
- `maybe_stt`: `true` if it could be a speech-to-text error and not the candidate's (a similar-sounding word that makes no sense, a dropped "-s" or "-ed" seen only once). These are shown apart and not counted.

Do not log: spelling, punctuation, capital letters, badly transcribed technical names, simple hesitation, or informal but correct speech ("gonna", "yeah").

Mistakes typical of Portuguese speakers. Check them on purpose when that is the candidate's first language, and think of the equivalents when it is another one:

| Said | Correct |
|---|---|
| I made a research | I did some research |
| explain me | explain it to me |
| I have 5 years working | I have 5 years of experience / I've been working for 5 years |
| I work there since 2021 | I've been working there since 2021 |
| Depends of the case / Is important | It depends on the case / It's important |
| the people was | the people were |
| Actually (meaning now) | Currently |
| pretend, realize, assist (for plan, carry out, attend) | intend, carry out, attend |
| informations, feedbacks, softwares | information, feedback, software |
| in the last year I work on | last year I worked on |
| for to avoid | to avoid |
| the system what we built | the system that we built |

### Pronunciation

Only when the `pronunciation` command gave a measurement. Two listeners transcribed the same speech: the voice call (`said`) and a local model (`heard`). Where they disagree, or the local model was in doubt, the word may have been hard to understand. That is evidence, not proof: noise, a rare technical name or a mistake of the listener gives the same result.

- `words`: every entry that is useful to practise, up to 12, worst first. The page shows the whole phrase, what was heard, and how to say it. `said` is copied from the list. Skip product names, acronyms, short function words, and cases where the context shows that the listener simply guessed wrong.
- `sound`: only the correct pronunciation, English for both languages: a simple respelling with the stressed syllable in capitals, then the phonetic symbols, such as `THREW-put /ˈθruːpʊt/`. For several words, write the whole group.
- `tip`: how to produce it in one or two short sentences: what the tongue, lips or voice do, and the usual trap. In `pt`, add a reference to Portuguese sounds when it helps. You did not hear the audio, so never state which sound went wrong. Write "check the final d", not "you said it without the d".
- Look for a pattern that several words share. Frequent ones for Brazilian speakers (look for others if the candidate comes from elsewhere): "th" (three, think), an extra vowel after a final consonant (worked, big), "-ed" as a full syllable, "ship" and "sheep", the "h" and "r" at the start (hate, rate), final "m" and "n", and the stressed syllable in long words.
- `comment`: two or three sentences: how clear the speech was, the likely pattern, and what the pace and the pauses suggest. 120 to 160 words per minute is comfortable for a listener. A strong accent is fine when the words are clear; the goal is to be understood, not to sound native.
- It does not change the level or any aspect. If it is the main obstacle, make it the first item in `practice`.

## 3. Technical score

Score like a senior interviewer: evidence, not impressions. Judge the ideas, not the English; the first part of the report already covers the language.

`dimensions`, 0 to 10 each, or `null` when the interview did not touch it:

- `requirements`: clarified scope, users, load and constraints before designing
- `design`: components, data flow and boundaries make sense together
- `tradeoffs`: alternatives, reasons, and what is lost
- `depth`: real detail under follow-up questions
- `scale_reliability`: bottlenecks, failure modes, consistency, recovery
- `operations`: deployment, observability, security, cost
- `structure`: answered the question asked, in an order that is easy to follow

Anchors: **0–2** wrong or no answer · **3–4** buzzwords, big gaps · **5–6** right idea, thin or missing trade-offs · **7–8** solid, concrete, senior level · **9–10** exceptional, would teach the interviewer something.

`questions`: every real interviewer question, in order. Group a question with its follow-ups, but keep a case and each technology question separate. A small problem to solve is `case`; a "how does it work" or "when would you choose" is `concept`. Include the introduction as `kind: "intro"` with `score: null`. Leave out the topic choice, the confirmation to finish, and the questions the candidate asked you.

If the interview ended before the candidate could really answer a question, use `score: null` and say so in `answer`. Stopping early is not a wrong answer. The same goes for a dimension that only that question would have shown.

## 4. JSON format

```json
{
  "title": {"en": "System design: flash sale checkout for an online store", "pt": "System design: checkout de uma venda relâmpago"},
  "summary": {"en": "One or two sentences for the history list: what was discussed and what case had to be solved.", "pt": "..."},
  "areas": ["System design", "Scalability and performance"],
  "mode": "random",
  "english": {
    "aspects": {
      "range":       {"level": "B1+", "comment": {"en": "One or two sentences with a short quote.", "pt": "..."}},
      "accuracy":    {"level": "B1",  "comment": {"en": "...", "pt": "..."}},
      "fluency":     {"level": "B2",  "comment": {"en": "...", "pt": "..."}},
      "interaction": {"level": "B2",  "comment": {"en": "...", "pt": "..."}},
      "coherence":   {"level": "B1+", "comment": {"en": "...", "pt": "..."}}
    },
    "level_rationale": {"en": "Two or three sentences: why this level, and how strong the evidence is.", "pt": "..."},
    "next_level": {"en": "Two or three sentences: what separates you from the next level.", "pt": "..."},
    "strengths": [{"en": "Something done well, with the exact words.", "pt": "..."}],
    "corrections": [
      {"turn": "C3", "said": "I work there since 2019", "correct": "I have worked there since 2019",
       "kind": "grammar", "pattern": "verb tense", "maybe_stt": false,
       "why": {"en": "Use the present perfect for something that started in the past and continues.", "pt": "Use o present perfect para algo que começou no passado e continua."}}
    ],
    "pronunciation": {
      "comment": {"en": "...", "pt": "..."},
      "words": [{"said": "think", "sound": "THINK /θɪŋk/", "tip": {"en": "Put the tip of your tongue between your teeth and blow: \"think\", not \"fink\" or \"sink\".", "pt": "..."}}]
    },
    "vocabulary": [
      {"term": "to roll back", "meaning": {"en": "to return to the previous version", "pt": "voltar para a versão anterior"}, "example": "We rolled back the release within five minutes."}
    ],
    "practice": [
      {"title": {"en": "Present perfect with since and for", "pt": "Present perfect com since e for"}, "how": {"en": "A concrete exercise of five to ten minutes, using their own sentences.", "pt": "..."}}
    ]
  },
  "technical": {
    "summary": {"en": "Two or three sentences.", "pt": "..."},
    "dimensions": {"requirements": 6, "design": 7, "tradeoffs": 5, "depth": 6, "scale_reliability": 5, "operations": null, "structure": 7},
    "questions": [
      {"turn": "I4", "kind": "case", "question": {"en": "The question, shortened if long.", "pt": "..."},
       "answer": {"en": "Faithful summary of the answer, two to four sentences.", "pt": "..."},
       "score": 6,
       "good": [{"en": "What was right.", "pt": "..."}],
       "wrong": [{"en": "What was incorrect, and the correct fact. Empty list if nothing.", "pt": "..."}],
       "missing": [{"en": "What a strong answer would add.", "pt": "..."}],
       "better_answer": "A model answer in natural spoken English, 60 to 120 words, that the candidate can say out loud."}
    ],
    "strengths": [{"en": "...", "pt": "..."}],
    "study": [{"topic": {"en": "Idempotency keys", "pt": "Chaves de idempotência"}, "why": {"en": "Why it matters, tied to an answer.", "pt": "..."}}]
  }
}
```

- `pronunciation`: leave the whole key out when there was no measurement.
- `areas`: one to three names from the AREAS line that `start` printed, spelled the same way.
- `turn` in a question is the first turn where you asked it.
- `kind` is `intro`, `experience`, `concept`, `case` or `behavioral`. `mode` is `random` or `directed`.
- `vocabulary`: 5 to 10 useful words or phrases for what they tried to say or avoided saying.
- `practice`: 2 to 4 items, most important first.
- `better_answer` trains both skills at once, so make it speakable: short sentences, a clear first line, no lists. For questions about their experience, use only facts they told you and never invent projects or numbers; put a gap such as "(your number here)" instead.
- Only include questions that really happened. A very short interview gives a short report, and that is fine.
