# <img src="docs/logo.svg" alt="" width="36" height="43" align="absmiddle"> English Tech Interview

**English** | [Português (Brasil)](README.pt-BR.md)

**Version 1.0.0**

A skill for AI coding agents: a spoken mock job interview in English about the tech subjects you choose.
At the end you get a report in English or Portuguese with your estimated CEFR level, your mistakes with corrections, a technical score and, if you want, how clear your speech was.

**[See a live demo here](https://andreluizsecco.github.io/english-tech-interview/demo/?lang=en)**: a dashboard and twenty interview reports of an invented person who improves over a month, to explore before you install anything.

| Dashboard | Report for each interview | Share your progress |
|---|---|---|
| ![Dashboard](docs/dashboard.png) | ![Report for each interview](docs/report.png) | ![Share your progress](docs/share.png) |

### Inside the report

Each interview gets its own report. These are its sections, with sample data from an invented person.

**What went well**: the strong points of your English and of your technical answers.

![What went well](docs/report-good.png)

**Corrections**: what you said, with the mistake crossed out, next to the correct version and the reason.

![Corrections](docs/report-corrections.png)

**Pronunciation**: how clear your speech was, and the words that were misheard, with how to say them.

![Pronunciation](docs/report-pronunciation.png)

**Practice**: the exercises to do next and the words to add to your vocabulary.

![Practice](docs/report-practice.png)

**Technical**: your score by skill and what to study.

![Technical](docs/report-technical.png)

**Questions**: the score of each answer, what was good or missing, and a stronger answer to practise out loud.

![Questions](docs/report-questions.png)

**Conversation**: the transcript, with each mistake linked to its correction.

![Conversation](docs/report-conversation.png)

## What you need

**The easy way:** send the link of this repository to your coding agent and ask it to install the skill. That is probably enough:

```text
Install this skill and follow its instructions: https://github.com/andreluizsecco/english-tech-interview
```

The agent needs permission to run commands and use the internet, and it may ask you to approve some steps. If the skill does not show up afterwards, open a new session.

The technical requirements are:

- Python 3.9 or newer.
- An AI coding agent that reads skills and runs commands on your computer (Claude Code, Codex, Gemini CLI, GitHub Copilot or similar).

## Ways to talk

A **voice conversation** is the closest to a real interview: you speak and the interviewer answers out loud. With **dictation**, you speak and read the answers. Typing works too, but it does not train your speech.

| Agent | Voice conversation | Dictation |
|---|---|---|
| Claude Code | [Claude desktop app](https://code.claude.com/docs/en/desktop#talk-to-claude-in-a-voice-call): open a session and click **Talk to Claude** (beta, paid plans) | [`/voice`](https://code.claude.com/docs/en/voice-dictation) in the terminal, or the VS Code extension |
| Codex | [ChatGPT desktop app](https://learn.chatgpt.com/docs/features/voice): **Start voice chat** in a Codex task (paid plans). In the terminal: [`/voice` or F8](https://learn.chatgpt.com/docs/developer-commands), if your version has it | [ChatGPT desktop app](https://learn.chatgpt.com/docs/prompting#use-voice-dictation) |
| GitHub Copilot | [VS Code](https://code.visualstudio.com/docs/configure/accessibility/voice): the **Voice Mode** button in the chat (experimental, individual plans) | [`/voice`](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/voice-input) in Copilot CLI, or the dictation built into VS Code |
| Gemini CLI | Not in its documentation | [`/voice`](https://github.com/google-gemini/gemini-cli/blob/main/docs/reference/configuration.md), experimental: first turn on `experimental.voiceMode` in the settings |

These features change often and may depend on your plan, so check the links. Only the voice call in the Claude desktop app has been tested with this skill.

**The transcript** also depends on the agent. The scripts read the conversation that Claude Code, Codex and Gemini CLI keep on your computer. With others, such as GitHub Copilot, the agent rebuilds it, so it is less exact.

A web chat such as chatgpt.com does not work: it cannot run commands on your computer.

## Install by hand

If you prefer to do it yourself, copy this folder, or clone the repository, into your agent's skills folder. The folder name must be `english-tech-interview`.

| Agent | Folder | How to call it |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/english-tech-interview` | `/english-tech-interview` or just ask |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `~/.agents/skills/english-tech-interview` | `$english-tech-interview` or just ask |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md) | `~/.gemini/skills/english-tech-interview` (or `~/.agents/skills/`) | Just ask |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) | `~/.copilot/skills/english-tech-interview` (or `~/.agents/skills/`) | `/english-tech-interview` or just ask |

```bash
git clone https://github.com/andreluizsecco/english-tech-interview.git ~/.claude/skills/english-tech-interview
```

This example is for Claude Code. For another agent, change the folder at the end to the one in the table.

On Windows, `~` is your user folder (`%USERPROFILE%`). With any other agent, tell it: "Read SKILL.md in this folder and follow it."

**To update:** run `git pull` in the skill folder. The version is at the bottom of the dashboard's left menu, and your pages change to the new version the next time you start an interview or open the dashboard through the agent.

## First run: three questions

Say "let's do a mock interview". The first time, the agent asks:

1. **Which subjects and technologies?** For example System Design, DevOps, .NET, Java, AWS. Choosing is recommended, because the interview gets closer to the job you want. The default is everything.
2. **Which folder** should keep your reports, progress and transcripts?
3. **Evaluate your pronunciation?** If yes, your microphone is recorded during the interview, and an open Whisper speech model is downloaded into the same folder. With an NVIDIA GPU: `large-v3`, about 4.5 GB in all, including NVIDIA's own libraries under their licence (`speech install --cpu` avoids them). Without one: a lighter model, 0.6 to 1.6 GB. Avoid a folder that is synced to the cloud (OneDrive, Dropbox, iCloud), since the temporary audio would be uploaded with it.

All of this can be changed later: see [Change your setup later](#change-your-setup-later).

## Practise for a real job

When the interview opens, the agent asks what you want to practise: a topic, **a real job posting**, or a surprise. For a job posting, use any of these:

| How | What to do |
|---|---|
| Link | Paste it in the chat |
| PDF or other document | Attach it, or paste its path |
| Text | Paste the description in the chat |

The agent reads the requirements and builds the case and the technology questions on them, and the report says which requirements you showed well and which are still a risk. The interviewer plays someone from that company, with an invented case. If the posting does not name the company, it becomes an invented one in the same industry. It is only a simulation, with no link to the real company, and its name stays out of the report title and the shared image.

On a voice call, paste it in the chat of the same session while the call goes on. Some sites, such as LinkedIn, may ask for a login and block the reading: then paste the text.

## Change your setup later

Nothing you answered in the first setup is permanent. Ask in your own words, at any time, or run the command:

| To change | Say | Command |
|---|---|---|
| Subjects | "Change my interview topics to DevOps and cloud" | `setup --topics "DevOps; Cloud computing"` |
| Everything again | "Cover all subjects" | `setup --topics default` |
| Technologies | "Focus on Java and AWS" | `setup --technologies "Java; AWS"` |
| Target job | "My target is a senior platform engineer job" | `setup --job "Senior platform engineer"` |
| Folder | "Change the reports folder" | `setup --folder "PATH"` |
| Pronunciation | "Turn pronunciation on" / "off" | `setup --pronunciation on` / `off` |
| Your name | "Call me Ana" | `setup --name "Ana"` |
| Microphone | "Use another microphone" | `config --microphone "NAME"` |

Only what you ask for changes. If you change the folder, move the old reports yourself to keep your history. The speech model is looked for in the new folder too, so move the `.speech` folder or download it again.

## How an interview goes

1. The interviewer (a persona) greets you. If the recording is on, you are told first.
2. You introduce yourself and talk about your experience.
3. You get a case from a fictional company and design a solution out loud, plus some technology questions.
4. There are no corrections during the talk. Everything goes into the report.
5. You finish when you want, confirm, and the report opens.

## What to say

Say it in your own words if you like.

| Say | What it does |
|---|---|
| "Let's do a mock interview" | Starts an interview |
| "Let's talk about event-driven architecture" / "Surprise me" | Chooses the topic, or draws one |
| "I have a real job posting" | Uses the link, PDF or text that you put in the chat |
| "Yes, switch to his voice" | Accepts the voice the interviewer offers |
| "Switch to a British female voice" | Changes the interviewer's voice |
| "Which voices do you have, with accent and gender?" | Lists the voices |
| "Use a Canadian accent for the whole interview" | Changes the accent until the end |
| "Can you repeat that?" / "Slower, please" | Repeats or slows down |
| "Give me a minute" / "Let's pause" | Pauses (see the 10-minute limit below) |
| **"Let's finish the interview"**, then **"Yes, generate the report"** | Ends and builds the report |
| **"Stop, no report"** | Ends without a report and deletes the recording |

The requests about voice and accent are for a Claude voice call. In the other apps, choose the voice in their own settings. The rest works anywhere.

In a Claude voice call, the voice changes only when you ask for it or accept the offer. The accents found there so far are American, British, Canadian and French; this may change.

## Your audio

Only with pronunciation evaluation on:

- The microphone is recorded only during the interview, and the file stays on your computer.
- It is deleted as soon as it has been measured.
- If you leave without finishing, it deletes itself: 10 minutes of silence stop the recording, and it is deleted at most 30 minutes later.
- To delete it at once, say "Stop, no report", or run `python scripts/interview.py cleanup`.

Headphones help, so the microphone does not pick up the interviewer.

## The pages

In your folder: `index.html` (dashboard with your progress) and, in `interviews/`, one `english-tech-interview-YYYY-MM-DD-HH-MM.html` per interview. They work offline. In Spanish, the interface is translated and the explanations written for each interview stay in English. You can switch language (English, Portuguese or Spanish) and theme (light / dark), and create an image to share your progress or one interview. For LinkedIn, X and WhatsApp, one click copies the image and opens the site with your text, and you paste the image. For Instagram, which needs a file, one click downloads the image, copies the text and opens the site: click Create (+), choose the image and paste the text. Nothing is posted for you.

## Privacy

- The scripts upload nothing. They only download the speech model and its libraries, if you asked for them.
- **The conversation itself goes through the AI provider that you use**, under its terms. Do not say anything confidential about your employer or clients.
- Your settings are in `~/.english-tech-interview/config.json`, outside the skill folder.

## Commands

The agent runs these for you. From the skill folder (use `python3` if needed): `python scripts/interview.py <command>`

| Command | What it does |
|---|---|
| `status` | Shows whether setup is done, your preferences and the speech model state |
| `setup [--name X] [--topics "A; B" \| default] [--technologies "X; Y"] [--job "..."] [--folder PATH] [--pronunciation on\|off]` | First setup and later changes; only what you give changes |
| `speech check \| install [--model M] \| status [--wait SECONDS] \| remove` | Manages the speech model; the download runs in the background |
| `start` | Starts an interview |
| `transcript --id ID` | Collects the conversation |
| `pronunciation --id ID` | Shows the pronunciation results |
| `discard --id ID` | Ends an interview without a report and deletes the recording |
| `cleanup` | Deletes leftover recordings |
| `build --id ID [--open]` | Builds a report |
| `index [--open]` | Rebuilds the dashboard |
| `mic [--test]` | Lists microphones, or tests the level |
| `config [--microphone "NAME"]` | Shows the settings, or chooses the microphone |

## Limits

- Levels and scores are estimates made by an AI. They are **not a certificate**.
- Pronunciation results are a hint: noise or an unusual name can look like a mistake.
- Recording is tested on Windows. **macOS and Linux are not tested yet.** Linux may need `sudo apt install libportaudio2 python3-venv`.

## Folder structure

```
english-tech-interview/      the skill
  SKILL.md                   instructions for the agent
  VERSION                    version of the skill
  scripts/                   Python scripts
  assets/                    scenarios and page styles
  references/                assessment guide
  licenses/                  third-party notices

your reports folder/
  index.html                 dashboard
  interviews/                one page per interview
  .work/                     assessments, transcripts, temporary audio
  .speech/                   Python environment and speech model
```

## Uninstall

1. Delete the skill folder.
2. Delete `~/.english-tech-interview`.
3. In your reports folder, delete `.speech` (model and libraries), and the rest if you do not want to keep your history.

## Licence

[MIT](LICENSE). Third-party work and downloads: [licenses/README.md](licenses/README.md).
