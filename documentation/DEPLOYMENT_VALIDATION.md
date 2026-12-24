# Deployment preparation and test results

- Original ZIP SHA-256: 82af38f413f2bb0a6e51d4474920dcf4b1a329e501966f3810eaffa9842e7498.
- Original CSV: 184,959,011 bytes. Gzip CSV: 25,236,757 bytes (24.07 MiB).
- Decompressed CSV SHA-256 equals original:
  854966d543b5e4cc65ff6c456ef5521a52cb8c9a99f0fdc824be11a6b593e686.
  Therefore all rows, columns, raw values and original CSV bytes are preserved.
- Final frontend HTML, CSS, JS and analysis modules unchanged except the
  loader's compressed-file path. Web server now reads PORT, supports --host,
  disables automatic browser opening on a host and exposes /health.
- Python tests run under Python 3.12.16, pandas 2.2.3, numpy 2.3.5 and
  locally available Plotly 5.20.0.
- Existing baseline and decision-support checks: PASSED.
- HTTP test: PASSED for health, HTML/CSS/JS/Plotly assets, API options,
  all seven dashboard pages (18 chart definitions in total), all 114,050
  listings, Germany/Electric price-filter result of 570, vehicle comparison,
  empty result handling, and filtered CSV export of 570 records.
- Median price EUR 39,880; average EUR 57,179.33; 25 brands; 8 countries.
  Original decision-support tests confirmed 50,341 petrol listings and
  7,167 electric listings (6.29% of known-fuel listings).
- Browser-level rendering and clicks could not be tested: local Chromium
  executable was missing. HTTP and data checks succeeded. No deployment
  was made to an actual Render account; verify the live URL after deployment.
- Original supplied notebooks and documentation are retained for reference.
