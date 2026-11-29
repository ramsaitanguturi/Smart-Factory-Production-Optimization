# Smart Factory Production Optimization

An Industry 4.0 decision-support and predictive maintenance application combining physics-based telemetry simulation, machine learning prognostics, and constraint-based production scheduling.

## Main Features

- Real-time factory digital twin monitoring across CNC, robotic welding, and injection molding machines
- Predictive maintenance with XGBoost failure classification and Random Forest Remaining Useful Life (RUL) estimation
- Multi-objective production scheduling using Google OR-Tools CP-SAT to balance tardiness, machine risk, and energy tariffs
- Production order queue management, delay risk scoring, energy analytics, and interactive What-If simulation

## Technology Stack

- **Frontend & Visualization:** Streamlit, Plotly, Pandas
- **Machine Learning:** XGBoost, scikit-learn, NumPy, SciPy, Joblib
- **Optimization & Database:** Google OR-Tools (CP-SAT), SQLite

## Installation

```bash
pip install -r requirements.txt
```

## How to Run

```bash
streamlit run app.py
```
