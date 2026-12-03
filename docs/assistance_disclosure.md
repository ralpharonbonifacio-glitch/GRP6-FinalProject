# External Resources & Assistance Disclosure

**Project:** A Regional Analysis of Palay and Corn Production and Harvested Area in the Philippines, 2016–2026  
**Group:** Group 6 ? Section 2DSA1 (DSA4153)

---

## 1. External Data & Open-Source Software Citations

- **Philippine Statistics Authority (PSA) OpenSTAT (2026):** *Palay and Corn: Volume of Production in Metric Tons by Ecosystem/Croptype, Quarter, Semester, Region and Province, 1987–2026*. Available at `https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2E__CS/0012E4EVCP0.px/?rxid=bdf9d8da-`
- **Philippine Statistics Authority (PSA) OpenSTAT (2026):** *Palay and Corn: Area Harvested in Hectares by Ecosystem/Croptype, Quarter, Semester, Region and Province, 1987–2026*. Available at `https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2E__CS/0022E4EAHC0.px/?rxid=b76dcbcc-f5b8-46db-9a08-cec4d1bad744`
- **Python Scientific Stack:**
  - Harris, C. R., et al. (2020). Array programming with NumPy (`numpy==2.5.3`). *Nature*, 585, 357?362.
  - McKinney, W. (2010). Data structures for statistical computing in Python (`pandas==3.0.5`). *Proceedings of the 9th Python in Science Conference*, 56?61.
  - Hunter, J. D. (2007). Matplotlib: A 2D graphics environment (`matplotlib==3.11.2`). *Computing in Science & Engineering*, 9(3), 90?95.
  - Krekel, H., et al. (2004). `pytest` testing framework (`pytest==9.2.0`).

---

## 2. Authorized AI Assistance Disclosure

| Tool Used | Purpose | Affected Work / Artifacts | Verification & Human Oversight |
| :--- | :--- | :--- | :--- |
| **Google Gemini** (Authorized Course AI Assistant) | Code structure review, edge-case hardening suggestions, unit-test boilerplate scaffolding, and Markdown/DOCX formatting assistance | `src/*.py` defensive input checks (`parse_numeric_series`, header fallback, zero-area guards), `tests/test_edge_cases_hardening.py`, `README.md`, and `docs/` report formatting | All generated code and text were line-by-line inspected by Group 6 members, cross-checked against actual PSA OpenSTAT CSV outputs (`data/processed/`), and verified via the 51-test `pytest` suite (`51/51` passing) and full end-to-end notebook execution. |
