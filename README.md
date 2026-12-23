# AutoInsight — Automotive Market Analytics

This is the Render deployment copy of the final AutoInsight web dashboard.
Its HTML, CSS, JavaScript, charts, analysis, data and findings are preserved.
The earlier Streamlit prototype is included for reference, but Render runs
**dashboard/web_app.py**, not dashboard/app.py.

## Deploy

Read [DEPLOY_ON_RENDER.md](DEPLOY_ON_RENDER.md) for the exact GitHub and Render
instructions. The root requirements.txt and .python-version configure the
Python web service. render.yaml is an optional Render Blueprint.

## Run locally (Python 3.12)

From the folder containing this README:

    python -m pip install -r requirements.txt
    python dashboard/web_app.py

Open http://127.0.0.1:8502 if a browser does not open. Stop with Ctrl+C.
With PORT provided by a host, the server automatically listens on
0.0.0.0:PORT and does not attempt to open a browser.

## Validate

    python dashboard/test_data.py
    python dashboard/test_decision_support.py
    python dashboard/test_web_deployment.py

Expected: 114,050 listings, 25 brands, 8 countries, median EUR 39,880.
Germany + Electric + EUR 5,000–50,000: 570 listings.

## Data and preserved project files

The original 184,959,011-byte CSV is gzip-compressed losslessly.
The dashboard reads it directly; no extraction is needed to run the dashboard.
The archive contains all 114,050 listings and every original column and value.
The original notebooks are included unchanged. If a notebook needs the original
uncompressed path, restore a separate local CSV with:

    python -c "import gzip,shutil; a=gzip.open('data/cleaned/cleaned_car_sales.csv.gz','rb'); b=open('data/cleaned/cleaned_car_sales.csv','wb'); shutil.copyfileobj(a,b); a.close(); b.close()"

Do not upload the uncompressed CSV to GitHub. The preprocessing notebook was
originally written for Colab and still references its original raw dataset
and Google Drive path; it is not required for hosting.

The earlier Streamlit prototype is optional; install its separate dependencies
from dashboard/requirements.txt only if you intend to run it.

Dataset: AutoScout24 Car Listings Dataset (2025).
Source: https://doi.org/10.5281/zenodo.17643343
Listings represent advertised asking prices, not completed purchases.
