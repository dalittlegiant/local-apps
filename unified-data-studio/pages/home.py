"""Dav Data Studio home — entry to the 5 pillars and their tools."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from suite_theme import PILLAR_BLOBS, asset_data_uri, inject_suite_theme  # noqa: E402

inject_suite_theme("home")

PILLARS = [
    ("bi", "BI & Data Engineering", "#2563EB",
     "Metadata, SQL, sanitization and data-quality tooling for Power BI work.",
     [("Metadata & DAX Editor", "Extract, edit, and save TMDL metadata in place."),
      ("DuckDB SQL & Diff Sandbox", "Run SQL over local Parquet, CSV, or Excel files with version diffs."),
      ("Messy Excel Sanitizer", "Batch Excel and CSV intake with a repeatable sanitization pipeline."),
      ("Data Quality Watchdog", "Pre-refresh health checks, schema drift comparison, and report cards."),
      ("Workspace Data Manager", "Browse and maintain central workspace_master.db records locally.")]),
    ("governance", "Governance & Security", "#059669",
     "Access audits, RLS governance, and safe sharing with AI.",
     [("Security Command Center", "Audit RLS rules, track permission deltas, and review access logs."),
      ("Source Masking Tool", "Mask sensitive source code before sharing with AI and unmask after.")]),
    ("design", "Design & Visual Studio", "#9333EA",
     "Themes, decks, diagrams, and standalone exports.",
     [("Power BI Theme & UI Studio", "Design, preview, and export consistent Power BI report theme JSON."),
      ("Auto-PPT Playbook Builder", "Build annotated screenshot decks and mail-merge PowerPoint playbooks."),
      ("Interactive Flowchart Studio", "Build decision trees and SOP diagrams with HTML and Mermaid export."),
      ("Stlite Sandbox Builder", "Package Python apps into standalone offline WebAssembly HTML files.")]),
    ("comms", "Project, Meeting & Comms", "#EA580C",
     "Requirement capture, triage, minutes, and stakeholder comms.",
     [("BI Requirement & Meeting Hub", "Capture BI requests, run a triage board, and generate meeting minutes."),
      ("Corporate Comms & PDF Toolkit", "Draft stakeholder communications and run offline PDF utilities.")]),
    ("ai", "AI, Study & Knowledge", "#DB2777",
     "Prompt tooling, privacy masking, and the snippet vault.",
     [("AI Prompt & Privacy Hub", "Assemble structured prompts with a reversible local PII masker."),
      ("Knowledge & Snippet Vault", "Searchable DAX, M, Python, R, and SQL snippet library and study notes.")]),
]

page_map = st.session_state.get("_dds_page_map", {})

# ---------- Hero ----------
with st.container(border=True, key="dds-home-hero"):
    uri = asset_data_uri("blob-hero-cluster.png")
    if uri:
        st.markdown(
            f"<div style='text-align:center;margin-bottom:16px;'>"
            f"<img src='{uri}' style='width:560px;max-width:100%;"
            f"filter:drop-shadow(0 18px 32px rgba(99,102,241,0.17));' />"
            f"</div>",
            unsafe_allow_html=True,
        )
    st.markdown(
        "<h1 class='dds-hero-title'>Dav Data Studio</h1>"
        "<p class='dds-hero-sub'>Local Python and Power BI utilities "
        "running privately on your machine.</p>",
        unsafe_allow_html=True,
    )
    if st.button("Open Metadata & DAX Editor", type="primary"):
        target = page_map.get("Metadata & DAX Editor")
        if target is not None:
            st.switch_page(target)

# ---------- Pillar sections ----------
for idx, (key, name, hex_color, desc, tools) in enumerate(PILLARS):
    uri = asset_data_uri(PILLAR_BLOBS[key])
    img_html = f"<img src='{uri}' alt='' />" if uri else ""
    sep = " is-sep" if idx else ""
    st.markdown(
        f"<div class='dds-pillar-head{sep}'>{img_html}"
        f"<div><h2>{name}</h2>"
        f"<p class='dds-pillar-desc'>{desc}</p></div></div>",
        unsafe_allow_html=True,
    )
    ncols = 3 if len(tools) > 4 else 2
    for row_start in range(0, len(tools), ncols):
        cols = st.columns(ncols, gap="medium")
        for col, (tool_name, tool_desc) in zip(
                cols, tools[row_start:row_start + ncols]):
            with col:
                slug = tool_name.lower().replace(" ", "-").replace("&", "and")
                with st.container(border=True,
                                  key=f"dds-card-{key}-{slug}"):
                    target = page_map.get(tool_name)
                    if target is not None:
                        st.page_link(target, label=tool_name,
                                     use_container_width=True)
                    else:
                        st.markdown(f"**{tool_name}**")
                    st.caption(tool_desc)
