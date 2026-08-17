# Superstore Sales Analytics Dashboard

A portfolio-ready Streamlit dashboard for Superstore sales analysis.

## Files

- `app.py` — complete Streamlit application
- `requirements.txt` — required Python packages
- `Sample - Superstore.csv` — add your Superstore dataset here

## Windows Commands

Open Command Prompt or the VS Code terminal and run:

```bash
cd path\to\superstore-sales-dashboard
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

Then open:

`http://localhost:8501`

## If you already have Python and do not want a virtual environment

```bash
cd path\to\superstore-sales-dashboard
pip install -r requirements.txt
streamlit run app.py
```

## Stop the app

Press:

`Ctrl + C`

## Important

Put `Sample - Superstore.csv` in the same folder as `app.py`.

The app expects common Superstore columns such as:
- Order Date
- Sales
- Quantity
- Profit
- Category
- Sub-Category
- Region
- Segment
- Product Name
- Customer Name
- Order ID

The app automatically normalizes spaces and capitalization in column names.
