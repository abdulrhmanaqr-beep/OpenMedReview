# OpenMedReview

An open-source web application for organizing systematic reviews and meta-analyses through structured study screening, shared projects, and reproducible exports.

## Current features

- Email/password researcher accounts using Supabase Auth.
- Shared research projects with invitation codes.
- Persistent study records stored in Supabase Postgres.
- Independent Reviewer 1 and Reviewer 2 screening decisions.
- Required exclusion reasons.
- Agreement, disagreement, and pending-review tracking.
- CSV import and project-level CSV export.
- Database Row Level Security (RLS) policies for project membership.

## Deployment setup

The Streamlit app requires a Supabase project. Complete these steps before using the collaborative version.

### 1. Create a Supabase project

Create a project at [Supabase](https://supabase.com/dashboard). In the project dashboard, open **Project Settings → API** and copy the Project URL and publishable/anon key. Never use or expose a service-role/secret key in this Streamlit app.

### 2. Create the database tables and security policies

In Supabase, open **SQL Editor → New query**. Copy the entire contents of [supabase/schema.sql](supabase/schema.sql) into the editor and run it. This creates the project, membership, and study tables, the invitation-code join function, and Row Level Security policies.

Do not disable RLS. The policies ensure authenticated users can only read and modify studies in projects they belong to.

### 3. Configure Streamlit Secrets

Open the OpenMedReview app dashboard in Streamlit Community Cloud, choose **Settings → Secrets**, and add:

```toml
SUPABASE_URL = "https://YOUR-PROJECT-REF.supabase.co"
SUPABASE_KEY = "YOUR_SUPABASE_PUBLISHABLE_OR_ANON_KEY"
```

Save the secrets. Never put real credentials in GitHub, README files, issue reports, or screenshots. Do not use a Supabase service-role key here.

### 4. Restart and create accounts

Restart the Streamlit app. Create a researcher account with an email and password. If email confirmation is enabled in Supabase Auth, confirm the email before signing in.

## How collaboration works

1. A researcher creates a project.
2. The project owner shares its invitation code privately with collaborators.
3. Collaborators create their own accounts and join with the code.
4. Researchers select Reviewer 1 or Reviewer 2 and save decisions. Changes are stored in the shared database.
5. The project dashboard reports agreement, disagreement, and pending studies.
6. Export the project's screening records to CSV.

Reviewer 1 and Reviewer 2 are project roles selected in the app, not identity-bound assignments. Team members must coordinate who uses each role. A third reviewer can resolve disagreements outside the app; the app never chooses a final decision automatically.

## Run locally

1. Install Python 3.10 or newer.
2. Install dependencies: `pip install -r requirements.txt`.
3. Set `SUPABASE_URL` and `SUPABASE_KEY` as Streamlit secrets.
4. Run `streamlit run app.py`.

## Security and limitations

- Database access is protected with Supabase Row Level Security; review the SQL policies before deploying to real teams.
- Invitation codes are bearer invitations. Share them privately. Anyone who has a valid code can join that project.
- The current prototype does not include email-based invitations, role-bound reviewer identities, a third-reviewer adjudication interface, audit history, or project deletion UI.
- Do not upload patient-identifiable, confidential, or otherwise restricted clinical data.
- Screening decisions must be made and checked by qualified human reviewers. This app does not make automated eligibility decisions or calculate meta-analysis statistics.
- Before production or institutional use, complete security review, backup planning, access-control testing, and privacy review.

## License

MIT
