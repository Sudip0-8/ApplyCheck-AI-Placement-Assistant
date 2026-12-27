# ApplyCheck
A local Python assistant for the Topmate AI Engineering internship. It distinguishes the campus Google Form from the employer's email instructions and checks a list of completed fields. No submission, personal values or API keys required.

## Run
Extract the archive. In this folder run `python agent.py` (Python 3.9+, standard library only, or `py agent.py` on Windows). Enter labels such as `Branch, Degree, CGPA`. Ask one question at a time.

- What is missing?
- Is GitHub mandatory on the form?
- Do I need a repository for email and the form?
- What skills are required?
- Type quit to exit.

## How it works
The offline route uses keyword policies and binary TF-IDF cosine similarity across eight manually indexed topics. A checklist function compares exact field labels, ignoring case. The answer includes the selected route and, for retrieved summaries, its source. This mode is deterministic and does not run a language model.

Optional experimental agent mode uses a running local chat-completions server on port 11434 with a compatible model already installed. Run `python agent.py MODEL_NAME` with your actual model name. For supported search requests the model can request searches, inspect field completeness and select a returned answer in up to four turns. Only local functions are allowed. Invalid calls fall back to offline routing. The model may select the wrong observation. No live LLM results are claimed.

## Reproduce
Run these from this directory. Each command overwrites its own results file.

    python evaluate.py --baseline
    python evaluate.py
    python probes.py

See [evaluation](Evaluation.md). The source summaries are based on Topmate AI Engineering Intern JD.pdf, pages 1–2, and the [application form](https://docs.google.com/forms/d/e/1FAIpQLSeDeG2yxfFuQ9NpFQG3TN6wbOAplw8WKlWPGUh2fSkyr7Ai2w/viewform). No automatic updates. Confirm dates with the placement cell.

## Peer trial
Ask a classmate to run the checklist and ask their own question. Record the question, expected outcome, actual answer and correction with permission. Keep identifying information out of the repository.

This prototype and its tests were generated with AI assistance. No peer trial has been documented.
