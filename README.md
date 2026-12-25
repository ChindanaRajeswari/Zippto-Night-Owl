# Zippto Night Owl: Are Late-Night Orders Making or Losing Money?

## Project Overview

Zippto is a 10-minute grocery delivery platform operating across four cities. This project analyzes late-night orders placed between **12:00 AM and 4:00 AM IST** to understand their financial performance, customer behaviour, delivery operations, and the impact of free delivery.

The objective is to help business leaders decide whether late-night operations should be expanded, optimized, or restricted.

## Business Objectives

- Analyze day versus night order performance.
- Measure Gross Merchandise Value (GMV) and Average Order Value (AOV).
- Calculate contribution margin using the supplied cost assumptions.
- Identify city-wise and hourly performance differences.
- Evaluate repeat night customer behaviour.
- Analyze refund rates and data quality.
- Measure the impact of the free-delivery experiment.
- Provide data-driven recommendations to the CFO.

## Tools and Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- SciPy
- Plotly
- Streamlit
- VS Code

## Project Structure

```text
Zippto_Night_Owl/
│
├── data/
│   ├── cost_rider_by_hour.csv
│   ├── cost_sheet.json
│   ├── customers.csv
│   ├── experiment_assignment.csv
│   ├── orders.csv
│   ├── orders_classified.csv
│   ├── orders_cleaned_intermediate.csv
│   ├── orders_final_cleaned.csv
│   ├── orders_since_launch.csv
│   ├── q2_city_net_gmv.csv
│   ├── q6_city_contribution_margin.csv
│   ├── q6_night_day_contribution_margin.csv
│   ├── q8_night_customer_counts.csv
│   ├── q9_refund_rate.csv
│   ├── q12_experiment_summary.csv
│   ├── q12_statistical_tests.csv
│   ├── q12_user_level_metrics.csv
│   ├── q12_weekly_novelty.csv
│   ├── questions.md
│   ├── README.md
│   ├── riders.csv
│   └── stores.csv
│
├── app.py
├── business_questions.py
├── cfo_recommendation.md
├── check_refunds.py
├── clean_data.py
├── hello.py
├── inspect_costs.py
├── inspect_data.py
├── inspect_experiment.py
├── q2_net_gmv.py
├── q6_contribution_margin.py
├── q7_to_q11.py
├── q12_experiment_analysis.py
├── q12_final_validation.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Key Findings

### 1. Order Performance

- Total cleaned delivered orders: **316,981**
- Night orders: **29,343**
- Day orders: **287,638**
- Night orders represented approximately **9.26%** of all delivered orders across the 16-week dataset.

### 2. Average Order Value

| Period | Average Order Value |
|---|---:|
| Day | ₹575.30 |
| Night | ₹475.08 |

Night orders had a lower average order value than day orders.

### 3. On-Time Delivery

| Period | On-Time Delivery Rate |
|---|---:|
| Day | 66.58% |
| Night | 80.31% |

Night deliveries had a higher on-time delivery rate.

### 4. Contribution Margin

| Period | Contribution Margin | CM per Order |
|---|---:|---:|
| Day | ₹14,030,313.76 | ₹97.17 |
| Night | -₹668,313.43 | -₹22.78 |

Under the supplied cost assumptions, night operations generated a negative contribution margin.

**Note:** Contribution margin is calculated using the supplied revenue and cost components. It does not represent the company's complete operating profit.

### 5. Free-Delivery Experiment

The experiment compared users assigned to a control group and a free-delivery group.

Key observations:

- Free delivery increased night orders per assigned user by approximately **14.85%**.
- The increase in night ordering frequency was statistically significant.
- Total contribution margin per assigned user decreased by approximately **₹14.16**.
- The conversion-rate difference was not statistically significant.
- The weekly night-order lift reduced over the experiment period.

These findings suggest that free delivery encouraged more frequent night ordering but reduced contribution margin per user.

## Business Recommendations

1. Avoid expanding the existing late-night model universally.
2. Review Hyderabad's night contribution margin, which was the weakest among the four cities.
3. Optimize rider and store operating costs.
4. Avoid offering free delivery to all night customers.
5. Consider targeted promotions for selected customer segments.
6. Monitor contribution margin, repeat ordering, refunds, and customer behaviour weekly.

Refer to `cfo_recommendation.md` for the detailed CFO recommendation.

## Streamlit Dashboard

The project includes an interactive Streamlit dashboard with:

- Overall business KPIs
- Day versus night comparison
- City-wise performance
- Hourly order trends
- Free-delivery experiment results
- Statistical test results
- Weekly novelty trend

### Live Dashboard

[Open Zippto Night Owl Analytics Dashboard](https://zippto-night-owl-undrd9cuf4yatx4pgfkupr.streamlit.app/)

## How to Run the Project

### Step 1: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 2: Run the Streamlit dashboard

```bash
python -m streamlit run app.py
```

### Step 3: Open the local dashboard

Open the URL displayed in the terminal, usually:

```text
http://localhost:8501
```

## Conclusion

The analysis indicates that late-night ordering has customer demand and better on-time delivery performance, but the current operating model generates negative contribution margin under the supplied cost assumptions.

A targeted, city-specific optimization strategy is recommended instead of a universal expansion of late-night operations.

---

**Project:** Zippto Night Owl  
**Focus:** Data Analytics | Business Analysis | Experiment Analysis  
**Dashboard:** Streamlit and Plotly


## SQL Analysis

SQL analysis was performed using SQLite to answer key business questions.

The SQL queries cover:
- Total delivered orders
- Day vs night order comparison
- City-wise order performance
- Average Order Value (AOV)
- Hourly order trends
- Refunds and cancellations
- Average delivery time
- Promotion-wise performance
- City-wise Gross Merchandise Value (GMV)

### How to Run SQL Analysis

1. Install the required Python libraries:

   pip install pandas

2. Create the SQLite database:

   python load_data_to_sqlite.py

3. Execute the SQL analysis:

   python run_sql_analysis.py

The SQL queries are available in sql_analysis.sql.

**GitHub Repository:** [Zippto Night Owl](https://github.com/ChindanaRajeswari/Zippto-Night-Owl)
