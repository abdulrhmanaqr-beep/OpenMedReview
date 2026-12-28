# OpenMedReview

An open-source toolkit to simplify systematic reviews and meta-analyses through structured study screening, data extraction, and research organization.

## Current status

The prototype supports CSV import, independent Reviewer 1 / Reviewer 2 title/abstract decisions (Not screened / Include / Exclude / Maybe), required exclusion reasons, a PRISMA-style progress summary, reviewer agreement/disagreement counts, and CSV export.

## Run locally

1. Install Python 3.10 or newer.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the app:

   ```bash
   streamlit run app.py
   ```

## Try the example

Download `sample_studies.csv` from this repository and upload it in the app. The records are fictional and are included only for testing.

## Deploy

This app is designed for Streamlit Community Cloud. Create a new app connected to this GitHub repository, select the `main` branch, and set the main file path to `app.py`.

## Screening progress overview

The app reports imported records, screened records, records not yet screened, records marked Include, records marked Exclude, and records marked Maybe. This is a PRISMA-style title/abstract progress overview, not a complete PRISMA flow diagram. Records start as **Not screened** so the progress percentage does not count untouched records as screened.

## Dual-reviewer screening

Select Reviewer 1 or Reviewer 2 before screening. The other reviewer's individual decisions are hidden while the selected reviewer works. The app summarizes completed pairs as agreement or disagreement; it never makes an automatic final decision. Export includes both decisions and a per-record status. The active reviewer is selected from a switch, and the other reviewer's individual choices are hidden during screening.

**Prototype limitation:** decisions currently live in the active Streamlit browser session. This supports sequential screening by two people using the same open browser session, switching between Reviewer 1 and Reviewer 2. It does not yet synchronize separate users or devices, provide authentication, or durably save projects; reloading or closing the session can erase progress. Do not use it as a production remote-collaboration workflow.

## Tests

Run the screening logic tests with:

```bash
python -m unittest discover -s tests
```

## Safety and privacy

- Screening decisions must be made and checked by human reviewers.
- Do not upload patient-identifiable or confidential clinical data.
- This prototype does not make automated eligibility decisions or calculate meta-analysis statistics.

## Project scope

See [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md) for the planned version 0.1 goals and design principles.

## License

MIT
