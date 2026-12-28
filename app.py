"""CodeForge AI — interactive coding workspace by Muntazir Jumani."""
import hashlib
import os
import streamlit as st
from groq import Groq
from agent_core import MODELS, check_code, docker_enabled, run_agent, run_isolated, zip_files

st.set_page_config(page_title="CodeForge AI | Muntazir Jumani", page_icon="⚡", layout="wide",
                   initial_sidebar_state="expanded")
st.markdown("""
<style>
.stApp {background: radial-gradient(ellipse at 80% 0%, #192b3a 0%, #101521 37%, #0b1019 75%);}
[data-testid="stSidebar"] {background:#101826;border-right:1px solid #263344;}
.block-container {max-width:1200px;padding-top:2.3rem;padding-bottom:3rem;}
.hero {padding:28px 30px;border-radius:18px;border:1px solid #324457;background:linear-gradient(115deg,#172537,#142132 55%,#193a3d);margin-bottom:20px}
.signature {display:inline-flex;align-items:center;gap:10px;margin-top:20px;color:#e6f8f5;font-size:13px;}
.signature-mark {display:inline-grid;place-items:center;width:34px;height:34px;border-radius:10px;background:#2b615e;color:#9ff5e7;font-weight:800;letter-spacing:-1px;}
.signature small {display:block;color:#a3b7c4;font-size:11px;margin-bottom:2px;}
.kicker {font-size:12px;color:#55e4ce;font-weight:700;letter-spacing:2px}
.hero h1 {font-size:clamp(32px,5vw,48px);letter-spacing:-2px;margin:4px 0 6px;color:#f4f7fc;font-weight:800}
.hero p {color:#adbed0;font-size:15px;margin:0;line-height:1.65}
[data-testid="stMetric"] {border:1px solid #2b394a;background:#131d2a;padding:14px 16px;border-radius:13px}
[data-testid="stMetricLabel"] {color:#9dacbd}
.stButton>button[kind="primary"], .stDownloadButton>button[kind="primary"] {background:linear-gradient(100deg,#25b7a5,#5bbce3);color:#08151c;font-weight:750;border:none}
.stButton>button {border-radius:10px;min-height:42px;}
[data-testid="stTextArea"] textarea {border-radius:12px;font-family:inherit}
footer {visibility:hidden}
.smallprint {font-size:12px;color:#91a4b5;text-align:center;margin-top:34px}
</style>
<div class="hero"><div class="kicker">⚡ CODEFORGE AI</div>
<h1>Build smarter. Code faster.</h1>
<p>Your AI-powered Python workspace for generating, checking, editing and downloading code.</p><div class="signature"><span class="signature-mark">MJ</span><span><small>Designed &amp; developed by</small><strong>Muntazir Jumani</strong></span></div></div>
""", unsafe_allow_html=True)

def configured_key():
    value = os.getenv("GROQ_API_KEY", "")
    if value:
        return value
    try:
        return st.secrets.get("GROQ_API_KEY", "")
    except (FileNotFoundError, KeyError):
        return ""

if "result" not in st.session_state:
    st.session_state.result = None
if "run_id" not in st.session_state:
    st.session_state.run_id = 0
if "task" not in st.session_state:
    st.session_state.task = ""
if "manual_result" not in st.session_state:
    st.session_state.manual_result = None

with st.sidebar:
    st.title("⚡ CodeForge AI")
    st.caption("AI coding workspace")
    st.divider()
    st.subheader("Configuration")
    key = configured_key()
    if key:
        st.success("Groq API key loaded automatically.")
    else:
        entered_key = st.text_input("Groq API key", type="password",
                                    placeholder="gsk_...", help="Stored only in this session, not in generated files.")
        key = entered_key.strip()
        st.caption("🔑 Key configured" if key else "No API key configured")
        st.caption("For permanent local setup, run python setup_key.py once.")
        st.markdown("[Get a Groq API key](https://console.groq.com/keys)")
    selection = st.selectbox("AI model", [*MODELS, "Custom model ID"])
    model = MODELS.get(selection) if selection in MODELS else st.text_input("Model ID", "openai/gpt-oss-120b")
    steps = st.slider("Maximum agent steps", 3, 12, 8)
    st.divider()
    st.subheader("Execution mode")
    execute = False
    if docker_enabled():
        mode = st.radio("Validation", ["Syntax check only", "Local Docker execution"])
        if mode == "Local Docker execution":
            execute = st.checkbox("I authorize running generated Python in a local isolated Docker container.")
    else:
        st.info("Syntax check mode · safe for hosted deployments. Local Docker execution is disabled.")
    st.caption("API availability, model access and rate limits depend on your Groq account.")
    st.divider()
    if st.button("＋ New workspace", use_container_width=True):
        st.session_state.result = None
        st.session_state.manual_result = None
        st.session_state.run_id += 1
        st.session_state.task = ""
        st.rerun()
    st.markdown("""
    <div style="display:flex;align-items:center;gap:12px;padding:13px;background:#192535;border:1px solid #324457;border-radius:13px;">
        <span class="signature-mark">MJ</span>
        <span><strong style="color:#e6f8f5;">Muntazir Jumani</strong><br><span style="font-size:12px;color:#a3b7c4;">Developer &amp; creator</span></span>
    </div>
    """, unsafe_allow_html=True)
    st.caption("Python • GroqCloud • Streamlit")

