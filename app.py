"""OpenMedReview: collaborative systematic-review screening workspace."""
import io
import secrets

import pandas as pd
import streamlit as st

from openmedreview.cloud import configured, db, sign_in, sign_out, sign_up

st.set_page_config(page_title="OpenMedReview", page_icon="📚", layout="wide")
st.title("📚 OpenMedReview")
st.caption("Collaborative, transparent study screening for systematic reviews.")

if not configured():
    st.error("Cloud database is not connected yet.")
    st.markdown(
        "An administrator must create a Supabase project, run the SQL in "
        "`supabase/schema.sql`, and add `SUPABASE_URL` and `SUPABASE_KEY` "
        "to this app's Streamlit Secrets. See the repository README."
    )
    st.stop()

if not st.session_state.get("auth_access_token"):
    st.subheader("Researcher account")
    login_tab, signup_tab = st.tabs(["Sign in", "Create account"])
    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Sign in", type="primary")
        if submitted:
            try:
                sign_in(email.strip(), password)
                st.rerun()
            except Exception as error:
                st.error(f"Sign-in failed: {error}")
    with signup_tab:
        with st.form("signup_form"):
            new_email = st.text_input("Email address", key="signup_email")
            new_password = st.text_input("Password (at least 8 characters)", type="password", key="signup_password")
            confirmation = st.text_input("Confirm password", type="password")
            create = st.form_submit_button("Create account")
        if create:
            if len(new_password) < 8:
                st.error("Use a password with at least 8 characters.")
            elif new_password != confirmation:
                st.error("The passwords do not match.")
            else:
                try:
                    response = sign_up(new_email.strip(), new_password)
                    if response.session:
                        st.success("Account created. You are signed in.")
                        st.rerun()
                    else:
                        st.success("Account created. Check your email to confirm it, then sign in.")
                except Exception as error:
                    st.error(f"Account creation failed: {error}")
    st.caption("Use a unique password. Email confirmation may be required depending on the Supabase Auth settings.")
    st.stop()

try:
    api = db()
    user_id = st.session_state["user_id"]
except Exception as error:
    st.error(f"Your session needs attention: {error}")
    if st.button("Sign out and return to sign in"):
        sign_out()
        st.rerun()
    st.stop()

with st.sidebar:
    st.write(f"Signed in as **{st.session_state.get('user_email', 'researcher')}**")
    if st.button("Sign out"):
        sign_out()
        st.rerun()

st.header("1. Research projects")
with st.expander("Create a project", expanded=False):
    with st.form("create_project"):
        project_name = st.text_input("Project name", max_chars=120)
        create_project = st.form_submit_button("Create project")
    if create_project:
        if len(project_name.strip()) < 2:
            st.error("Enter a project name with at least 2 characters.")
        else:
            try:
                code = secrets.token_urlsafe(18)
                created = api.table("projects").insert({
                    "name": project_name.strip(),
                    "owner_id": user_id,
                    "invite_code": code,
                }).execute().data
                project = created[0]
                api.table("project_members").insert({
                    "project_id": project["id"],
                    "user_id": user_id,
                    "role": "owner",
                }).execute()
                st.session_state["active_project_id"] = project["id"]
                st.success("Project created.")
                st.rerun()
            except Exception as error:
                st.error(f"Could not create project: {error}")

with st.expander("Join a project using an invitation code", expanded=False):
    with st.form("join_project"):
        invite_code = st.text_input("Invitation code")
        join = st.form_submit_button("Join project")
    if join:
        try:
            result = api.rpc("join_project_by_code", {"code": invite_code.strip()}).execute()
            st.session_state["active_project_id"] = result.data
            st.success("You joined the project.")
            st.rerun()
        except Exception as error:
            st.error(f"Could not join project: {error}")

try:
    memberships = api.table("project_members").select("project_id, role").eq("user_id", user_id).execute().data
    project_ids = [item["project_id"] for item in memberships]
    projects = []
    if project_ids:
        projects = api.table("projects").select("id, name, owner_id, invite_code").in_("id", project_ids).order("created_at", desc=True).execute().data
except Exception as error:
    st.error(f"Could not load your projects: {error}")
    st.stop()

if not projects:
    st.info("Create a project or join one with an invitation code to get started.")
    st.stop()

project_lookup = {p["id"]: p for p in projects}
default_id = st.session_state.get("active_project_id")
if default_id not in project_lookup:
    default_id = projects[0]["id"]
selected_id = st.selectbox(
    "Select project",
    options=list(project_lookup),
    index=list(project_lookup).index(default_id),
    format_func=lambda pid: project_lookup[pid]["name"],
)
st.session_state["active_project_id"] = selected_id
project = project_lookup[selected_id]
membership = next((m for m in memberships if m["project_id"] == selected_id), {})
is_owner = membership.get("role") == "owner"

if is_owner:
    st.info("Project invitation code (share only with trusted collaborators):")
    st.code(project["invite_code"])
    st.caption("Anyone with this code and an OpenMedReview account can join. Regenerate/revoke codes in a future version; share it privately.")

