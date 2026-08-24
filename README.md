# EV Charging Station Demand & Utilization Analysis

A deployable Streamlit EDA application for EV charging-session data.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then upload your EV charging CSV.

## Deploy

This app is designed for Streamlit Community Cloud. Put `app.py` and `requirements.txt` in a GitHub repository, then create a Streamlit deployment using `app.py` as the main file.

The app accepts a CSV upload, so the dataset does not need to be committed to the repository.

## Expected columns

The app works best with:
- Station_ID
- Date
- Start_Time
- End_Time
- Energy_Consumed
- Charging_Cost
- Vehicle_Type

Column names can be adapted from the sidebar if your dataset uses different names.
