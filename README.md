# Food Delivery ETA & Dynamic Fee Estimator (Track C)

**Student:** Sanjida Akter (ID ending 0287)
**Dataset (as specified in assignment):** Food Delivery Time Prediction — Kaggle `denkuznetz/food-delivery-time-prediction`, 1,000 delivery logs with weather & traffic
**Target:** Delivery_Time_min

## Stages completed
1. **Data Ingestion & Hygiene:** 1,000×9 loaded. Missing: Weather 30, Traffic_Level 30, Time_of_Day 30, Courier_Experience_yrs 30 — imputed in pipeline (median/most-frequent). 0 duplicates. Order_ID dropped.
2. **EDA:** 5 charts. Delivery averages ~57 min, rises with distance; high traffic and rain/snow push ETA up; longer prep time adds directly; experience slightly reduces time.
3. **Feature Engineering & Splitting:** One-Hot Encoding, StandardScaler, 80/20 split, `random_state=287` (Student ID last 4 digits 0287).
4. **Baseline:** Multiple Linear Regression — MAE 6.19, RMSE 9.13, R² 0.821.
5. **Benchmarking:** Ridge RMSE 9.12, Lasso 9.06, Random Forest 10.26. **Winner: Lasso Regression.**
6. **Tuning & Serialization:** GridSearchCV Lasso alpha=0.05. Final MAE 6.15, RMSE 9.09, R² 0.822. Saved `model.pkl` (joblib).
7. **Interactive UI:** Streamlit `app.py` — distance, weather, traffic, time, vehicle, prep, experience → ETA + SLA warning. Deploy via GitHub → Streamlit Community Cloud / Hugging Face Spaces.
8. **Executive Business Memo:** below.

## Model comparison
| Model | MAE | RMSE | R2 |
|---|---|---|---|
| Lasso Regression | 6.13 | 9.06 | 0.823 |
| Ridge Regression | 6.19 | 9.12 | 0.821 |
| Multiple Linear Regression | 6.19 | 9.13 | 0.821 |
| Random Forest Regressor | 7.30 | 10.26 | 0.773 |

## Executive Business Memo
Before dispatch, a manager enters distance, weather, traffic and prep time and gets an ETA. Orders over 60 minutes are flagged as SLA risk, so the team can warn the customer early, add a surge fee, or assign a more experienced courier. Honest ETAs reduce refunds/cancellations; surge fees protect margin.

**3 test scenarios:** 3 km Clear/Low → 20.4 min; 10 km Rainy/High → 71.0 min (SLA risk); 18 km Snowy/High → 105.9 min (high risk).

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
