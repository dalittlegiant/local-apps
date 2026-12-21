"""Dav Data Studio suite theme — one look for every local app.

Canonical copy lives in unified-data-studio/; identical copies sit in
every app dir (same convention as workspace_db.py). Edit here first,
then sync the copies.

Design: "Sunlit Gallery & Editorial Pill" — gallery-white canvas with
soft peripheral pastel washes (pillar-tinted), light pill sidebar with
an elevated white active pill, huge tight-tracked grotesque titles with
italic-serif accent words (Markdown *word* in st.title), black pill
CTAs, capsule tabs, and a smooth rerun-safe motion system. 100% local:
system font stacks only, zero external assets.

Usage:
    from suite_theme import inject_suite_theme
    inject_suite_theme("bi")          # standalone app, after set_page_config
    inject_suite_theme()              # launcher / suite pages (base + rail)

Pair with the [theme] block in .streamlit/config.toml:
    primaryColor = "#09090B", backgroundColor = "#FFFFFF",
    secondaryBackgroundColor = "#F4F5F7", textColor = "#09090B",
    font = "sans serif"
"""

import base64
from functools import lru_cache
from pathlib import Path

import streamlit as st

PILLARS = {
    # key: (solid, rgb, wash, counter_wash, tint, border)
    "bi": ("#2563EB", "37, 99, 235", "rgba(37, 99, 235, 0.09)",
           "rgba(220, 194, 255, 0.34)", "#EFF5FF", "#C7DBFC"),
    "governance": ("#059669", "5, 150, 105", "rgba(5, 150, 105, 0.09)",
                   "rgba(182, 196, 255, 0.34)", "#ECF9F4", "#BFE8DA"),
    "design": ("#9333EA", "147, 51, 234", "rgba(147, 51, 234, 0.09)",
               "rgba(176, 206, 255, 0.36)", "#F7F0FE", "#E3CBFA"),
    "comms": ("#EA580C", "234, 88, 12", "rgba(234, 88, 12, 0.09)",
              "rgba(184, 198, 255, 0.36)", "#FEF3EC", "#FAD6C0"),
    "ai": ("#DB2777", "219, 39, 119", "rgba(219, 39, 119, 0.09)",
           "rgba(182, 196, 255, 0.34)", "#FDF0F6", "#F6C8DE"),
}

