# OpenMedReview

An open-source toolkit to simplify systematic reviews and meta-analyses through structured study screening, data extraction, and research organization.

## Current status

The first prototype supports CSV import, title/abstract screening (Include / Exclude / Maybe), required exclusion reasons, and CSV export.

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