st.header("2. Import studies")
uploaded = st.file_uploader("Upload a CSV with a title column", type=["csv"], key=f"upload-{selected_id}")
if uploaded is not None:
    try:
        frame = pd.read_csv(io.BytesIO(uploaded.getvalue())).fillna("")
        if "title" not in frame.columns:
            st.error("Your CSV needs a column named title.")
        else:
            for col in ("authors", "year", "DOI", "abstract"):
                if col not in frame.columns:
                    frame[col] = ""
            if st.button(f"Import {len(frame)} studies into this project"):
                existing = api.table("studies").select("title, doi").eq("project_id", selected_id).execute().data
                known = {(r["title"], r["doi"]) for r in existing}
                rows = []
                for _, record in frame.iterrows():
                    title = str(record["title"]).strip()
                    doi = str(record["DOI"]).strip()
                    if title and (title, doi) not in known:
                        rows.append({
                            "project_id": selected_id,
                            "title": title,
                            "authors": str(record["authors"]),
                            "year": str(record["year"]),
                            "doi": doi,
                            "abstract": str(record["abstract"]),
                        })
                        known.add((title, doi))
                if rows:
                    api.table("studies").insert(rows).execute()
                st.success(f"Imported {len(rows)} new studies. Existing title/DOI matches were skipped.")
                st.rerun()
    except Exception as error:
        st.error(f"Could not read or import this CSV: {error}")

st.header("3. Screening")
active_reviewer = st.radio("Your reviewer role for this session", [1, 2], format_func=lambda x: f"Reviewer {x}", horizontal=True)
decision_col = f"reviewer_{active_reviewer}_decision"
reason_col = f"reviewer_{active_reviewer}_reason"
other_decision_col = f"reviewer_{2 if active_reviewer == 1 else 1}_decision"

try:
    records = api.table("studies").select("*").eq("project_id", selected_id).order("created_at").execute().data
except Exception as error:
    st.error(f"Could not load study records: {error}")
    st.stop()

if not records:
    st.info("Import a CSV to add studies to this project.")
else:
    st.caption(f"{len(records)} studies in this project. Decisions are saved to the shared database.")
    for record in records:
        with st.expander(record["title"], expanded=False):
            st.write(f"**Authors:** {record['authors']}  |  **Year:** {record['year']}")
            if record["doi"]:
                st.write(f"**DOI:** {record['doi']}")
            if record["abstract"]:
                st.write(record["abstract"])
            decision = st.selectbox(
                f"Reviewer {active_reviewer} decision",
                ["Not screened", "Include", "Exclude", "Maybe"],
                index=["Not screened", "Include", "Exclude", "Maybe"].index(record[decision_col]),
                key=f"{decision_col}-{record['id']}",
            )
            reason = st.text_input(
                "Exclusion reason (required when excluding)",
                value=record[reason_col],
                key=f"{reason_col}-{record['id']}",
            )
            if st.button("Save decision", key=f"save-{active_reviewer}-{record['id']}"):
                if decision == "Exclude" and not reason.strip():
                    st.error("An exclusion reason is required.")
                else:
                    try:
                        api.table("studies").update({
                            decision_col: decision,
                            reason_col: reason.strip(),
                        }).eq("id", record["id"]).eq("project_id", selected_id).execute()
                        st.success("Decision saved.")
                        st.rerun()
                    except Exception as error:
                        st.error(f"Could not save decision: {error}")

st.header("4. Project progress and agreement")
total = len(records)
r1_done = sum(r["reviewer_1_decision"] != "Not screened" for r in records)
r2_done = sum(r["reviewer_2_decision"] != "Not screened" for r in records)
pending = sum("Not screened" in (r["reviewer_1_decision"], r["reviewer_2_decision"]) for r in records)
complete = total - pending
agree = sum(
    r["reviewer_1_decision"] == r["reviewer_2_decision"] != "Not screened"
    for r in records
)
disagree = complete - agree
m1, m2, m3, m4 = st.columns(4)
m1.metric("Studies", total)
m2.metric("Awaiting both reviews", pending)
m3.metric("Agreement", agree)
m4.metric("Disagreements", disagree)
st.write(f"Reviewer 1 completed: {r1_done}/{total} · Reviewer 2 completed: {r2_done}/{total}")
st.write(f"Agreement among completed pairs: {round(agree / complete * 100) if complete else 0}%")
if disagree:
    st.warning("Resolve disagreements through discussion or a third reviewer. No decision is selected automatically.")

if records:
    export = []
    for r in records:
        status = "Pending" if "Not screened" in (r["reviewer_1_decision"], r["reviewer_2_decision"]) else ("Agreement" if r["reviewer_1_decision"] == r["reviewer_2_decision"] else "Disagreement — resolve")
        export.append({
            "title": r["title"], "authors": r["authors"], "year": r["year"],
            "DOI": r["doi"], "abstract": r["abstract"],
            "reviewer_1_decision": r["reviewer_1_decision"],
            "reviewer_1_exclusion_reason": r["reviewer_1_reason"],
            "reviewer_2_decision": r["reviewer_2_decision"],
            "reviewer_2_exclusion_reason": r["reviewer_2_reason"],
            "reviewer_status": status,
        })
    out = io.StringIO()
    pd.DataFrame(export).to_csv(out, index=False)
    st.download_button("Export project screening data (CSV)", out.getvalue().encode("utf-8"), "openmedreview_project_export.csv", "text/csv")

st.caption("Security: project data is protected by Supabase Row Level Security. Do not upload patient-identifiable or confidential clinical data. Reviewer 1/2 are project roles, not verified identities; assign them carefully within your team.")
