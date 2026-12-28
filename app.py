"""OpenMedReview: a simple browser-based study screening tool."""

import hashlib
import io

import pandas as pd
import streamlit as st

from openmedreview.screening import DECISION_OPTIONS, validate_screening, summarize_decisions, summarize_dual_screening

st.set_page_config(page_title="OpenMedReview", page_icon="📚", layout="wide")

st.title("📚 OpenMedReview")
st.caption("A simple, transparent workspace for systematic review screening.")

st.info(
    "This early version supports title/abstract screening. "
    "Screening decisions must be made and checked by human reviewers."
)

st.header("1. Upload study records")
st.write(
    "Upload a CSV containing at least a **title** column. "
    "Optional columns: authors, year, DOI, abstract."
)

uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

if uploaded_file is None:
    st.write("No file uploaded yet. You can try the fictional example dataset:")
    try:
        with open("sample_studies.csv", "rb") as sample_file:
            st.download_button(
                "Download example CSV",
                data=sample_file,
                file_name="openmedreview_example.csv",
                mime="text/csv",
            )
    except FileNotFoundError:
        st.warning("The example dataset is not available in this deployment yet.")
    st.stop()

file_bytes = uploaded_file.getvalue()
file_fingerprint = hashlib.sha256(file_bytes).hexdigest()

# Reset saved decisions when a different CSV is uploaded.
if st.session_state.get("file_fingerprint") != file_fingerprint:
    st.session_state.screening_records = {}
    st.session_state.file_fingerprint = file_fingerprint

try:
    studies = pd.read_csv(io.BytesIO(file_bytes)).fillna("")
except Exception as error:
    st.error(f"We could not read this CSV: {error}")
    st.stop()

if "title" not in studies.columns:
    st.error("Your CSV must contain a column named 'title'.")
    st.stop()

for column in ["authors", "year", "DOI", "abstract"]:
    if column not in studies.columns:
        studies[column] = ""

if studies.empty:
    st.warning("This CSV does not contain any study records.")
    st.stop()

if "screening_records" not in st.session_state:
    st.session_state.screening_records = {}

st.header("2. Screen studies")
st.caption(f"{len(studies)} records imported.")

active_reviewer_number = st.radio(
    "Who is screening now?",
    options=[1, 2],
    format_func=lambda value: f"Reviewer {value}",
    horizontal=True,
    help="Only the selected reviewer's decision fields are shown. Switch reviewers when the other reviewer is ready to screen.",
)
active_reviewer_key = f"reviewer_{active_reviewer_number}"
st.caption("The other reviewer's individual decisions are hidden while you screen. This prototype stores decisions in the current browser session; it does not yet synchronize separate users or devices.")

for index, study in studies.iterrows():
    # Row-based IDs keep records separate even when DOI values are duplicated.
    record_id = f"row-{index}"
    if record_id not in st.session_state.screening_records:
        st.session_state.screening_records[record_id] = {
            "reviewer_1": {"decision": "Not screened", "exclusion_reason": ""},
            "reviewer_2": {"decision": "Not screened", "exclusion_reason": ""},
        }
    else:
        # Migrate records created by the earlier single-reviewer prototype.
        previous = st.session_state.screening_records[record_id]
        if "reviewer_1" not in previous:
            st.session_state.screening_records[record_id] = {
                "reviewer_1": {
                    "decision": previous.get("decision", "Not screened"),
                    "exclusion_reason": previous.get("exclusion_reason", ""),
                },
                "reviewer_2": {"decision": "Not screened", "exclusion_reason": ""},
            }

    saved = st.session_state.screening_records[record_id]
    title = str(study["title"]).strip() or f"Untitled record {index + 1}"

    with st.expander(f"{index + 1}. {title}", expanded=False):
        authors = str(study.get("authors", "")).strip()
        year = str(study.get("year", "")).strip()
        doi = str(study.get("DOI", "")).strip()
        abstract = str(study.get("abstract", "")).strip()

        if authors:
            st.write(f"**Authors:** {authors}")
        if year:
            st.write(f"**Year:** {year}")
        if doi:
            st.write(f"**DOI:** {doi}")
        if abstract:
            st.write("**Abstract**")
            st.write(abstract)

        reviewer_saved = saved[active_reviewer_key]
        decision = st.selectbox(
            "Screening decision",
            options=DECISION_OPTIONS,
            index=DECISION_OPTIONS.index(reviewer_saved["decision"]),
            key=f"{active_reviewer_key}-decision-{index}",
        )
        reason = st.text_input(
            "Exclusion reason (required when excluding)",
            value=reviewer_saved["exclusion_reason"],
            key=f"{active_reviewer_key}-reason-{index}",
        )
        saved[active_reviewer_key] = {
            "decision": decision,
            "exclusion_reason": reason,
        }
        st.session_state.screening_records[record_id] = saved

