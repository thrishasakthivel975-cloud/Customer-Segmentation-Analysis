# Customer Segmentation Analysis — Data Analytics Internship

## Project overview
This project groups customers using K-Means clustering and explores demographic, spending, campaign-response and purchase-channel patterns. It includes a reproducible analysis script and an interactive Streamlit dashboard.

## Dataset
The supplied `customer_segmentation.csv` file contains 2,240 rows and 29 columns. It includes customer demographics, product-category spending, purchase-channel counts, recency and campaign response fields.

## Project files
- `data/customer_segmentation.csv` — original uploaded dataset.
- `analysis.py` — data cleaning, feature engineering, scaling, K-Means model selection, charts and output generation.
- `app.py` — interactive Streamlit dashboard.
- `requirements.txt` — Python dependencies.
- `outputs/` — generated cluster assignments, profiles, evaluation metrics and charts.
- `Project_Report.docx` — internship report (complete after reviewing the generated results).

## Run locally (Windows)
1. Install Python 3.10 or newer.
2. Extract the project ZIP.
3. Open Command Prompt in the extracted project folder.
4. Create a virtual environment (recommended): `python -m venv .venv`
5. Activate it: `.venv\Scripts\activate`
6. Install dependencies: `pip install -r requirements.txt`
7. Run analysis: `python analysis.py`
8. Start dashboard: `streamlit run app.py`
9. Open the local URL shown in the terminal (usually `http://localhost:8501`).

## Methodology
1. Load and inspect the dataset.
2. Remove exact duplicate rows (if present).
3. Fill missing `Income` values with the median.
4. Create `Total_Spend`, `Total_Purchases`, `Age`, `Total_Household_Children` and `Campaign_Acceptances` features.
5. Standardize numerical features so variables on larger scales do not dominate Euclidean distance.
6. Compare K-Means models for k=2 through k=7 using inertia and silhouette score; choose the candidate with the highest silhouette score.
7. Profile clusters and label them by average total spending rank.

## Important interpretation notes
- The dataset has 24 missing `Income` values; the analysis imputes these with the dataset median and records this in `outputs/analysis_summary.json`.
- The source dataset has no exact duplicate rows (verified by the analysis script).
- Cluster labels are algorithm-generated and may change if features, preprocessing or random seed change.
- Segment names (High Value, Upper-Mid Value, etc.) are descriptive labels assigned by average spending rank, not official labels from the dataset.
- `Age` is calculated as 2014 minus `Year_Birth`, matching the historical period represented by the dataset. It is not a current-age calculation.
- The dataset contains historical summary fields; do not claim it contains real-time purchase tracking.

## Submission checklist
- Run `python analysis.py` successfully.
- Run `streamlit run app.py` and capture screenshots of the dashboard.
- Include the generated charts from `outputs/charts/` in the report.
- Upload the project ZIP, report, and (if the portal permits) dashboard screenshots/results.
- Replace any placeholders in the report with your actual observations before submission.