_BASE_CSS = """
<style>
:root {
    --pillar-accent: __ACCENT__;
    --pillar-rgb: __RGB__;
    --pillar-wash: __WASH__;
    --pillar-counter-wash: __COUNTER__;
    --pillar-tint: __TINT__;
    --pillar-border: __BORDER__;
    --bg-canvas: #FFFFFF;
    --bg-surface: #FFFFFF;
    --bg-capsule: #F2F4FA;
    --bg-sidebar: #F8F9FF;
    --bg-hover: rgba(79, 70, 229, 0.045);
    --text-primary: #09090B;
    --text-secondary: #4B5066;
    --text-muted: #60647A;
    --border-subtle: #E7E9F4;
    --border-control: #DDE1EE;
    --border-strong: #C7CEE4;
    --font-display: "Segoe UI Variable Display", "Segoe UI Variable",
        -apple-system, BlinkMacSystemFont, "SF Pro Display", system-ui,
        "Helvetica Neue", Arial, sans-serif;
    --font-sans: "Segoe UI Variable Text", "Segoe UI Variable",
        -apple-system, BlinkMacSystemFont, "SF Pro Text", system-ui,
        "Helvetica Neue", Arial, sans-serif;
    --font-serif-accent: "Iowan Old Style", "Palatino Linotype",
        "Sitka Display", Palatino, Georgia, "Liberation Serif",
        "Times New Roman", serif;
    --font-mono: ui-monospace, "Cascadia Code", "SF Mono", Consolas,
        "Liberation Mono", monospace;
    --ease-smooth: cubic-bezier(0.22, 1, 0.36, 1);
    --ease-snappy: cubic-bezier(0.16, 1, 0.3, 1);
    --ease-color: cubic-bezier(0.2, 0, 0, 1);
}

/* ---------- Canvas & pastel washes ---------- */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    font-family: var(--font-sans);
    font-variant-numeric: tabular-nums lining-nums;
    font-optical-sizing: auto;
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
}
[data-testid="stAppViewContainer"] { background: var(--bg-canvas); }
[data-testid="stAppViewContainer"]::before {
    content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background:
        radial-gradient(46% 48% at 6% 88%, var(--pillar-wash) 0%,
            rgba(255,255,255,0) 74%),
        radial-gradient(36% 32% at 94% 10%, var(--pillar-counter-wash) 0%,
            rgba(255,255,255,0) 72%),
        radial-gradient(38% 40% at 94% 88%, rgba(232,212,255,0.16) 0%,
            rgba(255,255,255,0) 72%);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"], footer { display: none !important; }
[data-testid="stToolbar"] { opacity: 0.35; transition: opacity 160ms var(--ease-color); }
[data-testid="stToolbar"]:hover { opacity: 1; }
.block-container, [data-testid="stMainBlockContainer"] {
    padding: 2.25rem 3rem 3.5rem !important; max-width: 1400px;
    position: relative; z-index: 1;
    animation: ddsPageEnter 280ms var(--ease-smooth) both;
}
@keyframes ddsPageEnter {
    from { opacity: 0.01; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes ddsReveal {
    from { opacity: 0.01; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
}
/* Soften Streamlit's stale-rerun dimming: fast reruns never flicker */
[data-testid="stAppViewContainer"] [data-stale="true"] {
    opacity: 0.62 !important;
    transition: opacity 220ms var(--ease-color) 120ms !important;
}

/* ---------- Typography ---------- */
[data-testid="stHeading"] h1, h1 {
    font-family: var(--font-display);
    font-size: clamp(2rem, 3vw, 2.5rem) !important;
    font-weight: 600 !important; line-height: 1.12 !important;
    letter-spacing: -0.038em !important; color: var(--text-primary);
    margin: 0 0 0.35rem 0;
}
[data-testid="stHeading"] h2, h2 {
    font-family: var(--font-display);
    font-size: 20px !important; font-weight: 600 !important;
    line-height: 1.25 !important; letter-spacing: -0.025em !important;
    color: var(--text-primary);
}
[data-testid="stHeading"] h3, h3 {
    font-size: 14px !important; font-weight: 600 !important;
    letter-spacing: -0.012em !important; color: var(--text-primary);
}
[data-testid="stHeading"] h1 em, [data-testid="stHeading"] h2 em {
    font-family: var(--font-serif-accent); font-style: italic;
    font-weight: 400; font-size: 1.06em; letter-spacing: -0.012em;
    padding-right: 0.04em;
}
p, li { font-size: 14px; line-height: 1.58; letter-spacing: -0.006em;
    color: var(--text-primary); }
[data-testid="stCaptionContainer"] { opacity: 1 !important; }
[data-testid="stCaptionContainer"] p, .stCaption p {
    opacity: 1 !important; color: #60647A;
    font-size: 13px; color: var(--text-secondary);
}
code {
    background: var(--bg-capsule); color: var(--text-primary);
    font-family: var(--font-mono);
    font-size: 13px; padding: 2px 5px; border-radius: 5px;
}
hr, [data-testid="stDivider"] { border-color: var(--border-subtle); }

/* ---------- Cards ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 20px !important;
    box-shadow: 0 2px 4px rgba(15,23,42,0.025), 0 12px 32px -14px rgba(99,102,241,0.12);
    transition: border-color 200ms var(--ease-color),
        box-shadow 240ms var(--ease-smooth);
}

/* ---------- Buttons: pill geometry ---------- */
[data-testid="stBaseButton-primary"], [data-testid="baseButton-primary"],
[data-testid="stBaseButton-secondary"], [data-testid="baseButton-secondary"],
[data-testid="stBaseButton-tertiary"], [data-testid="baseButton-tertiary"],
[data-testid="stDownloadButton"] button {
    min-height: 40px; padding: 8px 20px; border-radius: 9999px;
    font-size: 14px; font-weight: 500; letter-spacing: -0.01em;
    line-height: 1.2;
    transition: transform 200ms var(--ease-smooth),
        background-color 180ms var(--ease-color),
        border-color 180ms var(--ease-color),
        box-shadow 220ms var(--ease-smooth),
        color 160ms var(--ease-color);
}
button p, [data-testid="stBaseButton-primary"] p,
[data-testid="baseButton-primary"] p { color: inherit !important; }
[data-testid="stBaseButton-primary"], [data-testid="baseButton-primary"] {
    background: #09090B; color: #FFFFFF; border: 1px solid #09090B;
    box-shadow: 0 2px 6px rgba(9,9,11,0.14), 0 1px 2px rgba(9,9,11,0.08);
}
[data-testid="stBaseButton-primary"]:hover, [data-testid="baseButton-primary"]:hover {
    background: #18181B; border-color: #18181B; color: #FFFFFF;
    transform: translateY(-1.5px);
    box-shadow: 0 8px 20px -4px rgba(9,9,11,0.22), 0 2px 6px rgba(9,9,11,0.09);
}
[data-testid="stBaseButton-primary"]:active, [data-testid="baseButton-primary"]:active {
    background: #000000; transform: translateY(0) scale(0.985);
    transition-duration: 100ms;
    box-shadow: 0 1px 3px rgba(9,9,11,0.16);
}
[data-testid="stBaseButton-secondary"], [data-testid="baseButton-secondary"],
[data-testid="stDownloadButton"] button {
    background: #FFFFFF; color: var(--text-primary);
    border: 1px solid var(--border-control);
    box-shadow: 0 1px 2px rgba(9,9,11,0.04);
}
[data-testid="stBaseButton-secondary"]:hover, [data-testid="baseButton-secondary"]:hover,
[data-testid="stDownloadButton"] button:hover {
    background: var(--bg-capsule); border-color: var(--border-strong);
    color: var(--text-primary); transform: translateY(-1px);
    box-shadow: 0 4px 12px -4px rgba(9,9,11,0.08);
}
[data-testid="stBaseButton-secondary"]:active, [data-testid="baseButton-secondary"]:active,
[data-testid="stDownloadButton"] button:active {
    background: var(--border-subtle); transform: translateY(0) scale(0.985);
    transition-duration: 100ms;
}
[data-testid="stBaseButton-tertiary"], [data-testid="baseButton-tertiary"] {
    background: transparent; color: var(--text-secondary);
    border: 1px solid transparent;
}
[data-testid="stBaseButton-tertiary"]:hover, [data-testid="baseButton-tertiary"]:hover {
    background: rgba(9,9,11,0.045); color: var(--text-primary);
}

/* ---------- Tabs: frosted pill capsule ---------- */
[data-baseweb="tab-list"] {
    display: inline-flex; width: fit-content; max-width: 100%;
    background: var(--bg-capsule); border: 1px solid #EAECEF;
    border-radius: 9999px; padding: 4px; gap: 4px; overflow-x: auto;
}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {
    display: none !important;
}
[data-baseweb="tab"] {
    border-radius: 9999px; padding: 7px 16px; min-height: 34px;
    background: transparent; color: var(--text-secondary);
    font-size: 13.5px; font-weight: 500; border: 1px solid transparent;
    transition: background-color 200ms var(--ease-smooth),
        color 160ms var(--ease-color), border-color 180ms var(--ease-color),
        box-shadow 220ms var(--ease-smooth), transform 100ms var(--ease-smooth);
}
[data-baseweb="tab"]:hover {
    color: var(--text-primary); background: rgba(255,255,255,0.55);
}
[data-baseweb="tab"][aria-selected="true"] {
    background: #FFFFFF; color: var(--text-primary); font-weight: 600;
    border: 1px solid #E8EBF0;
    box-shadow: 0 2px 6px rgba(9,9,11,0.07), 0 1px 2px rgba(9,9,11,0.04);
}
[data-baseweb="tab"][aria-selected="true"]::before {
    content: ""; width: 6px; height: 6px; border-radius: 9999px;
    background: var(--pillar-accent); margin-right: 8px;
    display: inline-block; flex: none;
}
[data-baseweb="tab"]:active { transform: scale(0.985); }
[data-baseweb="tab-panel"] { animation: ddsReveal 180ms var(--ease-smooth) both; }

/* ---------- Metrics ---------- */
[data-testid="stMetric"] {
    background: var(--bg-surface); border: 1px solid var(--border-subtle);
    border-radius: 20px; padding: 20px 22px;
    box-shadow: 0 2px 4px rgba(15,23,42,0.025), 0 12px 32px -14px rgba(99,102,241,0.12);
    transition: transform 240ms var(--ease-smooth),
        box-shadow 240ms var(--ease-smooth),
        border-color 200ms var(--ease-color);
}
[data-testid="stMetric"]:hover {
    transform: translateY(-2px); border-color: #DCDFE6;
    box-shadow: 0 10px 26px -10px rgba(9,9,11,0.09);
}
[data-testid="stMetricLabel"] p {
    font-size: 13px; font-weight: 500; color: var(--text-secondary);
}
[data-testid="stMetricValue"] {
    font-family: var(--font-display);
    font-size: 32px; font-weight: 600; line-height: 1.08;
    letter-spacing: -0.035em; color: var(--text-primary);
    font-variant-numeric: tabular-nums lining-nums;
}
[data-testid="stMetricDelta"] {
    font-size: 13px; font-weight: 500; border-radius: 9999px;
    padding: 2px 10px; width: fit-content;
}

/* ---------- Dataframes & tables ---------- */
[data-testid="stDataFrame"], [data-testid="stDataEditor"] {
    background: #FFFFFF; border: 1px solid var(--border-subtle);
    border-radius: 20px; overflow: hidden;
    box-shadow: 0 2px 4px rgba(15,23,42,0.025), 0 12px 32px -14px rgba(99,102,241,0.12);
}
[data-testid="stElementToolbar"] {
    background: #FFFFFF; border: 1px solid var(--border-control);
    border-radius: 9999px; padding: 3px 6px;
    box-shadow: 0 4px 12px rgba(9,9,11,0.08);
}
[data-testid="stTable"] table { font-variant-numeric: tabular-nums lining-nums; }
[data-testid="stTable"] th {
    background: var(--bg-capsule); font-size: 13px; font-weight: 600;
    color: var(--text-secondary);
}
[data-testid="stTable"] td {
    font-size: 13.5px; color: var(--text-primary); padding: 10px 14px;
    border-bottom: 1px solid #F1F2F6;
}

/* ---------- Inputs ---------- */
[data-testid="stWidgetLabel"] p {
    font-size: 13px; font-weight: 500; color: var(--text-secondary);
}
[data-baseweb="input"], [data-baseweb="base-input"],
[data-baseweb="select"] > div, [data-baseweb="textarea"] {
    background: #FFFFFF !important; border: 1px solid var(--border-control) !important;
    border-radius: 12px !important; min-height: 40px;
    box-shadow: 0 1px 2px rgba(9,9,11,0.025);
    transition: border-color 180ms var(--ease-color),
        box-shadow 200ms var(--ease-smooth),
        background-color 180ms var(--ease-color);
}
[data-baseweb="input"]:hover, [data-baseweb="base-input"]:hover,
[data-baseweb="select"] > div:hover, [data-baseweb="textarea"]:hover {
    border-color: var(--border-strong) !important;
}
[data-baseweb="input"]:focus-within, [data-baseweb="base-input"]:focus-within,
[data-baseweb="select"] > div:focus-within, [data-baseweb="textarea"]:focus-within {
    border-color: #09090B !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.14) !important;
}
[data-baseweb="input"] input, [data-baseweb="base-input"] input,
[data-baseweb="textarea"] textarea { background: transparent !important; }
[data-baseweb="tag"] {
    background: var(--bg-capsule) !important; color: var(--text-primary) !important;
    border: 1px solid var(--border-control); border-radius: 9999px;
    font-size: 13px; font-weight: 500; padding: 2px 10px;
}
[data-baseweb="popover"] {
    background: #FFFFFF; border: 1px solid var(--border-subtle);
    border-radius: 14px;
    box-shadow: 0 12px 32px -6px rgba(9,9,11,0.12), 0 4px 10px -4px rgba(9,9,11,0.06);
}

/* ---------- File uploader ---------- */
[data-testid="stFileUploaderDropzone"] {
    background: rgba(248,250,252,0.90);
    border: 1.5px dashed var(--border-strong);
    border-radius: 20px; padding: 24px 20px;
    transition: background-color 200ms var(--ease-color),
        border-color 200ms var(--ease-color);
}
[data-testid="stFileUploaderDropzone"]:hover {
    background: var(--pillar-tint); border-color: var(--pillar-accent);
}
[data-testid="stFileUploaderFile"] {
    background: #FFFFFF; border: 1px solid var(--border-subtle);
    border-radius: 12px; padding: 10px 14px;
}

/* ---------- Expanders ---------- */
[data-testid="stExpander"] {
    background: #FFFFFF; border: 1px solid var(--border-subtle) !important;
    border-radius: 20px !important; overflow: hidden;
    box-shadow: 0 1px 2px rgba(9,9,11,0.03);
}
[data-testid="stExpander"] summary {
    padding: 14px 18px; font-size: 14px; font-weight: 600;
    color: var(--text-primary);
    transition: background-color 180ms var(--ease-color);
}
[data-testid="stExpander"] summary:hover { background: #F9FAFB; }
[data-testid="stExpander"] summary svg {
    transition: transform 240ms var(--ease-smooth);
}
[data-testid="stExpander"] details[open] > summary {
    border-bottom: 1px solid var(--border-subtle); background: #FAFAFB;
}
[data-testid="stExpanderDetails"] {
    animation: ddsReveal 220ms var(--ease-smooth) both;
}

/* ---------- Alerts: pastel editorial banners ---------- */
[data-testid="stAlert"] {
    border-radius: 16px; border: 1px solid var(--border-subtle);
    padding: 13px 18px; font-size: 13.5px; line-height: 1.5;
    box-shadow: none;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) {
    background: #F0F6FF; border-color: #D4E4FC;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) {
    background: #ECFDF5; border-color: #C3F0DB;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) {
    background: #FFFBEB; border-color: #FDE7A8;
}
[data-testid="stAlert"]:has([data-testid="stAlertContentError"]) {
    background: #FEF2F2; border-color: #FCD5D5;
}

/* ---------- Sidebar: light pill rail ---------- */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #F8F9FF 0%, #F2F4FC 100%);
    border-right: 1px solid var(--border-subtle);
    box-shadow: none;
}
[data-testid="stSidebarContent"] { padding: 20px 14px 24px; }
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label { color: var(--text-secondary); }
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: var(--text-muted); font-size: 13px;
}
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: var(--text-secondary);
}
/* Pillar accents by nav section order (must match launcher section dict) */
ul[data-testid="stSidebarNavItems"] > div:nth-of-type(1) { --acc: #2563EB; --acc-rgb: 37, 99, 235; }
ul[data-testid="stSidebarNavItems"] > div:nth-of-type(2) { --acc: #059669; --acc-rgb: 5, 150, 105; }
ul[data-testid="stSidebarNavItems"] > div:nth-of-type(3) { --acc: #9333EA; --acc-rgb: 147, 51, 234; }
ul[data-testid="stSidebarNavItems"] > div:nth-of-type(4) { --acc: #EA580C; --acc-rgb: 234, 88, 12; }
ul[data-testid="stSidebarNavItems"] > div:nth-of-type(5) { --acc: #DB2777; --acc-rgb: 219, 39, 119; }
header[data-testid="stNavSectionHeader"] p {
    font-size: 13px !important; font-weight: 500 !important;
    color: var(--text-muted) !important;
    margin: 16px 12px 6px;
}
a[data-testid="stSidebarNavLink"] {
    min-height: 36px; padding: 7px 14px; margin: 2px 4px;
    border-radius: 9999px; background: transparent;
    border: 1px solid transparent; gap: 10px;
    transition: background-color 180ms var(--ease-color),
        color 160ms var(--ease-color), border-color 180ms var(--ease-color),
        box-shadow 220ms var(--ease-smooth),
        transform 200ms var(--ease-snappy);
}
a[data-testid="stSidebarNavLink"] p {
    font-size: 13.5px; font-weight: 500; color: var(--text-secondary);
}
a[data-testid="stSidebarNavLink"]::before {
    content: ""; width: 7px; height: 7px; border-radius: 9999px; flex: none;
    background: var(--acc, #09090B); margin-right: 2px;
}
a[data-testid="stSidebarNavLink"]:hover:not([aria-current="page"]) {
    background: rgba(9,9,11,0.045); transform: translateX(2px);
}
a[data-testid="stSidebarNavLink"]:hover p { color: var(--text-primary); }
a[data-testid="stSidebarNavLink"]:active { transform: translateX(1px) scale(0.99); }
a[data-testid="stSidebarNavLink"][aria-current="page"] {
    background: #FFFFFF; border: 1px solid #E8EBF0; transform: translateX(0);
    box-shadow: 0 4px 14px -4px rgba(99,102,241,0.16), 0 1px 2px rgba(9,9,11,0.04);
}
a[data-testid="stSidebarNavLink"][aria-current="page"] p {
    color: var(--text-primary); font-weight: 600;
}
a[data-testid="stSidebarNavLink"][aria-current="page"]::before {
    box-shadow: 0 0 0 3px rgba(var(--acc-rgb, 37, 99, 235), 0.22);
}


/* ---------- Streamlit >= 1.5x React Aria DOM (dual-targeted) ---------- */
[data-testid="stTabs"] [role="tablist"] {
    display: inline-flex; width: fit-content; max-width: 100%;
    background: var(--bg-capsule); border: 1px solid #EAECEF;
    border-radius: 9999px; padding: 4px; gap: 4px; overflow-x: auto;
}
[data-testid="stTab"] {
    border-radius: 9999px; padding: 7px 16px; min-height: 34px;
    background: transparent; color: var(--text-secondary);
    font-size: 13.5px; font-weight: 500; border: 1px solid transparent;
    display: inline-flex; align-items: center; cursor: pointer;
    transition: background-color 200ms var(--ease-smooth),
        color 160ms var(--ease-color), border-color 180ms var(--ease-color),
        box-shadow 220ms var(--ease-smooth), transform 100ms var(--ease-smooth);
}
[data-testid="stTab"] p { font-size: 13.5px; color: inherit; }
[data-testid="stTab"]:hover {
    color: var(--text-primary); background: rgba(255,255,255,0.55);
}
[data-testid="stTab"][aria-selected="true"] {
    background: #FFFFFF; color: var(--text-primary); font-weight: 600;
    border: 1px solid #E8EBF0;
    box-shadow: 0 2px 6px rgba(9,9,11,0.07), 0 1px 2px rgba(9,9,11,0.04);
}
[data-testid="stTab"][aria-selected="true"]::before {
    content: ""; width: 6px; height: 6px; border-radius: 9999px;
    background: var(--pillar-accent); margin-right: 8px; flex: none;
}
[data-testid="stTab"]:active { transform: scale(0.985); }
.react-aria-SelectionIndicator { display: none !important; }
[role="tabpanel"] { animation: ddsReveal 180ms var(--ease-smooth) both; }
[data-testid$="RootElement"] {
    background: #FFFFFF !important; border: 1px solid var(--border-control) !important;
    border-radius: 12px !important; min-height: 40px;
    box-shadow: 0 1px 2px rgba(9,9,11,0.025);
    transition: border-color 180ms var(--ease-color),
        box-shadow 200ms var(--ease-smooth);
}
[data-testid$="RootElement"]:hover { border-color: var(--border-strong) !important; }
[data-testid$="RootElement"]:focus-within {
    border-color: #09090B !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.14) !important;
}
[data-testid$="RootElement"] input,
[data-testid$="RootElement"] textarea { background: transparent !important; }
.react-aria-Select button, .react-aria-ComboBox > div,
[data-testid="stSelectbox"] button[data-rac],
[data-testid="stMultiSelect"] > div > div,
[data-testid="stDateInput"] > div > div {
    background: #FFFFFF !important; border: 1px solid var(--border-control) !important;
    border-radius: 12px !important; min-height: 40px;
    transition: border-color 180ms var(--ease-color),
        box-shadow 200ms var(--ease-smooth);
}
/* Brand wordmark above nav (sidebar user content renders after nav) */
[data-testid="stSidebarContent"] { display: flex; flex-direction: column; }
[data-testid="stSidebarUserContent"] { order: -1; }

/* ---------- Reduced motion ---------- */

/* st.form: single luminous card; submit button pill */
[data-testid="stForm"] {
    background: #FFFFFF !important;
    border: 1px solid #E7E9F4 !important;
    border-radius: 20px !important;
    padding: 24px 26px !important;
    box-shadow: 0 2px 4px rgba(15,23,42,0.025),
        0 12px 32px -14px rgba(99,102,241,0.12) !important;
}
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {
    border-radius: 20px;
    border-color: var(--border-subtle) !important;
}
[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stForm"]),
[data-testid="stVerticalBlock"]:has(> [data-testid="stLayoutWrapper"] > [data-testid="stForm"]) {
    border: none !important; padding: 0 !important;
    box-shadow: none !important; background: transparent !important;
}
[data-testid="stFormSubmitButton"] button,
[data-testid="stBaseButton-primaryFormSubmit"],
[data-testid="stBaseButton-secondaryFormSubmit"] {
    border-radius: 9999px !important;
    padding: 10px 24px !important; min-height: 42px !important;
}
/* Sidebar: no CSS dot where a material icon already renders (Home) */
a[data-testid="stSidebarNavLink"]:has([data-testid="stIconMaterial"])::before {
    display: none !important;
}
[data-testid="stSidebarHeader"] { padding-bottom: 4px !important; }
[data-testid="stSidebarContent"] { padding: 14px 12px 18px !important; }
[data-testid="stSidebarUserContent"] { padding: 0 0 8px !important; }
[data-testid="stSidebarNav"] { padding-top: 4px !important; }
header[data-testid="stNavSectionHeader"] p { margin: 12px 12px 4px !important; }

@media (prefers-reduced-motion: reduce) {
    [data-testid="stMainBlockContainer"],
    [data-baseweb="tab-panel"],
    [data-testid="stExpanderDetails"] { animation: none !important; }
    *, *::before, *::after {
        transition-duration: 0.01ms !important;
        transition-delay: 0ms !important;
        scroll-behavior: auto !important;
    }
    [data-testid="stBaseButton-primary"]:hover,
    [data-testid="baseButton-primary"]:hover,
    [data-testid="stBaseButton-secondary"]:hover,
    [data-testid="baseButton-secondary"]:hover,
    [data-testid="stMetric"]:hover,
    [data-testid="stSidebarNav"] a:hover { transform: none !important; }
}
</style>
"""


