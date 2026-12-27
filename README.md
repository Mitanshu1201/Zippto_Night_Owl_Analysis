# 🦉 Zippto Night Owl — Operations, Unit Economics & A/B Experiment Analytics

An end-to-end data analytics case study evaluating the operational performance, unit economics, and free-delivery A/B experiment for **Zippto's Night Owl service (00:00–04:00 IST)** across four Indian metro cities (**Bengaluru, Mumbai, Gurugram, and Hyderabad**) over a 16-week period.

🔗 **Live Interactive Dashboard:** [Launch Streamlit App](https://zippto-night-owl-dashboard-mitanshu.streamlit.app/) *(Update with your deployed Streamlit Cloud URL)*

---

## 📌 Executive Summary & Key Findings

After auditing and cleaning **340,249 raw records** into **316,981 verified delivered orders**, our analysis uncovered strong customer adoption alongside a critical fixed-cost utilization gap:

* **Strong Late-Night Demand & SLA Execution:** Post-launch, Night Owl captured **16.89% of all orders** with an **80.31% on-time delivery rate** (outperforming daytime SLA of 66.58%) and an **85.72% customer repeat rate**.
* **Unit Economics Reality Check:** While daytime orders earned **+₹94.88/order**, Night Owl lost **-₹24.36/order** due to lower night basket sizes (**₹475.08** vs. **₹575.30** daytime), higher midnight rider payouts (**₹58/order**), and **₹2,300/night** fixed dark-store overhead (**₹20,60,800** across 16 night-enabled stores over 56 nights).
* **Sharp City-Level Divide:** **Bengaluru** operated near break-even (**-₹4.69/order** across 10,070 night orders), whereas low store utilization in **Hyderabad (-₹54.67/order)** and **Gurugram (-₹53.49/order)** drove disproportionate fixed-cost burn.
* **Free-Delivery A/B Experiment & Novelty Decay:** Across Weeks 9–16, `free_delivery` increased night orders per assigned user by **+14.85%** (`0.7467` vs. `0.6501`, Welch's *t*-test *p* = `1.66e-10`). However, weekly tracking revealed classic **novelty decay**: lift surged to **+36.57% in Week 9**, tapered to **10%–14% in Weeks 11–14**, and fell to **-0.03% by Week 16**.
* **Strategic Recommendation:** Consolidate under-utilized Tier-2 dark stores in Hyderabad and Gurugram, maintain Bengaluru's footprint, and replace unconditional free delivery with a **₹549 Minimum Order Value (MOV)** gate.

---

## 📊 Summary of Core Business Metrics (Q1–Q12)

| # | Metric / Business Question | Verified Output (Python & MySQL) |
| :--- | :--- | :--- |
| **Q1** | Delivered orders after cleaning (all 16 weeks) | **316,981 orders** |
| **Q2** | Post-launch Net GMV by city (Ranked) | 1. **Bengaluru:** ₹3,21,23,771.74<br>2. **Mumbai:** ₹2,91,64,027.49<br>3. **Gurugram:** ₹1,70,17,372.66<br>4. **Hyderabad:** ₹1,68,15,852.52 |
| **Q3** | Night share of post-launch orders (%) | **16.89%** |
| **Q4** | Average Order Value (GMV) since launch | **Night:** ₹475.08 \| **Day:** ₹575.30 |
| **Q5** | On-time delivery % since launch | **Night:** 80.31% \| **Day:** 66.58% |
| **Q6** | Contribution margin per order (incl. fixed store cost) | **Night:** -₹24.36/order \| **Day:** +₹94.88/order |
| **Q7** | City with most negative night CM per order | **Hyderabad** (-₹54.67/order) |
| **Q8** | Night customer repeat rate (≥ 2 night orders) | **85.72%** |
| **Q9** | Refund rate (% of GMV) since launch | **Night:** 2.72% \| **Day:** 1.81% |
| **Q10** | Duplicate order rows removed during cleaning | **3,702 rows** |
| **Q11** | Raw rows stamped in UTC (`legacy_pos`) | **102,224 rows** |
| **Q12** | Experiment night orders/user & % lift | **Free Delivery:** 0.7467 \| **Control:** 0.6501 (**+14.85% lift**) |

---

## 🗂️ Repository Structure

```text
├── README.md                          # Project documentation, findings, and setup guide
├── app.py                             # Live two-tab Streamlit dashboard (Executive Overview & Experiment Readout)
├── requirements.txt                   # Python dependencies for Streamlit Community Cloud
├── fact_orders.csv                    # Cleaned 316,981-row fact table with unit economics & launch flags
├── dim_stores.csv                     # Store dimension table with night_enabled flags
├── dim_experiment.csv                 # Experiment assignment table across treatment & control arms
│
├── data/
│   └── raw/                           # Original raw source files (orders, stores, customers, riders, cost sheets)
│
├── notebooks/
│   └── Zippto_Night_Owl_Analysis.ipynb  # Reproducible Python pipeline (M1 Data Audit, M2–M4 Modeling & Stats)
│
├── sql/
│   └── zippto_night_owl_queries.sql   # MySQL 8.0+ analytical views and Q1–Q12 verification queries
│
├── powerbi/
│   ├── Zippto_Night_Owl_Dashboard.pbix  # Star Schema Power BI Desktop report with custom DAX measures
│   ├── page1_executive_overview.png   # Power BI Page 1 preview
│   └── page2_experiment_readout.png   # Power BI Page 2 preview
│
└── report/
    └── Zippto_Night_Owl_Report.pdf    # Final report (Data Quality Log, Q1–Q12, 1-Page CFO Memo & AI Judgment)
```

---

## 🛠️ Tech Stack & Methodology

* **Data Wrangling & Statistical Testing (`Python`):** `pandas`, `numpy`, `scipy` (Welch's two-sample *t*-test, 95% confidence intervals, weekly novelty cohort tracking).
* **Relational Querying (`MySQL 8.0+`):** CTEs, window functions, `REGEXP_REPLACE` for `-R` refund linkage, and cross-tool metric parity verification.
* **Business Intelligence (`Power BI` & `Streamlit`):** Star Schema data modeling (`fact_orders`, `dim_stores`, `dim_experiment`, `Dim_City`), DAX measures (`USERELATIONSHIP`, `TREATAS`, dynamic zero-order night-store overhead), and interactive Plotly/Streamlit web deployment.

---

## 🚀 Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/YOUR-USERNAME/YOUR-REPO-NAME.git
   cd YOUR-REPO-NAME
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Launch the interactive dashboard:**
   ```bash
   streamlit run app.py
   ```
