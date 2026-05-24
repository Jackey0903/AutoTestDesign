from __future__ import annotations

import html
import json
import uuid
from pathlib import Path

import pandas as pd
import streamlit as st

from autotestdesign.exporter import artifacts_to_excel_bytes, artifacts_to_json, test_cases_to_csv
from autotestdesign.models import RequirementInput, ReviewLogEntry
from autotestdesign.pipeline import build_artifacts
from autotestdesign.parser import load_requirements_from_csv, parse_plain_text
from harness.run import run_harness


SAMPLE_PATH = Path("sample_data/login_requirements.csv")


st.set_page_config(page_title="AutoTestDesign", page_icon="ATD", layout="wide")

st.markdown(
    """
    <style>
    :root {
      --atd-accent: #c94f32;
      --atd-accent-dark: #8f321f;
      --atd-teal: #0b766d;
      --atd-teal-dark: #102729;
      --atd-ink: #1d2523;
      --atd-muted: #66736f;
      --atd-line: #d9d1c2;
      --atd-soft: #f4efe6;
      --atd-panel: #fffaf0;
      --atd-panel-cool: #eef5f2;
      --atd-warn: #a96f1d;
      --atd-danger: #b42318;
    }
    @keyframes atd-rise {
      from { opacity: 0; transform: translateY(10px); }
      to { opacity: 1; transform: translateY(0); }
    }
    @keyframes atd-scan {
      0% { transform: translateX(-100%); opacity: 0; }
      18% { opacity: 1; }
      82% { opacity: 1; }
      100% { transform: translateX(100%); opacity: 0; }
    }
    html, body, [data-testid="stAppViewContainer"] {
      background:
        linear-gradient(90deg, rgba(29, 37, 35, 0.035) 1px, transparent 1px),
        linear-gradient(180deg, rgba(29, 37, 35, 0.03) 1px, transparent 1px),
        #f7f2e9;
      background-size: 28px 28px;
      color: var(--atd-ink);
      font-family: "Avenir Next", "Gill Sans", Verdana, sans-serif;
    }
    .main .block-container {
      padding: 1.05rem 1.65rem 2.6rem;
      max-width: 1480px;
    }
    section[data-testid="stSidebar"] {
      background:
        linear-gradient(180deg, rgba(201, 79, 50, 0.12), transparent 18rem),
        #102729;
      border-right: 1px solid rgba(255, 250, 240, 0.18);
    }
    section[data-testid="stSidebar"] * {
      color: #fffaf0;
    }
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
    section[data-testid="stSidebar"] label p {
      color: #c7d6d0;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
      border: 1px solid rgba(255, 250, 240, 0.16);
      background: rgba(255, 250, 240, 0.045);
      border-radius: 2px;
      padding: 0.42rem 0.55rem;
      margin-bottom: 0.28rem;
      transition: background 160ms ease, border-color 160ms ease, transform 160ms ease;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
      background: rgba(255, 250, 240, 0.09);
      border-color: rgba(255, 250, 240, 0.32);
      transform: translateX(2px);
    }
    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
      background: #fffaf0;
      border: 1px solid rgba(255, 250, 240, 0.35);
      border-radius: 6px;
    }
    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] *,
    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button,
    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button * {
      color: var(--atd-ink) !important;
    }
    section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small {
      color: var(--atd-muted) !important;
    }
    h1, h2, h3 {
      letter-spacing: 0;
      color: var(--atd-ink);
      font-family: "Iowan Old Style", "Charter", Georgia, serif;
    }
    h3 {
      font-size: 1.22rem;
      margin-top: 1.1rem;
    }
    .atd-header {
      display: grid;
      grid-template-columns: minmax(0, 1.1fr) minmax(22rem, 0.9fr);
      gap: 1.1rem;
      align-items: stretch;
      position: relative;
      overflow: hidden;
      padding: 1rem;
      border: 1px solid #283f3d;
      background:
        linear-gradient(135deg, rgba(255, 250, 240, 0.08) 0 1px, transparent 1px 18px),
        var(--atd-teal-dark);
      background-size: 18px 18px;
      margin-bottom: 0.85rem;
      animation: atd-rise 480ms ease both;
    }
    .atd-header::after {
      content: "";
      position: absolute;
      left: 0;
      bottom: 0;
      width: 100%;
      height: 2px;
      background: linear-gradient(90deg, transparent, var(--atd-accent), transparent);
      animation: atd-scan 3.8s ease-in-out infinite;
    }
    .atd-brand {
      display: flex;
      align-items: center;
      gap: 0.85rem;
      min-width: 0;
    }
    .atd-mark {
      width: 3.05rem;
      height: 3.05rem;
      display: grid;
      place-items: center;
      background: var(--atd-accent);
      color: #fffaf0;
      font-weight: 800;
      border-radius: 2px;
      box-shadow: 8px 8px 0 rgba(255, 250, 240, 0.08);
      font-family: "Avenir Next", "Gill Sans", Verdana, sans-serif;
    }
    .atd-kicker {
      color: #efc7b9;
      font-size: 0.72rem;
      font-weight: 800;
      letter-spacing: 0;
      text-transform: uppercase;
      margin-bottom: 0.18rem;
    }
    .atd-title strong {
      display: block;
      font-size: 2.55rem;
      line-height: 0.95;
      color: #fffaf0;
      font-family: "Iowan Old Style", "Charter", Georgia, serif;
      font-weight: 800;
    }
    .atd-title span {
      display: block;
      color: #bdd2cc;
      font-size: 0.92rem;
      margin-top: 0.28rem;
      max-width: 42rem;
    }
    .atd-status {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 0;
      align-self: stretch;
      border: 1px solid rgba(255, 250, 240, 0.18);
      background: rgba(255, 250, 240, 0.05);
    }
    .atd-status span {
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: 0.25rem;
      min-width: 0;
      padding: 0.75rem 0.85rem;
      border-right: 1px solid rgba(255, 250, 240, 0.16);
      color: #b8c9c4;
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0;
    }
    .atd-status span:last-child {
      border-right: 0;
    }
    .atd-status b {
      color: #fffaf0;
      font-size: 0.9rem;
      text-transform: none;
      letter-spacing: 0;
    }
    .atd-workflow {
      display: grid;
      grid-template-columns: repeat(6, minmax(0, 1fr));
      border: 1px solid var(--atd-line);
      background: rgba(255, 250, 240, 0.86);
      margin: 0.75rem 0 1rem;
      box-shadow: 0 12px 35px rgba(29, 37, 35, 0.06);
      animation: atd-rise 560ms 80ms ease both;
    }
    .atd-step {
      position: relative;
      padding: 0.82rem 0.85rem 0.85rem;
      border-right: 1px solid var(--atd-line);
      transition: background 160ms ease, transform 160ms ease;
    }
    .atd-step:hover {
      background: #fff7e8;
      transform: translateY(-1px);
    }
    .atd-step::before {
      content: "";
      display: block;
      width: 1.7rem;
      height: 3px;
      background: var(--atd-accent);
      margin-bottom: 0.55rem;
    }
    .atd-step:last-child {
      border-right: 0;
    }
    .atd-step b {
      display: block;
      color: var(--atd-ink);
      font-size: 0.88rem;
    }
    .atd-step span {
      display: block;
      color: var(--atd-muted);
      font-size: 0.74rem;
      margin-top: 0.15rem;
    }
    .metric-row {
      display: grid;
      grid-template-columns: repeat(6, minmax(0, 1fr));
      gap: 0;
      margin: 0.85rem 0 1.2rem;
      border: 1px solid var(--atd-line);
      background: rgba(255, 250, 240, 0.94);
      box-shadow: 0 18px 45px rgba(29, 37, 35, 0.07);
      animation: atd-rise 620ms 120ms ease both;
    }
    .metric-cell {
      position: relative;
      border-right: 1px solid var(--atd-line);
      padding: 0.95rem 0.95rem 1rem;
      min-height: 5.45rem;
      overflow: hidden;
    }
    .metric-cell::after {
      content: "";
      position: absolute;
      right: 0.7rem;
      top: 0.75rem;
      width: 0.45rem;
      height: 0.45rem;
      border: 1px solid var(--atd-teal);
      background: transparent;
    }
    .metric-cell:last-child {
      border-right: 0;
    }
    .metric-cell b {
      display: block;
      font-size: 1.62rem;
      line-height: 1;
      color: var(--atd-ink);
      font-family: "Iowan Old Style", "Charter", Georgia, serif;
    }
    .metric-cell span {
      display: block;
      color: var(--atd-muted);
      font-size: 0.78rem;
      margin-top: 0.35rem;
    }
    .metric-cell strong {
      display: block;
      color: var(--atd-teal);
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0;
      margin-bottom: 0.55rem;
    }
    .atd-section-note {
      color: var(--atd-muted);
      border-left: 4px solid var(--atd-accent);
      background: rgba(255, 250, 240, 0.78);
      padding: 0.55rem 0.8rem;
      margin: 0.25rem 0 0.9rem;
      font-size: 0.9rem;
    }
    .atd-empty {
      border: 1px solid var(--atd-line);
      background: rgba(255, 250, 240, 0.92);
      padding: 2.35rem;
      margin-top: 1rem;
      box-shadow: 0 18px 45px rgba(29, 37, 35, 0.07);
      animation: atd-rise 560ms ease both;
    }
    .atd-empty strong {
      display: block;
      font-size: 1.5rem;
      color: var(--atd-ink);
      margin-bottom: 0.45rem;
    }
    .atd-empty span {
      color: var(--atd-muted);
    }
    .atd-export-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 0.72rem;
      margin: 0.5rem 0 1.1rem;
    }
    .atd-export-card {
      position: relative;
      background: rgba(255, 250, 240, 0.92);
      border: 1px solid var(--atd-line);
      padding: 0.9rem 0.95rem;
      min-height: 5rem;
      transition: transform 160ms ease, border-color 160ms ease, box-shadow 160ms ease;
    }
    .atd-export-card:hover {
      transform: translateY(-2px);
      border-color: rgba(201, 79, 50, 0.5);
      box-shadow: 0 14px 30px rgba(29, 37, 35, 0.08);
    }
    .atd-export-card::before {
      content: "";
      position: absolute;
      left: 0;
      top: 0;
      width: 3px;
      height: 100%;
      background: var(--atd-accent);
    }
    .atd-export-card b {
      display: block;
      color: var(--atd-ink);
      margin-bottom: 0.25rem;
    }
    .atd-export-card span {
      color: var(--atd-muted);
      font-size: 0.78rem;
    }
    .atd-skill-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 0.72rem;
      margin: 0.55rem 0 1rem;
    }
    .atd-skill-card {
      min-height: 8.4rem;
      border: 1px solid var(--atd-line);
      background: rgba(255, 250, 240, 0.92);
      padding: 0.9rem 0.95rem;
      position: relative;
      overflow: hidden;
    }
    .atd-skill-card::after {
      content: "";
      position: absolute;
      right: 0.8rem;
      top: 0.8rem;
      width: 0.45rem;
      height: 0.45rem;
      background: var(--atd-accent);
    }
    .atd-skill-card b {
      display: block;
      color: var(--atd-ink);
      font-family: "Iowan Old Style", "Charter", Georgia, serif;
      font-size: 1.05rem;
      margin-bottom: 0.35rem;
      padding-right: 1.2rem;
    }
    .atd-skill-card em {
      display: inline-block;
      color: var(--atd-teal);
      font-style: normal;
      font-weight: 800;
      font-size: 0.68rem;
      text-transform: uppercase;
      margin-bottom: 0.45rem;
    }
    .atd-skill-card span {
      display: block;
      color: var(--atd-muted);
      font-size: 0.76rem;
      line-height: 1.45;
    }
    .atd-harness-panel {
      border: 1px solid var(--atd-line);
      background: rgba(255, 250, 240, 0.92);
      padding: 1rem;
      margin: 0.55rem 0 1rem;
    }
    .atd-harness-panel code {
      color: var(--atd-accent-dark);
      background: rgba(201, 79, 50, 0.08);
      padding: 0.1rem 0.25rem;
    }
    div[data-testid="stButton"] button,
    div[data-testid="stDownloadButton"] button {
      border-radius: 2px;
      border: 1px solid var(--atd-line);
      min-height: 2.35rem;
      font-weight: 650;
      transition: transform 140ms ease, box-shadow 140ms ease, border-color 140ms ease;
    }
    div[data-testid="stButton"] button:hover,
    div[data-testid="stDownloadButton"] button:hover {
      transform: translateY(-1px);
      border-color: rgba(201, 79, 50, 0.5);
      box-shadow: 0 8px 22px rgba(29, 37, 35, 0.08);
    }
    section[data-testid="stSidebar"] div[data-testid="stButton"] button[data-testid="stBaseButton-secondary"] p {
      color: var(--atd-ink);
    }
    section[data-testid="stSidebar"] div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] p {
      color: #ffffff;
    }
    div[data-testid="stButton"] button[kind="primary"],
    div[data-testid="stButton"] button[data-testid="stBaseButton-primary"] {
      background: var(--atd-accent);
      border-color: var(--atd-accent);
    }
    div[data-testid="stDownloadButton"] button {
      background: #ffffff;
      color: var(--atd-ink);
    }
    div[data-testid="stTabs"] button {
      font-weight: 650;
    }
    [data-testid="stDataFrame"],
    [data-testid="stDataEditor"] {
      border: 1px solid var(--atd-line);
      background: rgba(255, 250, 240, 0.92);
      box-shadow: 0 10px 28px rgba(29, 37, 35, 0.05);
    }
    div[data-testid="stExpander"] {
      border: 1px solid var(--atd-line);
      background: rgba(255, 250, 240, 0.9);
      border-radius: 2px;
    }
    @media (max-width: 980px) {
      .atd-header { grid-template-columns: 1fr; }
      .atd-status { grid-template-columns: 1fr; white-space: normal; }
      .atd-workflow { grid-template-columns: 1fr; }
      .atd-step { border-right: 0; border-bottom: 1px solid var(--atd-line); }
      .metric-row { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .metric-cell { border-bottom: 1px solid var(--atd-line); }
      .atd-export-grid { grid-template-columns: 1fr; }
      .atd-skill-grid { grid-template-columns: 1fr; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_state() -> None:
    st.session_state.setdefault("requirements", [])
    st.session_state.setdefault("review_log", [])
    st.session_state.setdefault("artifacts", None)


def load_sample_requirements() -> list[RequirementInput]:
    return load_requirements_from_csv(SAMPLE_PATH)


def requirements_to_frame(requirements: list[RequirementInput]) -> pd.DataFrame:
    return pd.DataFrame([requirement.to_dict() for requirement in requirements])


def frame_to_requirements(frame: pd.DataFrame) -> list[RequirementInput]:
    requirements = []
    for _, row in frame.fillna("").iterrows():
        if not str(row.get("raw_text", "")).strip():
            continue
        requirements.append(
            RequirementInput(
                requirement_id=str(row.get("requirement_id", "")).strip() or f"REQ-{len(requirements)+1:03d}",
                module=str(row.get("module", "")).strip() or "General",
                title=str(row.get("title", "")).strip() or "Untitled Requirement",
                raw_text=str(row.get("raw_text", "")).strip(),
                source=str(row.get("source", "")).strip() or "ui",
            )
        )
    return requirements


def record_review(artifact_type: str, artifact_id: str, action: str, before: str, after: str, rationale: str) -> None:
    st.session_state.review_log.append(
        ReviewLogEntry(
            entry_id=f"REV-{uuid.uuid4().hex[:8].upper()}",
            artifact_type=artifact_type,
            artifact_id=artifact_id,
            designer_action=action,
            before=before,
            after=after,
            rationale=rationale,
        )
    )


def build_current_artifacts() -> None:
    st.session_state.artifacts = build_artifacts(
        st.session_state.requirements,
        review_log=st.session_state.review_log,
    )


init_state()

st.markdown(
    """
    <div class="atd-header">
      <div class="atd-brand">
        <div class="atd-mark">ATD</div>
        <div class="atd-title">
          <div class="atd-kicker">Assignment 2 Final Project</div>
          <strong>AutoTestDesign</strong>
          <span>Requirement analysis, risk-based design, review, optimization, and export</span>
        </div>
      </div>
      <div class="atd-status">
        <span>Target <b>Login System</b></span>
        <span>Standard <b>ISTQB / ISO 29119-4</b></span>
        <span>Mode <b>Designer Review</b></span>
      </div>
    </div>
    <div class="atd-workflow">
      <div class="atd-step"><b>Import</b><span>CSV, plain text, manual input</span></div>
      <div class="atd-step"><b>Structure</b><span>Fields, ranges, conditions</span></div>
      <div class="atd-step"><b>Prioritize</b><span>Risk score and priority</span></div>
      <div class="atd-step"><b>Design</b><span>EP, BVA, DT, states</span></div>
      <div class="atd-step"><b>Harness</b><span>Run and verify evidence</span></div>
      <div class="atd-step"><b>Export</b><span>JSON, CSV, Excel</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Control Console")
    st.caption("Import -> Review -> Generate -> Optimize -> Export")
    source_mode = st.radio("Requirement source", ["Sample CSV", "Upload CSV", "Plain text", "Manual table"], label_visibility="visible")

    if source_mode == "Sample CSV":
        if st.button("Load sample login requirements", type="primary"):
            st.session_state.requirements = load_sample_requirements()
            build_current_artifacts()
    elif source_mode == "Upload CSV":
        uploaded = st.file_uploader("CSV columns: requirement_id, module, title, raw_text, source", type=["csv"])
        if uploaded and st.button("Load uploaded CSV", type="primary"):
            text = uploaded.getvalue().decode("utf-8")
            st.session_state.requirements = load_requirements_from_csv(text)
            build_current_artifacts()
    elif source_mode == "Plain text":
        text = st.text_area("Paste plain-text requirements", height=180)
        if st.button("Parse plain text", type="primary"):
            st.session_state.requirements = parse_plain_text(text)
            build_current_artifacts()
    else:
        if not st.session_state.requirements:
            st.session_state.requirements = [
                RequirementInput("REQ-001", "General", "New requirement", "The system shall ...", "manual")
            ]

    st.divider()
    if st.button("Regenerate artifacts"):
        build_current_artifacts()
    if st.button("Clear review log"):
        st.session_state.review_log = []
        build_current_artifacts()

if not st.session_state.requirements:
    st.markdown(
        """
        <div class="atd-empty">
          <strong>No requirements loaded</strong>
          <span>Use the control console to load the sample login requirements or import your own CSV/plain text requirements.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

st.subheader("1. Requirement Intake")
st.markdown(
    '<div class="atd-section-note">Review imported requirements before generation. Edits are recorded in the designer review log.</div>',
    unsafe_allow_html=True,
)
edited_requirements = st.data_editor(
    requirements_to_frame(st.session_state.requirements),
    use_container_width=True,
    num_rows="dynamic",
    key="requirements_editor",
)
if st.button("Apply requirement edits"):
    old_count = len(st.session_state.requirements)
    st.session_state.requirements = frame_to_requirements(edited_requirements)
    record_review(
        "requirements",
        "requirement_table",
        "revise",
        f"{old_count} requirements",
        f"{len(st.session_state.requirements)} requirements",
        "Designer reviewed and revised imported requirements before generation.",
    )
    build_current_artifacts()

if st.session_state.artifacts is None:
    build_current_artifacts()

artifacts = st.session_state.artifacts
high_count = sum(1 for risk in artifacts.risk_scores if risk.priority == "High")
summary_html = f"""
<div class="metric-row">
  <div class="metric-cell"><strong>Scope</strong><b>{len(artifacts.requirements)}</b><span>Requirements</span></div>
  <div class="metric-cell"><strong>Coverage</strong><b>{len(artifacts.coverage_items)}</b><span>Coverage items</span></div>
  <div class="metric-cell"><strong>Risk</strong><b>{high_count}</b><span>High-priority requirements</span></div>
  <div class="metric-cell"><strong>Design</strong><b>{len(artifacts.test_cases)}</b><span>Generated test cases</span></div>
  <div class="metric-cell"><strong>Suite</strong><b>{len(artifacts.optimized_test_cases)}</b><span>Optimized cases</span></div>
  <div class="metric-cell"><strong>Speed</strong><b>{artifacts.generation_time_seconds:.4f}s</b><span>Generation time</span></div>
</div>
"""
st.markdown(summary_html, unsafe_allow_html=True)

tab_coverage, tab_risk, tab_strategy, tab_cases, tab_state, tab_skills, tab_harness, tab_export = st.tabs(
    [
        "01 Coverage Review",
        "02 Risk",
        "03 Strategies",
        "04 Test Cases",
        "05 State Model",
        "06 Skill Map",
        "07 Harness",
        "08 Export",
    ]
)

with tab_coverage:
    st.subheader("2. Coverage Item Identification")
    st.markdown(
        '<div class="atd-section-note">Coverage items are the contract between requirement analysis and generated tests. Revise them before accepting the suite.</div>',
        unsafe_allow_html=True,
    )
    coverage_frame = pd.DataFrame([item.to_dict() for item in artifacts.coverage_items])
    edited_coverage = st.data_editor(coverage_frame, use_container_width=True, num_rows="dynamic", key="coverage_editor")
    with st.expander("Record coverage review evidence", expanded=True):
        col_a, col_b = st.columns(2)
        with col_a:
            item_id = st.text_input("Coverage item ID", value="LR-004-CI-TRANS-99")
            before = st.text_input("Before", value="Missing explicit third failed login transition")
        with col_b:
            after = st.text_input("After", value="Add transition anonymous --third failed login--> locked")
            rationale = st.text_input("Rationale", value="Improves lockout coverage and demonstrates designer validation.")
        if st.button("Add coverage review log"):
            record_review("coverage_item", item_id, "revise", before, after, rationale)
            build_current_artifacts()
    st.caption("Editable table supports the required human designer review of coverage items.")

with tab_risk:
    st.subheader("3. Risk Analysis and Prioritization")
    st.markdown(
        '<div class="atd-section-note">High-priority items remain first during suite optimization, even when coverage overlaps with lower-risk tests.</div>',
        unsafe_allow_html=True,
    )
    st.data_editor(pd.DataFrame([risk.to_dict() for risk in artifacts.risk_scores]), use_container_width=True, key="risk_editor")

with tab_strategy:
    st.subheader("4. Coverage Strategy and Method")
    st.markdown(
        '<div class="atd-section-note">Technique selection follows extracted inputs, boundaries, conditions, and state behavior.</div>',
        unsafe_allow_html=True,
    )
    st.data_editor(pd.DataFrame([strategy.to_dict() for strategy in artifacts.strategies]), use_container_width=True, key="strategy_editor")
    st.markdown(
        "Selected methods include **Equivalence Partitioning**, **Boundary Value Analysis**, "
        "**Decision Table Testing**, and **State Transition Testing**."
    )

with tab_cases:
    st.subheader("5. Test Cases and Traceability")
    st.markdown(
        '<div class="atd-section-note">Every generated case keeps requirement ID, technique, coverage item IDs, priority, concrete data, and expected result.</div>',
        unsafe_allow_html=True,
    )
    case_frame = pd.DataFrame([case.to_dict() for case in artifacts.test_cases])
    if not case_frame.empty:
        case_frame["coverage_item_ids"] = case_frame["coverage_item_ids"].apply(lambda ids: "; ".join(ids))
        case_frame["steps"] = case_frame["steps"].apply(lambda steps: " | ".join(steps))
        case_frame["test_data"] = case_frame["test_data"].apply(json.dumps)
    st.data_editor(case_frame, use_container_width=True, height=420, key="case_editor")

    st.subheader("Optimized Suite")
    optimized_frame = pd.DataFrame([case.to_dict() for case in artifacts.optimized_test_cases])
    if not optimized_frame.empty:
        optimized_frame["coverage_item_ids"] = optimized_frame["coverage_item_ids"].apply(lambda ids: "; ".join(ids))
        optimized_frame["steps"] = optimized_frame["steps"].apply(lambda steps: " | ".join(steps))
        optimized_frame["test_data"] = optimized_frame["test_data"].apply(json.dumps)
    st.dataframe(optimized_frame, use_container_width=True, height=260)

with tab_state:
    st.subheader("6. White-Box State Transition Model")
    st.markdown(
        '<div class="atd-section-note">The model gives extra-credit white-box evidence and supports all-states/all-transitions reasoning for authentication behavior.</div>',
        unsafe_allow_html=True,
    )
    col_a, col_b = st.columns([1, 2])
    with col_a:
        st.json(artifacts.state_model)
    with col_b:
        st.markdown(
            """
            ```mermaid
            stateDiagram-v2
              [*] --> anonymous
              anonymous --> authenticated: valid credentials
              anonymous --> anonymous: invalid credentials
              anonymous --> locked: third failed login
              authenticated --> logged_out: logout
              authenticated --> session_expired: timeout
              logged_out --> anonymous: open dashboard
              session_expired --> anonymous: open dashboard
            ```
            """
        )

with tab_skills:
    st.subheader("7. Skill-Based Architecture")
    st.markdown(
        '<div class="atd-section-note">Each testing capability is packaged as a project skill with an explicit trigger, workflow, and output contract.</div>',
        unsafe_allow_html=True,
    )
    skill_cards = []
    for skill in artifacts.skills:
        skill_cards.append(
            f"""
            <div class="atd-skill-card">
              <b>{html.escape(skill.get("name", skill.get("skill_id", "")))}</b>
              <em>{html.escape(skill.get("category", "Skill"))}</em>
              <span>{html.escape(skill.get("description", ""))}</span>
            </div>
            """
        )
    st.markdown(f'<div class="atd-skill-grid">{"".join(skill_cards)}</div>', unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(artifacts.skills), use_container_width=True, hide_index=True)

with tab_harness:
    st.subheader("8. Harness Evidence")
    st.markdown(
        """
        <div class="atd-harness-panel">
          Run the full evidence chain with <code>python3 -m harness.run</code>.
          The harness generates artifacts, checks assignment FR coverage, validates skill coverage, and executes pytest against the Login System.
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Run harness now", type="primary"):
        harness_result = run_harness()
        st.success(
            f"Harness complete: {harness_result.counts['generated_test_cases']} generated cases, "
            f"{harness_result.counts['optimized_test_cases']} optimized cases."
        )
    harness_json_path = Path("generated_artifacts/harness_report.json")
    if harness_json_path.exists():
        harness_data = json.loads(harness_json_path.read_text(encoding="utf-8"))
        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Generated Cases", harness_data["counts"]["generated_test_cases"])
        col_b.metric("Optimized Cases", harness_data["counts"]["optimized_test_cases"])
        col_c.metric("Skills Loaded", harness_data["counts"]["skills"])
        st.markdown("**Assignment FR Checks**")
        st.dataframe(
            pd.DataFrame(
                [{"check": key, "passed": value} for key, value in harness_data["assignment_fr_checks"].items()]
            ),
            use_container_width=True,
            hide_index=True,
        )
        st.markdown("**Skill Coverage**")
        st.dataframe(
            pd.DataFrame(
                [{"skill": key, "evidence_count": value} for key, value in harness_data["skill_coverage"].items()]
            ),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No harness report found yet. Run the harness from this tab or from the terminal.")

with tab_export:
    st.subheader("9. Output and Export")
    st.markdown(
        """
        <div class="atd-export-grid">
          <div class="atd-export-card"><b>JSON Package</b><span>Full traceability package for tool evaluation.</span></div>
          <div class="atd-export-card"><b>Generated CSV</b><span>Complete generated test-case inventory.</span></div>
          <div class="atd-export-card"><b>Optimized CSV</b><span>Risk-and-coverage optimized regression suite.</span></div>
          <div class="atd-export-card"><b>Excel Workbook</b><span>Multi-sheet artifact for test management import.</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    export_a, export_b, export_c, export_d = st.columns(4)
    with export_a:
        st.download_button(
            "Download JSON",
            data=artifacts_to_json(artifacts),
            file_name="autotestdesign_artifacts.json",
            mime="application/json",
            use_container_width=True,
        )
    with export_b:
        st.download_button(
            "Generated CSV",
            data=test_cases_to_csv(artifacts.test_cases),
            file_name="generated_test_cases.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with export_c:
        st.download_button(
            "Optimized CSV",
            data=test_cases_to_csv(artifacts.optimized_test_cases),
            file_name="optimized_test_suite.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with export_d:
        st.download_button(
            "Excel Workbook",
            data=artifacts_to_excel_bytes(artifacts),
            file_name="autotestdesign_artifacts.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    st.subheader("Designer Review Log")
    st.dataframe(pd.DataFrame([entry.to_dict() for entry in artifacts.review_log]), use_container_width=True)