PILLAR_BLOBS = {
    "bi": "blob-pillar-bi.png",
    "governance": "blob-pillar-governance.png",
    "design": "blob-pillar-design.png",
    "comms": "blob-pillar-comms.png",
    "ai": "blob-pillar-ai.png",
}


@lru_cache(maxsize=12)
def resolve_asset_path(filename: str):
    """Local ./assets first, then ../unified-data-studio/assets (fail-open)."""
    here = Path(__file__).resolve().parent
    for candidate in (here / "assets" / filename,
                      here.parent / "unified-data-studio" / "assets" / filename):
        if candidate.is_file():
            return candidate
    return None


@lru_cache(maxsize=8)
def asset_data_uri(filename: str):
    path = resolve_asset_path(filename)
    if path is None:
        return None
    return "data:image/png;base64," + base64.b64encode(
        path.read_bytes()).decode("ascii")


_HOME_CSS = """
<style>
/* Home: full dreamy periwinkle/lavender/blush sky */
[data-testid="stAppViewContainer"] { background-color: #F6F7FF; }
[data-testid="stAppViewContainer"]::before {
    background:
        radial-gradient(58% 54% at 10% 8%, rgba(182,196,255,0.56) 0%, rgba(182,196,255,0.22) 44%, rgba(246,247,255,0) 76%),
        radial-gradient(50% 48% at 90% 14%, rgba(220,198,255,0.48) 0%, rgba(220,198,255,0.16) 46%, rgba(246,247,255,0) 76%),
        radial-gradient(52% 50% at 8% 88%, rgba(173,192,255,0.44) 0%, rgba(173,192,255,0.14) 48%, rgba(246,247,255,0) 76%),
        radial-gradient(46% 48% at 92% 84%, rgba(244,208,244,0.44) 0%, rgba(244,208,244,0.14) 46%, rgba(246,247,255,0) 76%);
}
[data-testid="stAppViewContainer"]::after { display: none; }
[data-testid="stImage"] [data-testid="StyledFullScreenButton"],
[data-testid="stImage"] button[title="View fullscreen"] { display: none !important; }
/* Hero stage frame */
[data-testid="stVerticalBlockBorderWrapper"]:has(.dds-hero-title) {
    border-radius: 28px !important;
    border: 2px solid rgba(255,255,255,0.96) !important;
    background: linear-gradient(180deg, rgba(232,236,255,0.88) 0%,
        rgba(244,242,255,0.94) 52%, rgba(255,255,255,0.99) 100%) !important;
    box-shadow: 0 12px 0 -6px rgba(255,255,255,0.78),
        0 24px 0 -14px rgba(255,255,255,0.48),
        0 30px 72px -18px rgba(99,102,241,0.22);
    padding: 40px 44px 48px; margin-bottom: 44px;
}
.dds-hero-img { display: none; }
[data-testid="stVerticalBlockBorderWrapper"]:has(.dds-hero-title)
    [data-testid="stImage"] { text-align: center; }
[data-testid="stVerticalBlockBorderWrapper"]:has(.dds-hero-title)
    [data-testid="stImage"] img {
    max-width: 540px; width: 100%; margin: 0 auto 20px;
    filter: drop-shadow(0 18px 32px rgba(99,102,241,0.17));
}
[data-testid="stHeaderActionElements"] { display: none !important; }
.dds-hero-title {
    padding-right: 0 !important; margin-right: 0 !important;
    font-family: var(--font-display);
    font-size: clamp(2.5rem, 4.2vw, 3.25rem) !important; font-weight: 600;
    line-height: 1.04 !important; letter-spacing: -0.044em !important;
    text-align: center; color: #09090B; margin: 0 0 12px 0;
}
.dds-hero-sub {
    font-size: 15.5px; line-height: 1.55; color: #4B5066;
    text-align: center; max-width: 48ch; margin: 0 auto 24px;
}
.dds-pillar-head { display: flex; align-items: center; gap: 14px;
    margin: 36px 0 16px; }
.dds-pillar-head.is-sep { padding-top: 28px;
    border-top: 1px solid rgba(165,174,224,0.28); }
.dds-pillar-head img { width: 56px; height: 56px; flex: 0 0 56px;
    filter: drop-shadow(0 8px 16px rgba(79,70,229,0.20)); }
.dds-pillar-head h2 { margin: 0 !important; }
.dds-pillar-desc { font-size: 14px; color: #4B5066; margin: 2px 0 0; }
/* Tool cards: stretched page_link */
[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stPageLink-NavLink"]) {
    position: relative; background: rgba(255,255,255,0.94) !important;
    border: 1px solid #E5E8F5 !important; border-radius: 20px !important;
    padding: 18px 20px; min-height: 112px;
    box-shadow: 0 2px 6px rgba(15,23,42,0.03), 0 12px 28px -14px rgba(99,102,241,0.14);
    transition: transform 220ms var(--ease-smooth),
        box-shadow 240ms var(--ease-smooth),
        border-color 180ms var(--ease-color),
        background-color 180ms var(--ease-color);
}
[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stPageLink-NavLink"]):hover {
    background: #FFFFFF !important; border-color: #C7D0F5 !important;
    transform: translateY(-3px);
    box-shadow: 0 18px 40px -14px rgba(99,102,241,0.24), 0 4px 12px -4px rgba(15,23,42,0.05);
}
[data-testid="stVerticalBlockBorderWrapper"]:has([data-testid="stPageLink-NavLink"]):active {
    transform: translateY(-1px) scale(0.99); transition-duration: 100ms;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stPageLink-NavLink"] {
    position: static; padding: 0 !important;
    background: transparent !important; border: none !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stPageLink-NavLink"]::after {
    content: ""; position: absolute; inset: 0; border-radius: 20px;
}
[data-testid="stPageLink-NavLink"] p {
    font-size: 15px; font-weight: 600; letter-spacing: -0.015em;
    color: #09090B;
}

/* --- V3 review fixes: keyed containers (Streamlit 1.68 DOM) --- */
.st-key-dds-home-hero,
.st-key-dds-home-hero > [data-testid="stVerticalBlockBorderWrapper"] {
    background:
        radial-gradient(62% 72% at 18% 18%, rgba(206,217,255,0.62) 0%, rgba(206,217,255,0) 70%),
        radial-gradient(56% 68% at 86% 84%, rgba(242,212,252,0.48) 0%, rgba(242,212,252,0) 70%),
        linear-gradient(180deg, rgba(226,232,255,0.92) 0%, rgba(242,240,255,0.94) 55%, rgba(252,248,255,0.98) 100%) !important;
    border: 2.5px solid rgba(255,255,255,0.98) !important;
    border-radius: 28px !important;
    padding: 36px 44px 44px !important;
    margin-bottom: 44px !important;
    box-shadow: 0 12px 0 -6px rgba(255,255,255,0.90),
        0 13px 0 -6px rgba(154,165,228,0.30),
        0 24px 0 -14px rgba(255,255,255,0.68),
        0 25px 0 -14px rgba(154,165,228,0.22),
        0 32px 72px -18px rgba(99,102,241,0.24) !important;
}
.st-key-dds-home-hero [data-testid="stVerticalBlock"] {
    align-items: center !important;
}
.st-key-dds-home-hero .stElementContainer {
    display: flex !important; justify-content: center !important;
    width: 100% !important;
}
.st-key-dds-home-hero [data-testid="stImage"] {
    max-width: 520px !important; margin: 0 auto 16px !important;
    display: block !important; text-align: center !important;
}
.st-key-dds-home-hero [data-testid="stImage"] img {
    margin: 0 auto;
    filter: drop-shadow(0 18px 32px rgba(99,102,241,0.17));
}
.st-key-dds-home-hero [data-testid="stMarkdownContainer"] {
    width: 100% !important; text-align: center !important;
}
.st-key-dds-home-hero [data-testid="stButton"] {
    display: flex; justify-content: center;
}
.st-key-dds-home-hero [data-testid="stBaseButton-primary"],
.st-key-dds-home-hero button[kind="primary"] {
    width: auto !important; min-width: 220px;
    padding: 11px 28px !important; border-radius: 9999px !important;
}
[class*="st-key-dds-card-"],
[class*="st-key-dds-card-"] > [data-testid="stVerticalBlockBorderWrapper"] {
    position: relative;
    background: rgba(255,255,255,0.94) !important;
    border: 1px solid #E5E8F5 !important;
    border-radius: 20px !important;
    padding: 18px 20px !important;
    min-height: 118px; height: 100%;
    box-shadow: 0 2px 6px rgba(15,23,42,0.03),
        0 12px 28px -14px rgba(99,102,241,0.14) !important;
    transition: transform 200ms cubic-bezier(0.22,1,0.36,1),
        box-shadow 220ms cubic-bezier(0.22,1,0.36,1),
        border-color 180ms ease, background-color 180ms ease;
}
[class*="st-key-dds-card-"]:hover {
    background: #FFFFFF !important; border-color: #C7D0F5 !important;
    transform: translateY(-3px);
    box-shadow: 0 18px 40px -14px rgba(99,102,241,0.24),
        0 4px 12px -4px rgba(15,23,42,0.05) !important;
}
[data-testid="stHorizontalBlock"]:has([class*="st-key-dds-card-"])
    [data-testid="stColumn"] > div { height: 100%; }
[class*="st-key-dds-card-bi-"] { --card-dot: #2563EB; }
[class*="st-key-dds-card-governance-"] { --card-dot: #059669; }
[class*="st-key-dds-card-design-"] { --card-dot: #9333EA; }
[class*="st-key-dds-card-comms-"] { --card-dot: #EA580C; }
[class*="st-key-dds-card-ai-"] { --card-dot: #DB2777; }
[class*="st-key-dds-card-"] [data-testid="stPageLink-NavLink"] {
    position: static; padding: 0 !important;
    background: transparent !important; border: none !important;
}
[class*="st-key-dds-card-"] [data-testid="stPageLink-NavLink"]::after {
    content: ""; position: absolute; inset: 0; border-radius: 20px;
}
[class*="st-key-dds-card-"] [data-testid="stPageLink-NavLink"] p {
    display: flex; align-items: center; gap: 9px;
    font-size: 15px !important; font-weight: 600 !important;
    color: #09090B !important;
}
[class*="st-key-dds-card-"] [data-testid="stPageLink-NavLink"] p::before {
    content: ""; width: 8px; height: 8px; border-radius: 9999px;
    background: var(--card-dot, #2563EB); flex: 0 0 8px;
}
[class*="st-key-dds-card-"] [data-testid="stPageLink-NavLink"] p::after {
    content: "↗"; margin-left: auto; font-size: 13px; color: #8B92AD;
    transition: transform 180ms ease, color 180ms ease;
}
[class*="st-key-dds-card-"]:hover [data-testid="stPageLink-NavLink"] p::after {
    color: #09090B; transform: translate(2px, -2px);
}
[class*="st-key-dds-card-"] [data-testid="stCaptionContainer"] {
    opacity: 1 !important; color: #4B5066 !important;
    font-size: 13.5px !important; line-height: 1.45 !important;
    margin-top: 6px !important;
}
.dds-card-dot { display: inline-block; width: 8px; height: 8px;
    border-radius: 9999px; background: var(--dot); margin-bottom: 8px; }
</style>
"""

