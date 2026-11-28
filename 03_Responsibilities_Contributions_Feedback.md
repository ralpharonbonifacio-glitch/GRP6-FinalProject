# Responsibilities, Contributions, and Feedback

## Week 8 Responsibilities

| Member | Responsibility |
|---|---|
| **Ralph Aron Bonifacio** | Identified the study group, project title, intended audience, problem, and analytical questions. Documented the proposed PSA OpenSTAT datasets, including their providers, coverage, relevant fields, and possible integration keys. Conducted the initial Python inspection by loading both datasets and checking their shape, columns, data types, crop categories, geolocation values, and basic data quality issues. Also performed the initial validation of the proposed integration keys. |
| **Eivrard Seraphim Franco** | Prepared the written explanation of the initial Python inspection, including the dataset structure, data types, identified quality issues, and connection of the inspected variables to the analytical questions. |
| **Matthew Zachary Medallon** | Planned the proposed program workflow, including data acquisition, validation, cleaning, integration, analysis, visualization, testing, and execution, as well as the planned programmer and reviewer for each component. |
| **Josef Jayden Nepomuceno** | Identified possible project risks involving data access, mismatched integration keys, missing information, privacy, project scope, and schedule. Also proposed a feasible fallback approach in case issues arise during the project. |
| **Andrei Karl Dela Cruz** | Prepared the week-by-week project work plan through Week 17 and identified questions for instructor feedback during the Week 8 check-in. |

These responsibilities reflect the group's assigned tasks for the Week 8 Check-in 1 proposal and programming plan. Responsibilities and contributions will be updated as the project progresses.

## Week 8 Contributions

- The group selected two related PSA OpenSTAT datasets covering palay and corn production and harvested area.
- The group defined the 2016–2026 project scope and three analytical questions.
- The group conducted an initial inspection of the datasets and identified basic data quality issues.
- The proposed integration keys were checked for matching records between the two datasets.
- The group prepared the proposal and programming plan for the Week 8 check-in.

## Peer Review and Collaboration

Each member will review the work of other group members as the project progresses. Reviews, revisions, and collaboration will be recorded in this file.

| Date | Member | Work Reviewed | Reviewer | Comments / Changes |
|---|---|---|---|---|
| TBD | TBD | TBD | TBD | To be updated |
| TBD | TBD | TBD | TBD | To be updated |

## Instructor Feedback

| Date | Feedback | Action Taken | Owner | Evidence |
|---|---|---|---|---|
| TBD | Week 8 check-in feedback | To be updated after the check-in | TBD | TBD |

## Future Contributions

The responsibilities listed above are for the Week 8 Check-in 1 proposal and programming plan. As the project continues, the group will record actual coding contributions, peer reviews, revisions, instructor feedback, and other substantive work in this file.

### Data Acquisition & Validation Implementation (Post-Week 8)
- **Ralph Aron Bonifacio:** Implemented the modular `src/data_acquisition.py` pipeline supporting repeatable PSA OpenSTAT CSV loading (`load_psa_csv`), schema/sentinel quality inspection (`inspect_raw_quality`), integration key verification (`validate_integration_keys`), and 2016–2026 sample dataset generation (`generate_sample_datasets`). Refactored `notebooks/week8_initial_inspection.ipynb` to import directly from `src/data_acquisition.py` and documented dataset provenance, data dictionary, and validation checks in `docs/data_documentation.md`.