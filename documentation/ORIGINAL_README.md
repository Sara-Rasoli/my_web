# AutoInsight — Automotive Market Analytics

## Run the final dashboard

1. Extract the ZIP and open the AutoInsight folder.
2. Open a terminal or Anaconda Prompt in this folder (Python 3.10+).
3. Install the web dashboard dependencies if needed:

   ```bash
   python -m pip install "pandas>=2.0" "numpy>=1.25" "plotly>=5.18"
   ```

4. Start the final application:

   ```bash
   python dashboard/web_app.py
   ```

5. Open http://127.0.0.1:8502 if the browser does not open automatically.
   Stop the dashboard with Ctrl+C.

## Validation

```bash
python dashboard/test_data.py
python dashboard/test_decision_support.py
```

Expected baseline: 114,050 listings, 25 brands, 8 countries, median asking
price EUR 39,880. Germany + Electric + EUR 5,000–50,000: 570 listings.

## Project contents

- data/cleaned/ — validated CSV required for the dashboard.
- data/results/ — group EDA summary files.
- notebooks/ — supplied preprocessing, visualization and dashboard development notebooks.
- dashboard/ — final Python/HTML/CSS/JavaScript web application, tests and earlier Streamlit prototype.
- documentation/ — evaluation notes.

The final dashboard runs directly on the cleaned CSV. The original
preprocessing notebook was written for Google Colab and references the
original raw dataset/Google Drive path; it is not required to run the dashboard.
The earlier Streamlit prototype is optional (install Streamlit separately).

Dataset: AutoScout24 Car Listings Dataset (2025).
Source: https://doi.org/10.5281/zenodo.17643343
Listings represent advertised asking prices, not completed purchases.
