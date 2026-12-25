# SkillBridge Career Lab

## Windows quick start

Extract the ZIP and open PowerShell in the folder containing manage.py.
Use Python 3.14. The compiled CSS is included. For CSS development see README.md.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Visit http://127.0.0.1:8000/ and sign in as a student. Select Career Lab.
This source distribution starts with an empty database. For example accounts
follow the seed_demo instructions in README.md after migrating. Alternatively,
register faculty and publish opportunities, then add skills and projects as a student.
Keep your existing database and private media backed up separately.

## Enable full AI locally

Install Ollama from https://ollama.com/ on the computer running Django.
Start Ollama and download both models once. Stop Django with Ctrl+C,
then run these commands in the same PowerShell window.

```powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
$env:SKILLBRIDGE_AI = "1"
.\.venv\Scripts\python.exe manage.py runserver
```

The switch lasts for the current terminal. Optional overrides are SB_CHAT_MODEL
and SB_EMBED_MODEL. The local service must listen on 127.0.0.1:11434.
No paid API key is required. Allow time for model loading. If calls time out
or the switch is off, the UI labels the simpler results. Check ollama list,
then try ollama run llama3.2:3b and retry. Hybrid matches should show AI embeddings.

## Try the tools

1. Add a project and skills. Compare open roles. The score combines 70% existing
   weighted skill fit with 30% cosine similarity (clipped to 0–100) or keyword
   overlap. Roles without requirements use similarity alone. Scores are heuristics.
2. Upload a text PDF in My profile. Select a role to compare catalogue mentions
   and request edits. Up to five pages are read, with 6,500 characters sent to Ollama.
3. Enter a public GitHub username. Internet access is required. The analyzer ranks
   original repositories by keyword overlap and sends up to five metadata records
   to Ollama. It does not inspect code or verify ownership.
4. Ask about a specific topic. The assistant retrieves up to three open listings
   by question similarity and uses profile evidence and skill gaps to generate
   a cited answer. Check source links. Without generation it shows retrieval only.
5. Choose a role and answer three questions. Restart to clear the current round.
   Questions and answers live in the Django session until restart or session expiry.
   Without AI, questions use templates and feedback uses answer length.

## Scope

Designed for local development and small academic datasets. Requests run synchronously.
Keep the model service private. Before public deployment add rate limits, background
processing, PDF resource isolation and a retention policy. Review suggestions manually.
No generated result changes a profile, application or faculty ranking.
