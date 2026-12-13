set -e
cd "$(dirname "$0")/src"
python s01_batch_history.py     | tee ../results/01_batch_run.txt
python s02_stream_external.py   | tee ../results/02_stream_run.txt
python s03_batch_clean.py       | tee ../results/03_clean_run.txt
python s04_forecast.py          | tee ../results/forecast_run.txt
python s05_reliability_tco.py   | tee ../results/reliability_tco_run.txt
python s06_catalog.py           | tee ../results/catalog_run.txt
python s07_diagrams.py
python s08_terminal_shots.py
