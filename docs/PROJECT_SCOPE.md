# OpenMedReview — Project Scope

## Purpose
OpenMedReview is an open-source toolkit to help research teams organize systematic reviews and meta-analyses. The first version will focus on transparent, reproducible study screening and structured data extraction.

## Intended users
- Medical students and early-career researchers
- Systematic-review teams
- Supervisors coordinating screening and extraction

## Version 0.1 goals
1. Import study records from a CSV file.
2. Store basic citation details (title, authors, year, DOI, and abstract).
3. Record title/abstract screening decisions: not screened, include, exclude, or maybe.
4. Require an exclusion reason when a record is excluded.
5. Export screening decisions to CSV.
6. Show a PRISMA-style progress summary for imported, screened, not screened, included, excluded, and maybe records.
7. Support two independent reviewer decision fields and flag agreement, disagreement, and pending records.
8. Provide a small example dataset with fictional records for testing.

## Not in the first version
- Automated eligibility decisions
- AI-generated extraction without human verification
- Statistical meta-analysis calculations
- Storage of patient-identifiable or confidential clinical data

## Design principles
- Human decisions remain authoritative.
- Every screening decision should be traceable.
- Imports and exports should use documented, open formats.
- The tool should be simple enough for new researchers to use.
- No real patient data should be included in examples, tests, or issue reports.

## Initial technical direction
Start with a small Python application and automated tests. Keep the core screening logic independent from any user interface so a web interface can be added later.

## How to contribute
Contributors can help by reporting reproducible bugs, improving documentation, adding tests, and implementing clearly scoped features. See the repository README for setup instructions as they are added.