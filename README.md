## The visualisation

Open the Tableau Public link in my report. It runs in the browser, with nothing to install. The workbook (with its data) can be downloaded from the same page.

## How to use

- Drag across the top chart to pick a range of years. The age and citizenship charts change to averages for those years, and the same years light up in every region row.
- Click an empty space to go back to all years.
- Use the Sex filter to switch between both sexes, male and female.
- Hover over any chart for exact values.

## Files

- `prep.py`: turns the raw CSO tables into the files below (run with `python3 prep.py`)
- `data/raw_pea18.json`, `raw_pea03.json`, `raw_pea24.json`, `raw_pea23.json`: the four tables as downloaded from data.cso.ie (prep.py downloads them if they are missing)
- `data/migration_tableau.csv`: the file the Tableau workbook uses
- `data/migration.csv`: all values in one long table
- `data/migration.json`: the same data as JSON
- `screenshot.png`: the dashboard

## Data

CSO Population and Migration Estimates (April 2026), tables PEA18 (country), PEA03 (age group), PEA24 (immigration by citizenship) and PEA23 (emigration by citizenship), updated 24 August 2026. From https://data.cso.ie
