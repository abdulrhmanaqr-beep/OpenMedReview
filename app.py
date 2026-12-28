"""OpenMedReview: a simple browser-based study screening tool."""

import hashlib
import io

import pandas as pd
import streamlit as st

from openmedreview.screening import DECISION_OPTIONS, validate_screening, summarize_decisions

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

for index, study in studies.iterrows():
    # Row-based IDs keep records separate even when DOI values are duplicated.
    record_id = f"row-{index}"
    if record_id not in st.session_state.screening_records:
        st.session_state.screening_records[record_id] = {
            "decision": "Not screened",
            "exclusion_reason": "",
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

        decision = st.selectbox(
            "Screening decision",
            options=DECISION_OPTIONS,
            index=DECISION_OPTIONS.index(saved["decision"]),
            key=f"decision-{index}-{record_id}",
        )
        reason = st.text_input(
            "Exclusion reason (required only when excluding)",
            value=saved["exclusion_reason"],
            key=f"reason-{index}-{record_id}",
        )
        st.session_state.screening_records[record_id] = {
            "decision": decision,
            "exclusion_reason": reason,
        }

st.header("3. Screening progress")
progress_records = [
    st.session_state.screening_records[f"row-{index}"]
    for index in range(len(studies))
]
summary = summarize_decisions(progress_records)

st.caption("PRISMA-style overview of title/abstract screening — not a complete PRISMA flow diagram.")
st.progress(summary["progress_percent"] / 100)
st.write(f"**Screening progress: {summary['progress_percent']}%** ({summary['screened']} of {summary['total']} records have a decision.)")

metric_columns = st.columns(5)
metric_columns[0].metric("Records imported", summary["total"])
metric_columns[1].metric("Not screened", summary["not_screened"])
metric_columns[2].metric("Include", summary["included"])
metric_columns[3].metric("Exclude", summary["excluded"])
metric_columns[4].metric("Maybe / resolve", summary["maybe"])

st.caption("Include = move to full-text assessment; Exclude = excluded at title/abstract stage; Maybe = needs reviewer discussion or further assessment.")

st.header("4. Export screening results")
export_rows = []
errors = []

for index, study in studies.iterrows():
    record_id = f"row-{index}"
    saved = st.session_state.screening_records[record_id]
    try:
        validate_screening(saved["decision"], saved["exclusion_reason"])
    except ValueError as error:
        errors.append(f"Record {index + 1}: {error}")
    export_rows.append({
        **study.to_dict(),
        "decision": saved["decision"],
        "exclusion_reason": saved["exclusion_reason"],
    })

if errors:
    st.warning("Complete the following before exporting:")
    for error in errors:
        st.write(f"- {error}")
else:
    output = io.StringIO()
    pd.DataFrame(export_rows).to_csv(output, index=False)
    st.download_button(
        "Download screening results",
        data=output.getvalue().encode("utf-8"),
        file_name="openmedreview_screening_results.csv",
        mime="text/csv",
        type="primary",
    )

st.caption(
    "Privacy reminder: use fictional or appropriately de-identified research records. "
    "Do not upload patient-identifiable or confidential clinical data."
)
