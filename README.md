# Zippto Night Owl
[Read the CFO memo and report](Night-Owl.pdf) · [12 answers with SQLite](answers.csv) · [Experiment intervals](experiment.csv)

Night delivery lost INR 21.52 per order. Free delivery increased frequency but reduced contribution even before fixed costs. Test paid service in dense catchments.

## Reproduce
Use Python 3.12+ and run from the repository root.
1. Extract the [v1.1 source](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) outside the repo.
2. Run `python -m pip install -r requirements.txt reportlab`.
3. Run `python build.py PATH_TO_EXTRACTED_FOLDER` then `python report.py`. The narrative in report.py is specific to v1.1. build.py creates an in-memory SQLite database and runs the answer queries. The city tables show per-order averages except counts.
4. Run `python -m streamlit run app.py`. The checked-in compressed extract uses remapped buyer numbers and omits original IDs for orders, customers and riders. No external database is needed.

The default view covers all post-launch night orders. Clear the hour band to see all deliveries. Use the sidebar for date, geography and assignment breakdowns. Ask the data uses fixed keyword rules. The experimental denominator includes all assigned users, while dashboard repeat includes only buyers within the filters.

AI assisted with code, analysis and writing. See page 2 for checks and a corrected duplicate-count error.
