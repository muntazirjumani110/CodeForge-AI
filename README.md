# ⚡ CodeForge AI
**AI Python coding workspace · Developed by Muntazir Jumani**

An independent Streamlit adaptation of the Groq Coding Agent notebook, with a dark teal workspace, AI tool-calling loop, model selection, syntax checking, iterative repair, editable files, activity logs and downloads.

## Run on Windows (VS Code / PowerShell)
1. Extract this ZIP and open its `CodeForge_AI` folder in VS Code.
2. Create a virtual environment and install dependencies:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe setup_key.py
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```
3. Open the localhost link printed by Streamlit. The app loads the key saved by setup_key.py automatically. Choose a model and enter a task.
4. Find keys at https://console.groq.com/keys. If a key was shared in chat, revoke it and use a fresh one. The one-time setup stores your key in .streamlit/secrets.toml, which is excluded by .gitignore. Never commit a key into GitHub.

## Optional local execution (Docker)
By default CodeForge checks the syntax of generated code, **not** whether its runtime output is correct. This default is appropriate for Streamlit Community Cloud and environments where executing arbitrary Python is unsafe.

If you have Docker Desktop installed and running, prepare the Python image locally and opt in:
```powershell
docker pull python:3.12-slim
$env:CODEFORGE_ENABLE_DOCKER="1"
.\.venv\Scripts\python.exe -m streamlit run app.py
```
Select Local Docker execution in the sidebar and explicitly authorize it. Each execution uses a constrained container, no network, a read-only code mount, no application secrets passed to it, memory/CPU limits, a 15-second time limit, and limited output. Only Python standard-library programs are supported in this base image. Docker is not a perfect security boundary; run only trusted tasks on a non-sensitive, updated local development machine. Never enable this setting on a public shared deployment.

## Streamlit Community Cloud
Push the project files to your GitHub repository (do not include real API keys). Create a Streamlit app pointing to `app.py` and add your Groq key to app secrets if desired:
```toml
GROQ_API_KEY = "paste-your-key-here"
```
Alternatively, each user can enter their own key in the sidebar. Keep Docker mode disabled. A shared API key means visitors may consume your quota; for a public app, use per-user keys or add access control. Availability and limits of hosted service and Groq models may change. Custom model ID is supported.

## Agent workflow
1. Think — ask Groq for the next action.
2. Act — write Python files into an in-memory per-session workspace.
3. Check — run static syntax checks; optionally execute locally via Docker.
4. Repair — feed errors back into Groq for iterative fixes.
5. Finish — view actual validation evidence, edit and export files.

Generated files are session-local and lost on restart unless downloaded. Syntax success does not imply functionality, security or correctness. Review generated code before using it. No API key is added to generated files automatically.

## Tests
```bash
python -m unittest -v test_agent
```
These tests use fake model responses and require no API key or external packages. End-to-end use needs Streamlit, Groq and a valid key; optional execution also needs Docker.
