"""Dav Data Studio — unified launcher.

Shell for the monorepo's local productivity OS. `st.navigation` with five
pillars; every tool is a self-contained script:

- suite pages live in `pages/` (no `st.set_page_config` — owned here),
- standalone suite apps live in `../<app>/app.py` (same rule; each app's
  `app.py` bootstraps its own directory onto `sys.path` so local imports
  work both standalone and through this launcher).

Run with:  streamlit run launcher.py
Requires:   streamlit>=1.36  (for st.navigation / st.Page)
"""

import streamlit as st

st.set_page_config(
    page_title="Dav Data Studio",
    page_icon="🧰",
    layout="wide",
)

from suite_theme import inject_suite_theme

inject_suite_theme()

with st.sidebar:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:10px;padding:2px 8px 0;">
          <div style="width:16px;height:16px;border-radius:9999px;background:radial-gradient(circle at 30% 30%, #C7D2FE 0%, #6366F1 52%, #09090B 100%);box-shadow:0 2px 8px rgba(99,102,241,0.28);flex:none;"></div>
          <div style="font-size:16px;font-weight:700;letter-spacing:-0.03em;color:#09090B;">Dav Data Studio.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Everything runs on this machine. Nothing is sent anywhere.")

pages = {
        "": [
            st.Page("pages/home.py", title="Home",
                    icon=":material/auto_awesome:", default=True),
        ],
        "BI & Data Engineering": [
            st.Page("pages/metadata_dax_editor.py",
                    title="Metadata & DAX Editor",
                    url_path="metadata-dax-editor"),
            st.Page("../data-diff-duckdb-sandbox/app.py",
                    title="DuckDB SQL & Diff Sandbox",
                    url_path="sql-sandbox-diff"),
            st.Page("../messy-excel-sanitizer/app.py",
                    title="Messy Excel Sanitizer",
                    url_path="excel-sanitizer"),
            st.Page("../data-quality-watchdog/app.py",
                    title="Data Quality Watchdog",
                    url_path="data-quality-watchdog"),
            st.Page("pages/workspace_manager.py",
                    title="Workspace Data Manager",
                    url_path="workspace-data-manager"),
        ],
        "Governance & Security": [
            st.Page("pages/security_command_center.py",
                    title="Security Command Center",
                    url_path="security-command-center"),
            st.Page("../source-masking-tool/app.py",
                    title="Source Masking Tool",
                    url_path="source-masking-tool"),
        ],
        "Design & Visual Studio": [
            st.Page("pages/theme_ui_studio.py",
                    title="Power BI Theme & UI Studio",
                    url_path="theme-ui-studio"),
            st.Page("../auto-ppt-playbook-builder/app.py",
                    title="Auto-PPT Playbook Builder",
                    url_path="ppt-playbook-builder"),
            st.Page("../interactive-flowchart-studio/app.py",
                    title="Interactive Flowchart Studio",
                    url_path="flowchart-studio"),
            st.Page("../mobile-stlite-sandbox-builder/app.py",
                    title="Stlite Sandbox Builder",
                    url_path="stlite-sandbox-builder"),
        ],
        "Project, Meeting & Comms": [
            st.Page("../bi-requirement-meeting-hub/app.py",
                    title="BI Requirement & Meeting Hub",
                    url_path="meeting-hub"),
            st.Page("../office-comms-pdf-toolkit/app.py",
                    title="Corporate Comms & PDF Toolkit",
                    url_path="comms-pdf-toolkit"),
        ],
        "AI, Study & Knowledge": [
            st.Page("../ai-prompt-privacy-hub/app.py",
                    title="AI Prompt & Privacy Hub",
                    url_path="prompt-privacy-hub"),
            st.Page("../knowledge-snippet-vault/app.py",
                    title="Knowledge & Snippet Vault",
                    url_path="snippet-vault"),
        ],
    }
st.session_state["_dds_page_map"] = {
    p.title: p for group in pages.values() for p in group
}
pg = st.navigation(pages, expanded=True)
pg.run()