st.header("3. Dual-reviewer progress")
reviewer_1_records = [
    st.session_state.screening_records[f"row-{index}"]["reviewer_1"]
    for index in range(len(studies))
]
reviewer_2_records = [
    st.session_state.screening_records[f"row-{index}"]["reviewer_2"]
    for index in range(len(studies))
]
summary_1 = summarize_decisions(reviewer_1_records)
summary_2 = summarize_decisions(reviewer_2_records)
agreement = summarize_dual_screening([
    st.session_state.screening_records[f"row-{index}"]
    for index in range(len(studies))
])

st.caption("Each reviewer records decisions independently. Records with matching completed decisions are marked as agreement; mismatches need discussion or adjudication.")
reviewer_columns = st.columns(2)
for column, label, summary in [
    (reviewer_columns[0], "Reviewer 1", summary_1),
    (reviewer_columns[1], "Reviewer 2", summary_2),
]:
    with column:
        st.markdown(f"**{label}**")
        st.progress(summary["progress_percent"] / 100)
        st.write(f"{summary['progress_percent']}% screened ({summary['screened']} / {summary['total']})")
        st.caption(
            f"Include: {summary['included']} · Exclude: {summary['excluded']} · "
            f"Maybe: {summary['maybe']} · Not screened: {summary['not_screened']}"
        )

st.subheader("Reviewer agreement")
agreement_columns = st.columns(4)
agreement_columns[0].metric("Both completed", agreement["completed"])
agreement_columns[1].metric("Agreement", agreement["agreement"])
agreement_columns[2].metric("Disagreements", agreement["disagreements"])
agreement_columns[3].metric("Awaiting second review", agreement["pending"])
st.write(f"**Agreement among completed pairs: {agreement['agreement_percent']}%**")
if agreement["disagreements"]:
    st.warning("Disagreements must be discussed or adjudicated by the research team. The app does not choose a final decision automatically.")
if agreement["pending"]:
    st.info("Some records are waiting for one or both reviewers to complete screening.")

st.header("4. Export dual-reviewer results")
export_rows = []
errors = []

for index, study in studies.iterrows():
    record_id = f"row-{index}"
    saved = st.session_state.screening_records[record_id]
    row = study.to_dict()
    for reviewer_number, reviewer_key in enumerate(("reviewer_1", "reviewer_2"), start=1):
        reviewer_saved = saved[reviewer_key]
        try:
            validate_screening(
                reviewer_saved["decision"],
                reviewer_saved["exclusion_reason"],
            )
        except ValueError as error:
            errors.append(f"Record {index + 1}, Reviewer {reviewer_number}: {error}")
        row[f"reviewer_{reviewer_number}_decision"] = reviewer_saved["decision"]
        row[f"reviewer_{reviewer_number}_exclusion_reason"] = reviewer_saved["exclusion_reason"]

    first = saved["reviewer_1"]["decision"]
    second = saved["reviewer_2"]["decision"]
    if first == "Not screened" or second == "Not screened":
        status = "Pending"
    elif first == second:
        status = "Agreement"
    else:
        status = "Disagreement — resolve"
    row["reviewer_status"] = status
    export_rows.append(row)

if errors:
    st.warning("Complete the following before exporting:")
    for error in errors:
        st.write(f"- {error}")
else:
    output = io.StringIO()
    pd.DataFrame(export_rows).to_csv(output, index=False)
    st.download_button(
        "Download dual-reviewer results",
        data=output.getvalue().encode("utf-8"),
        file_name="openmedreview_dual_screening_results.csv",
        mime="text/csv",
        type="primary",
    )

st.caption(
    "Privacy reminder: use fictional or appropriately de-identified research records. "
    "Do not upload patient-identifiable or confidential clinical data."
)