st.subheader("Describe what you want to build")
examples = [
    ("📊 Student marks", "Create marks.py with five students, print average marks, and find the top student."),
    ("🧮 Calculator", "Create a Python calculator with functions for addition, subtraction, multiplication and division, plus example calls and error handling."),
    ("📁 CSV analysis", "Create analyze.py that reads a sample sales CSV, calculates totals by category, and prints a report. Include a built-in sample if no file exists."),
]
cols = st.columns(3)
for col, (label, example) in zip(cols, examples):
    if col.button(label, use_container_width=True):
        st.session_state.task = example
task = st.text_area("Coding task", key="task", label_visibility="collapsed", height=135,
                    placeholder="Example: Build a Python program to manage a student database...")
go = st.button("⚡ Generate & validate", type="primary", use_container_width=True,
               disabled=not bool(task.strip() and key and model))
if not key:
    st.caption("Add your Groq API key in the sidebar to get started.")
if go:
    st.session_state.run_id += 1
    st.session_state.manual_result = None
    st.session_state.result = None
    progress = st.empty()
    current = st.empty()
    def on_event(event):
        progress.progress(min(event["step"] / steps, 1.0),
                          text=f"Agent step {event['step']} of {steps}")
        current.caption(f'{event["action"]} · {event["filename"] or event["detail"][:120]}')
    with st.spinner("Generating and validating code…"):
        client = Groq(api_key=key, max_retries=2, timeout=30)
        st.session_state.result = run_agent(client, model, task.strip(), steps, execute, on_event)
    progress.empty()
    current.empty()

result = st.session_state.result
if result:
    files = result["files"]
    checks = result["checks"]
    syntax_count = sum(v[0] for k,v in checks.items() if not k.startswith("run:"))
    runs = sum(v[0] for k,v in checks.items() if k.startswith("run:"))
    st.divider()
    a,b,c,d = st.columns(4)
    a.metric("Files generated", len(files))
    b.metric("Syntax checks", syntax_count)
    c.metric("Successful runs", runs if result["execution"] else "Off")
    d.metric("Agent steps", max((e["step"] for e in result["events"]), default=0))
    if result["completed"]:
        st.success("Agent workflow completed." + (" Runtime execution was enabled." if result["execution"] else " Syntax checks only; runtime not tested."))
    else:
        st.warning("Agent workflow incomplete. Review the files and logs.")
    code_tab, logs_tab, summary_tab = st.tabs(["⌘ Code workspace", "↗ Agent activity", "✦ AI summary"])
    with code_tab:
        if files:
            selected = st.selectbox("Generated files", list(files), key=f"select_{st.session_state.run_id}")
            # Retain separate editor contents per file for the current generation.
            editor_keys = {name:f'edit_{st.session_state.run_id}_{name}' for name in files}
            edited = st.text_area("Python editor", value=files[selected], height=340,
                                  key=editor_keys[selected])
            current_files = {name:st.session_state.get(editor_keys[name], code) for name,code in files.items()}
            current_files[selected] = edited
            if edited != files[selected]:
                st.info("Edited code has not been validated by the original agent workflow.")
            with st.expander("Syntax-highlighted preview"):
                st.code(edited, language="python", line_numbers=True)
            x,y,z = st.columns(3)
            if x.button("✓ Check syntax", use_container_width=True):
                ok, output = check_code(edited, selected)
                st.session_state.manual_result = (selected, hashlib.sha256(edited.encode()).hexdigest(), ok, output)
            y.download_button("↓ Download Python", edited, selected, "text/x-python", use_container_width=True)
            z.download_button("↓ Download ZIP", zip_files(current_files), "codeforge_project.zip",
                              "application/zip", use_container_width=True)
            if execute and st.button("▶ Run current code in Docker", use_container_width=True):
                with st.spinner("Running in local container…"):
                    ok, output = run_isolated(current_files, selected)
                st.session_state.manual_result = (selected, hashlib.sha256(edited.encode()).hexdigest(), ok, output)
            manual = st.session_state.manual_result
            if manual and manual[:2] == (selected, hashlib.sha256(edited.encode()).hexdigest()):
                st.success("Check succeeded") if manual[2] else st.error("Check failed")
                st.code(manual[3], language="text")
            original_run = checks.get("run:"+selected)
            if original_run and current_files == files:
                st.markdown("**Agent terminal output**")
                st.code(original_run[1], language="text")
        else:
            st.info("No files were created. Try again after checking the activity log.")
    with logs_tab:
        st.caption("Tool activity from the actual agent workflow.")
        for e in result["events"]:
            icon = {"success":"🟢", "error":"🔴", "warning":"🟠", "info":"🔵"}[e["status"]]
            with st.expander(f'{icon} Step {e["step"]} · {e["action"]} {e["filename"]}', expanded=e["status"]=="error"):
                st.code(e["detail"], language="text")
    with summary_tab:
        st.markdown(result["answer"])
        st.caption(f'Model: {result["model"]} · {"Docker execution" if result["execution"] else "Syntax only"}')
else:
    st.divider()
    a,b,c = st.columns(3)
    with a:
        st.markdown("### 01 · Generate")
        st.caption("Turn natural-language tasks into real Python files.")
    with b:
        st.markdown("### 02 · Validate")
        st.caption("Inspect syntax, repair errors and optionally execute locally.")
    with c:
        st.markdown("### 03 · Export")
        st.caption("Edit files directly and download source code or a ZIP.")
st.markdown('<div class="smallprint">CodeForge AI · Designed & developed by Muntazir Jumani</div>', unsafe_allow_html=True)
