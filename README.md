# Everyday Task Link Explorer

A minimal conversational GenAI research prototype exploring whether an activity
already underway or about to happen can provide a practical entry point into an
intended but unstarted self-care or household task.

## Research focus

The prototype explores possible activity-task links involving routes, nearby
objects, waiting periods, shared locations, and preparatory steps. It supports
three levels of system initiative:

1. **User-led** — the user introduces a possible link.
2. **Guided questions** — the system asks focused contextual questions.
3. **Direct suggestions** — the system proposes up to two tentative links.

Users remain free to accept, modify, or reject every suggestion. The prototype
does not assume that a useful link always exists or that a link will necessarily
make task initiation easier.

## Research context

This is an early concept prototype for planned HCI research concerning everyday
task initiation among adults with ADHD. Its interaction design will be refined
through diary research, interviews, and participatory design before evaluation.

## Status and limitations

- The prototype has not been clinically or empirically validated.
- Suggested links may not fit a user's situation.
- The current prompt is exploratory and is not a final intervention design.
- The prototype is not a diagnostic, therapeutic, or clinical tool.

## Privacy

Do not enter names, diagnoses, contact details, or other sensitive personal
information. Messages entered into the prototype are sent to the Gemini API to
generate responses. This repository does not implement a research-data database
or informed-consent workflow and should not be used unchanged for a participant
study.

## Run the web app locally

```bash
git clone https://github.com/XiaoqianShi0416/adhd-companion.git
cd adhd-companion
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` locally:

```toml
GEMINI_API_KEY = "your-api-key"
```

Do not commit this file. Then start the web app:

```bash
python -m streamlit run app.py
```

## Run the terminal version

Set the API key for the current terminal session.

Windows PowerShell:

```powershell
$env:GEMINI_API_KEY = "your-api-key"
python main.py
```

macOS/Linux:

```bash
export GEMINI_API_KEY="your-api-key"
python main.py
```

## Deployment

The Streamlit Community Cloud entrypoint is `app.py`. Changes pushed to the
configured GitHub branch are reflected in the deployed app. Store
`GEMINI_API_KEY` in Streamlit Community Cloud's Secrets settings, never in this
repository.
