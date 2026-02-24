# 📊 THP Cash Flow In/Out & Liquidity Data Analysis (2020-2021)

A comprehensive **Cash Flow & Liquidity Analysis** tool built with Python, analyzing DayBook transaction data from **November 2020 to August 2021**.

---

## 🔍 Overview

This project processes raw DayBook Excel data and generates:
- **Detailed textual reports** covering monthly cash flows, voucher type breakdowns, liquidity ratios, and key insights
- **8 interactive charts** visualizing cash flow trends, compositions, and comparisons
- **Exported CSV summaries** for further analysis

---

## 📈 Charts Generated

| # | Chart | Description |
|---|-------|-------------|
| 1 | Monthly Inflow vs Outflow | Side-by-side bar chart comparing monthly cash inflows and outflows |
| 2 | Net Cash Flow & Cumulative Position | Combined bar + line chart showing net flow and cumulative cash position |
| 3 | Cash Flow Composition | Stacked bar chart by voucher type (Bank, Bank Receipt, Cash) with % ratios |
| 4 | Liquidity Ratio Trend | Inflow-to-Outflow ratio trend with surplus/deficit zones |
| 5 | Category Distribution | Donut charts for top outflow & inflow categories |
| 6 | Transaction Heatmap | Day-of-week × Month heatmap of transaction amounts |
| 7 | Daily Cash Position Timeline | Daily cumulative cash position with large transaction markers |
| 8 | Monthly Comparison Dashboard | 4-panel dashboard: transaction counts, avg size, voucher types, YoY comparison |

---

## 📂 Project Structure

```
├── cashflow_analysis.py              # Main analysis script
├── dayBook_01Jan20To31Dec20.xlsx     # 2020 DayBook data
├── dayBook_01Jan21To31Dec21.xlsx     # 2021 DayBook data
├── chart1_monthly_inflow_outflow.png # Generated chart images
├── chart2_net_cashflow_cumulative.png
├── chart3_cashflow_composition.png
├── chart4_liquidity_ratio.png
├── chart5_category_distribution.png
├── chart6_transaction_heatmap.png
├── chart7_daily_timeline.png
├── chart8_comparison_dashboard.png
├── monthly_cashflow_summary.csv      # Exported monthly summary
├── cleaned_transactions.csv          # Exported cleaned transactions
├── analysis_report.txt               # Text-based analysis report
├── requirements.txt                  # Python dependencies
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/shrabbi002/THP-THP-Cash-Flow-In-Out-Liquidity-Analysis-2020-2021-.git
cd THP-THP-Cash-Flow-In-Out-Liquidity-Analysis-2020-2021-

# Install dependencies
pip install -r requirements.txt
```

### Run the Analysis

```bash
python cashflow_analysis.py
```

The script will:
1. Load and clean the DayBook Excel files
2. Print detailed analysis reports to the console
3. Display 8 interactive charts (close each window to proceed to the next)
4. Export summary data to CSV files

---

## 📊 Key Findings

- **Overall Cash Flow**: Positive net cash flow with an Inflow/Outflow ratio of **1.53x**
- **Cash Flow Health**: ✅ HEALTHY — 9 out of 10 months show positive net cash flow
- **Revenue Growth**: Monthly average inflow increased by **+95.2%** from 2020 to 2021
- **Best Month**: June 2021 (Net: ₿1,013,023.21)
- **Cash Coverage Ratio**: 1.86x (2020) → 1.50x (2021)

---

## 🛠 Technologies Used

- **Python 3** — Core programming language
- **Pandas** — Data manipulation and analysis
- **Matplotlib** — Chart generation and visualization
- **Seaborn** — Statistical data visualization
- **NumPy** — Numerical computations
- **OpenPyXL** — Excel file reading

---

## 📜 License

This project is for educational and analytical purposes.