_BLOB_CSS = """
<style>
/* One restrained pillar blob motif, top-right header margin */
[data-testid="stAppViewContainer"]::after {
    content: ""; position: fixed; top: 44px; right: 36px;
    width: 148px; height: 148px; opacity: 0.52; pointer-events: none;
    z-index: 0; background-image: url("__BLOB_URI__");
    background-size: contain; background-repeat: no-repeat;
    background-position: center;
    filter: drop-shadow(0 12px 24px rgba(99,102,241,0.16));
}
[data-testid="stAppDeployButton"] { display: none !important; }
@media (max-width: 960px) {
    [data-testid="stAppViewContainer"]::after { display: none; }
}
</style>
"""


def inject_suite_theme(pillar: str = "bi") -> None:
    """Inject the suite CSS. Call once per run, after set_page_config.

    pillar: one of PILLARS keys — sets the accent spent on the pastel
    wash, active tab dot and uploader hover.
    """
    accent, rgb, wash, counter, tint, border = PILLARS.get(
        pillar, PILLARS["bi"])
    css = (
        _BASE_CSS.replace("__ACCENT__", accent)
        .replace("__RGB__", rgb)
        .replace("__WASH__", wash)
        .replace("__COUNTER__", counter)
        .replace("__TINT__", tint)
        .replace("__BORDER__", border)
    )
    if pillar == "home":
        css += _HOME_CSS
    else:
        uri = asset_data_uri(PILLAR_BLOBS.get(pillar, PILLAR_BLOBS["bi"]))
        if uri:
            css += _BLOB_CSS.replace("__BLOB_URI__", uri)
    st.markdown(css, unsafe_allow_html=True)
