"""One-time local configuration; the API key is never printed or committed."""
from getpass import getpass
import json
import os
from pathlib import Path

def main():
    path = Path(__file__).resolve().parent / ".streamlit" / "secrets.toml"
    if path.exists():
        print("A secrets.toml already exists. Edit its GROQ_API_KEY if you need to replace it.")
        return
    key = getpass("Paste your NEW Groq API key (input hidden): ").strip()
    if not key.startswith("gsk_") or any(ch.isspace() for ch in key):
        print("Invalid key format. No file was written.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation prevents accidental overwrite of existing configuration.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("GROQ_API_KEY = " + json.dumps(key) + "\n")
    print("Saved locally. CodeForge AI will load the key automatically.")

if __name__ == "__main__":
    main()
