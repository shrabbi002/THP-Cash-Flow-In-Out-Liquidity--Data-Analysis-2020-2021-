"""
============================================================
  CASH FLOW & LIQUIDITY ANALYSIS
  DayBook Data: 2020 (Nov-Dec) & 2021 (Jan-Aug)
============================================================
  Generates comprehensive cash flow analysis with:
  - Monthly inflow/outflow summaries
  - Net cash flow trends
  - Cumulative cash position (liquidity)
  - Voucher type breakdown
  - Year-over-year comparison
  - Liquidity ratios and burn rate
  - Top expense & revenue categories
============================================================
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from matplotlib.ticker import FuncFormatter
import warnings
warnings.filterwarnings('ignore')

# ─── Configuration ───────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({
    'figure.figsize': (14, 7),
    'font.size': 11,
    'axes.titlesize': 14,
    'axes.labelsize': 12,
    'figure.dpi': 120,
    'savefig.dpi': 150,
})

COLORS = {
    'inflow': '#2ecc71',
    'outflow': '#e74c3c',
    'net': '#3498db',
    'cumulative': '#9b59b6',
    'cash': '#e67e22',
    'bank': '#e74c3c',
    'bank_receipt': '#2ecc71',
    'bar1': '#3498db',
    'bar2': '#e74c3c',
}


# ─── Data Loading & Cleaning ────────────────────────────────
def load_daybook(filepath, year_label):
    """Load and clean daybook Excel file."""
    df = pd.read_excel(filepath, header=None, skiprows=4)
    df.columns = [
        'blank', 'SL', 'Date', 'blank2', 'VoucherNo',
        'blank3', 'blank4', 'VoucherType', 'Particulars',
        'blank5', 'blank6', 'blank7', 'TotalAmount'
    ]
    # Keep only data rows
    df = df[df['SL'].notna()].copy()
    df = df[~df['SL'].astype(str).str.contains('SL', case=False, na=False)]

    # Select relevant columns
    df = df[['SL', 'Date', 'VoucherNo', 'VoucherType', 'Particulars', 'TotalAmount']].copy()

    # Clean data types
    df['VoucherType'] = df['VoucherType'].astype(str).str.strip().str.upper()
    df['TotalAmount'] = pd.to_numeric(df['TotalAmount'], errors='coerce').fillna(0)
    df['Date'] = pd.to_datetime(df['Date'], format='%d-%b-%y', errors='coerce')
    df['Particulars'] = df['Particulars'].fillna('Unspecified')
    df['Year'] = year_label

    # Drop rows with invalid dates
    df = df.dropna(subset=['Date'])

    # Classify cash flow direction
    df['FlowType'] = df['VoucherType'].apply(
        lambda x: 'Inflow' if 'RECEIPT' in x else 'Outflow'
    )

    # Add time dimensions
    df['Month'] = df['Date'].dt.to_period('M')
    df['MonthName'] = df['Date'].dt.strftime('%b-%Y')
    df['Week'] = df['Date'].dt.to_period('W')
    df['DayOfWeek'] = df['Date'].dt.day_name()

    return df


print("Loading data...")
df_2020 = load_daybook('dayBook_01Jan20To31Dec20.xlsx', '2020')
df_2021 = load_daybook('dayBook_01Jan21To31Dec21.xlsx', '2021')
df_all = pd.concat([df_2020, df_2021], ignore_index=True)

print(f"  2020: {len(df_2020)} transactions loaded")
print(f"  2021: {len(df_2021)} transactions loaded")
print(f"  Combined: {len(df_all)} transactions\n")


# ─── Helper Functions ────────────────────────────────────────
def format_amount(x, _=None):
    """Format large numbers with K/M suffix."""
    if abs(x) >= 1_000_000:
        return f'{x/1_000_000:.1f}M'
    elif abs(x) >= 1_000:
        return f'{x/1_000:.0f}K'
    return f'{x:.0f}'


def print_separator(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


# ─── 1. OVERALL CASH FLOW SUMMARY ───────────────────────────
print_separator("1. OVERALL CASH FLOW SUMMARY")

for year_label, df_year in [('2020', df_2020), ('2021', df_2021)]:
    inflow = df_year[df_year['FlowType'] == 'Inflow']['TotalAmount'].sum()
    outflow = df_year[df_year['FlowType'] == 'Outflow']['TotalAmount'].sum()
    net = inflow - outflow
    n_months = df_year['Month'].nunique()
    avg_monthly_net = net / max(n_months, 1)

    print(f"\n  📅 Year {year_label} ({df_year['Date'].min().strftime('%b %d')} - {df_year['Date'].max().strftime('%b %d')})")
    print(f"     Total Inflows:     {inflow:>15,.2f}")
    print(f"     Total Outflows:    {outflow:>15,.2f}")
    print(f"     Net Cash Flow:     {net:>15,.2f}  {'✅' if net > 0 else '⚠️'}")
    print(f"     Active Months:     {n_months}")
    print(f"     Avg Monthly Net:   {avg_monthly_net:>15,.2f}")
    print(f"     Transactions:      {len(df_year)}")


# ─── 2. MONTHLY CASH FLOW BREAKDOWN ─────────────────────────
print_separator("2. MONTHLY CASH FLOW BREAKDOWN")

monthly = df_all.groupby(['Month', 'FlowType'])['TotalAmount'].sum().unstack(fill_value=0)
if 'Inflow' not in monthly.columns:
    monthly['Inflow'] = 0
if 'Outflow' not in monthly.columns:
    monthly['Outflow'] = 0

monthly['Net'] = monthly['Inflow'] - monthly['Outflow']
monthly['Cumulative'] = monthly['Net'].cumsum()
monthly['Inflow_Outflow_Ratio'] = (monthly['Inflow'] / monthly['Outflow'].replace(0, np.nan)).round(2)

print(f"\n{'Month':<12} {'Inflow':>14} {'Outflow':>14} {'Net':>14} {'Cumulative':>14} {'I/O Ratio':>10}")
print("-" * 80)
for month, row in monthly.iterrows():
    status = "✅" if row['Net'] > 0 else "⚠️"
    ratio = f"{row['Inflow_Outflow_Ratio']:.2f}" if pd.notna(row['Inflow_Outflow_Ratio']) else "N/A"
    print(f"{str(month):<12} {row['Inflow']:>14,.2f} {row['Outflow']:>14,.2f} {row['Net']:>14,.2f} {row['Cumulative']:>14,.2f} {ratio:>8} {status}")


# ─── 3. VOUCHER TYPE ANALYSIS ───────────────────────────────
print_separator("3. VOUCHER TYPE ANALYSIS")

vtype_summary = df_all.groupby(['Year', 'VoucherType']).agg(
    Count=('TotalAmount', 'count'),
    Total=('TotalAmount', 'sum'),
    Avg=('TotalAmount', 'mean'),
    Max=('TotalAmount', 'max')
).round(2)

print(vtype_summary.to_string())


# ─── 4. TOP EXPENSES & REVENUE SOURCES ──────────────────────
print_separator("4. TOP EXPENSES (Outflows)")

outflows = df_all[df_all['FlowType'] == 'Outflow'].copy()
top_expenses = outflows.groupby('Particulars')['TotalAmount'].agg(['sum', 'count']).sort_values('sum', ascending=False).head(15)
top_expenses.columns = ['Total Amount', 'Frequency']

print(f"\n{'Particulars':<45} {'Total Amount':>14} {'Freq':>6}")
print("-" * 67)
for part, row in top_expenses.iterrows():
    name = (str(part)[:42] + '...') if len(str(part)) > 42 else str(part)
    print(f"{name:<45} {row['Total Amount']:>14,.2f} {int(row['Frequency']):>6}")


print_separator("5. TOP REVENUE SOURCES (Inflows)")

inflows = df_all[df_all['FlowType'] == 'Inflow'].copy()
top_inflows = inflows.groupby('Particulars')['TotalAmount'].agg(['sum', 'count']).sort_values('sum', ascending=False).head(15)
top_inflows.columns = ['Total Amount', 'Frequency']

print(f"\n{'Particulars':<45} {'Total Amount':>14} {'Freq':>6}")
print("-" * 67)
for part, row in top_inflows.iterrows():
    name = (str(part)[:42] + '...') if len(str(part)) > 42 else str(part)
    print(f"{name:<45} {row['Total Amount']:>14,.2f} {int(row['Frequency']):>6}")


# ─── 5. LIQUIDITY METRICS ───────────────────────────────────
print_separator("6. LIQUIDITY & BURN RATE ANALYSIS")

for year_label, df_year in [('2020', df_2020), ('2021', df_2021)]:
    inflow_total = df_year[df_year['FlowType'] == 'Inflow']['TotalAmount'].sum()
    outflow_total = df_year[df_year['FlowType'] == 'Outflow']['TotalAmount'].sum()
    n_months = df_year['Month'].nunique()

    monthly_burn = outflow_total / max(n_months, 1)
    monthly_revenue = inflow_total / max(n_months, 1)
    coverage_ratio = inflow_total / outflow_total if outflow_total > 0 else float('inf')
    operating_margin = ((inflow_total - outflow_total) / inflow_total * 100) if inflow_total > 0 else 0

    # Runway estimation (months of cash remaining if no inflow)
    net_cash = inflow_total - outflow_total
    if monthly_burn > 0 and net_cash > 0:
        runway = net_cash / monthly_burn
    else:
        runway = 0

    print(f"\n  📅 Year {year_label}")
    print(f"     Monthly Avg Revenue:     {monthly_revenue:>14,.2f}")
    print(f"     Monthly Avg Burn Rate:   {monthly_burn:>14,.2f}")
    print(f"     Cash Coverage Ratio:     {coverage_ratio:>14.2f}x")
    print(f"     Operating Cash Margin:   {operating_margin:>13.1f}%")
    print(f"     Cash Runway (months):    {runway:>14.1f}")


# ─── 6. WEEKLY TRANSACTION PATTERNS ─────────────────────────
print_separator("7. TRANSACTION FREQUENCY BY DAY OF WEEK")

dow_stats = df_all.groupby('DayOfWeek').agg(
    Count=('TotalAmount', 'count'),
    AvgAmount=('TotalAmount', 'mean'),
    TotalAmount=('TotalAmount', 'sum')
).round(2)

days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
dow_stats = dow_stats.reindex([d for d in days_order if d in dow_stats.index])

print(f"\n{'Day':<12} {'Count':>8} {'Avg Amount':>14} {'Total':>14}")
print("-" * 50)
for day, row in dow_stats.iterrows():
    print(f"{day:<12} {int(row['Count']):>8} {row['AvgAmount']:>14,.2f} {row['TotalAmount']:>14,.2f}")


# ═══════════════════════════════════════════════════════════════
# CHART GENERATION
# ═══════════════════════════════════════════════════════════════
print_separator("DISPLAYING CHARTS (close each window to see the next)...")

# ─── CHART 1: Monthly Inflow vs Outflow (Bar Chart) ─────────
fig, ax = plt.subplots(figsize=(15, 7))

months_str = [str(m) for m in monthly.index]
x = np.arange(len(months_str))
width = 0.35

bars1 = ax.bar(x - width/2, monthly['Inflow'], width, label='Inflows',
               color=COLORS['inflow'], alpha=0.85, edgecolor='white', linewidth=0.5)
bars2 = ax.bar(x + width/2, monthly['Outflow'], width, label='Outflows',
               color=COLORS['outflow'], alpha=0.85, edgecolor='white', linewidth=0.5)

# Add value labels on bars
for bar in bars1:
    height = bar.get_height()
    if height > 0:
        ax.text(bar.get_x() + bar.get_width()/2., height,
                format_amount(height), ha='center', va='bottom', fontsize=8, fontweight='bold')
for bar in bars2:
    height = bar.get_height()
    if height > 0:
        ax.text(bar.get_x() + bar.get_width()/2., height,
                format_amount(height), ha='center', va='bottom', fontsize=8, fontweight='bold')

ax.set_xlabel('Month')
ax.set_ylabel('Amount')
ax.set_title('📊 Monthly Cash Inflows vs Outflows (2020-2021)', fontsize=16, fontweight='bold', pad=15)
ax.set_xticks(x)
ax.set_xticklabels(months_str, rotation=45, ha='right')
ax.legend(loc='upper left', framealpha=0.9)
ax.yaxis.set_major_formatter(FuncFormatter(format_amount))
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
print("\n  📊 CHART 1: Monthly Cash Inflows vs Outflows")
print("  → Close the chart window to continue...\n")
plt.show()


# ─── CHART 2: Net Cash Flow Trend ───────────────────────────
fig, ax1 = plt.subplots(figsize=(15, 7))

# Net cash flow bars
colors_net = [COLORS['inflow'] if v >= 0 else COLORS['outflow'] for v in monthly['Net']]
bars = ax1.bar(months_str, monthly['Net'], color=colors_net, alpha=0.7, edgecolor='white', linewidth=0.5)

# Cumulative line on secondary axis
ax2 = ax1.twinx()
ax2.plot(months_str, monthly['Cumulative'], color=COLORS['cumulative'],
         marker='o', linewidth=2.5, markersize=8, label='Cumulative Cash Position', zorder=5)
ax2.fill_between(months_str, monthly['Cumulative'], alpha=0.1, color=COLORS['cumulative'])

# Labels
for bar, val in zip(bars, monthly['Net']):
    height = bar.get_height()
    va = 'bottom' if height >= 0 else 'top'
    ax1.text(bar.get_x() + bar.get_width()/2., height,
             format_amount(val), ha='center', va=va, fontsize=8, fontweight='bold')

ax1.set_xlabel('Month')
ax1.set_ylabel('Net Cash Flow', color=COLORS['net'])
ax2.set_ylabel('Cumulative Cash Position', color=COLORS['cumulative'])
ax1.set_title('📈 Net Cash Flow & Cumulative Position (2020-2021)', fontsize=16, fontweight='bold', pad=15)
ax1.tick_params(axis='x', rotation=45)
ax1.yaxis.set_major_formatter(FuncFormatter(format_amount))
ax2.yaxis.set_major_formatter(FuncFormatter(format_amount))

# Combined legend
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=COLORS['inflow'], label='Positive Net Flow'),
                   Patch(facecolor=COLORS['outflow'], label='Negative Net Flow'),
                   *[plt.Line2D([0], [0], color=COLORS['cumulative'], marker='o', label='Cumulative Position')]]
ax1.legend(handles=legend_elements, loc='upper left', framealpha=0.9)

ax1.grid(axis='y', alpha=0.3)
plt.tight_layout()
print("\n  📊 CHART 2: Net Cash Flow & Cumulative Position")
print("  → Close the chart window to continue...\n")
plt.show()


# ─── CHART 3: Cash Flow Composition (Stacked Area) ──────────
fig, ax = plt.subplots(figsize=(15, 7))

# Monthly data by voucher type
monthly_vtype = df_all.groupby(['Month', 'VoucherType'])['TotalAmount'].sum().unstack(fill_value=0)
# Remove any non-data voucher types
if 'VOUCHER TYPE' in monthly_vtype.columns:
    monthly_vtype = monthly_vtype.drop(columns=['VOUCHER TYPE'])

vtype_colors = {
    'BANK RECEIPT': COLORS['bank_receipt'],
    'CASH': COLORS['cash'],
    'BANK': COLORS['bank']
}

months_str_vtype = [str(m) for m in monthly_vtype.index]
bottom = np.zeros(len(monthly_vtype))

# Calculate monthly totals for percentage computation
monthly_totals = monthly_vtype.sum(axis=1).values

for vtype in monthly_vtype.columns:
    color = vtype_colors.get(vtype, '#95a5a6')
    values = monthly_vtype[vtype].values
    bars = ax.bar(months_str_vtype, values, bottom=bottom,
           label=vtype, color=color, alpha=0.85, edgecolor='white', linewidth=0.5)

    # Add percentage labels inside each segment
    for i, (bar, val, total) in enumerate(zip(bars, values, monthly_totals)):
        if total > 0 and val > 0:
            pct = val / total * 100
            # Only show label if segment is large enough to fit text
            if pct >= 5:
                y_pos = bottom[i] + val / 2
                ax.text(bar.get_x() + bar.get_width() / 2, y_pos,
                        f'{pct:.0f}%', ha='center', va='center',
                        fontsize=8, fontweight='bold', color='white')

    bottom += values

ax.set_xlabel('Month')
ax.set_ylabel('Amount')
ax.set_title('🏦 Cash Flow Composition by Voucher Type (2020-2021)', fontsize=16, fontweight='bold', pad=15)
ax.tick_params(axis='x', rotation=45)
ax.yaxis.set_major_formatter(FuncFormatter(format_amount))
ax.legend(loc='upper left', framealpha=0.9)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
print("\n  📊 CHART 3: Cash Flow Composition by Voucher Type")
print("  → Close the chart window to continue...\n")
plt.show()


# ─── CHART 4: Inflow/Outflow Ratio Trend ────────────────────
fig, ax = plt.subplots(figsize=(15, 6))

valid_ratio = monthly['Inflow_Outflow_Ratio'].dropna()
months_ratio = [str(m) for m in valid_ratio.index]

ax.plot(months_ratio, valid_ratio, color=COLORS['net'], marker='D',
        linewidth=2.5, markersize=10, markerfacecolor='white',
        markeredgecolor=COLORS['net'], markeredgewidth=2)
ax.axhline(y=1.0, color='red', linestyle='--', linewidth=1.5, alpha=0.7, label='Break-even (1.0x)')
ax.fill_between(months_ratio, valid_ratio, 1.0,
                where=(valid_ratio >= 1.0), interpolate=True,
                alpha=0.15, color=COLORS['inflow'], label='Surplus Zone')
ax.fill_between(months_ratio, valid_ratio, 1.0,
                where=(valid_ratio < 1.0), interpolate=True,
                alpha=0.15, color=COLORS['outflow'], label='Deficit Zone')

for i, (m, v) in enumerate(zip(months_ratio, valid_ratio)):
    ax.annotate(f'{v:.2f}x', (m, v), textcoords="offset points",
                xytext=(0, 12), ha='center', fontsize=9, fontweight='bold')

ax.set_xlabel('Month')
ax.set_ylabel('Inflow / Outflow Ratio')
ax.set_title('⚖️ Liquidity Ratio Trend: Inflow-to-Outflow (2020-2021)', fontsize=16, fontweight='bold', pad=15)
ax.tick_params(axis='x', rotation=45)
ax.legend(loc='best', framealpha=0.9)
ax.grid(axis='both', alpha=0.3)
plt.tight_layout()
print("\n  📊 CHART 4: Liquidity Ratio Trend (Inflow-to-Outflow)")
print("  → Close the chart window to continue...\n")
plt.show()


# ─── CHART 5: Top 10 Expenses & Revenue Pie Charts ──────────
fig, axes = plt.subplots(1, 2, figsize=(18, 8))

# Top Expenses
top_exp = outflows.groupby('Particulars')['TotalAmount'].sum().sort_values(ascending=False).head(8)
other_exp = outflows.groupby('Particulars')['TotalAmount'].sum().sort_values(ascending=False).iloc[8:].sum()
if other_exp > 0:
    top_exp['Others'] = other_exp
exp_colors = sns.color_palette("Reds_r", len(top_exp))
wedges1, texts1, autotexts1 = axes[0].pie(
    top_exp, labels=None, autopct='%1.1f%%', colors=exp_colors,
    startangle=90, pctdistance=0.85, wedgeprops=dict(width=0.4, edgecolor='white'))
axes[0].set_title('💸 Top Outflow Categories', fontsize=14, fontweight='bold', pad=15)
labels_exp = [f'{n[:25]}...' if len(n) > 25 else n for n in top_exp.index]
axes[0].legend(labels_exp, loc='center left', bbox_to_anchor=(-0.3, 0.5), fontsize=8)

# Top Inflows
top_inf = inflows.groupby('Particulars')['TotalAmount'].sum().sort_values(ascending=False).head(8)
other_inf = inflows.groupby('Particulars')['TotalAmount'].sum().sort_values(ascending=False).iloc[8:].sum()
if other_inf > 0:
    top_inf['Others'] = other_inf
inf_colors = sns.color_palette("Greens_r", len(top_inf))
wedges2, texts2, autotexts2 = axes[1].pie(
    top_inf, labels=None, autopct='%1.1f%%', colors=inf_colors,
    startangle=90, pctdistance=0.85, wedgeprops=dict(width=0.4, edgecolor='white'))
axes[1].set_title('💰 Top Inflow Categories', fontsize=14, fontweight='bold', pad=15)
labels_inf = [f'{n[:25]}...' if len(n) > 25 else n for n in top_inf.index]
axes[1].legend(labels_inf, loc='center left', bbox_to_anchor=(-0.3, 0.5), fontsize=8)

plt.suptitle('Cash Flow Category Distribution', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
print("\n  📊 CHART 5: Category Distribution (Outflows & Inflows)")
print("  → Close the chart window to continue...\n")
plt.show()


# ─── CHART 6: Transaction Heatmap by Day of Week & Month ────
fig, ax = plt.subplots(figsize=(14, 6))

df_all['MonthNum'] = df_all['Date'].dt.month
df_all['DayNum'] = df_all['Date'].dt.dayofweek

heatmap_data = df_all.groupby(['DayNum', 'MonthNum'])['TotalAmount'].sum().unstack(fill_value=0)
day_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

# Reindex to ensure all days/months represented
heatmap_data = heatmap_data.reindex(range(7), fill_value=0)
heatmap_data.index = [day_names[i] for i in heatmap_data.index]
existing_months = heatmap_data.columns
heatmap_data.columns = [month_names[m-1] for m in existing_months]

sns.heatmap(heatmap_data, annot=True, fmt=',.0f', cmap='YlOrRd',
            linewidths=1, linecolor='white', ax=ax, cbar_kws={'label': 'Total Amount'})
ax.set_title('📅 Transaction Amount Heatmap: Day of Week × Month', fontsize=16, fontweight='bold', pad=15)
ax.set_ylabel('Day of Week')
ax.set_xlabel('Month')
plt.tight_layout()
print("\n  📊 CHART 6: Transaction Amount Heatmap (Day × Month)")
print("  → Close the chart window to continue...\n")
plt.show()


# ─── CHART 7: Daily Cash Flow Timeline ──────────────────────
fig, ax = plt.subplots(figsize=(16, 6))

daily = df_all.groupby(['Date', 'FlowType'])['TotalAmount'].sum().unstack(fill_value=0)
if 'Inflow' not in daily.columns:
    daily['Inflow'] = 0
if 'Outflow' not in daily.columns:
    daily['Outflow'] = 0

daily['Net'] = daily['Inflow'] - daily['Outflow']
daily['Cumulative'] = daily['Net'].cumsum()

ax.fill_between(daily.index, daily['Cumulative'], alpha=0.3, color=COLORS['cumulative'])
ax.plot(daily.index, daily['Cumulative'], color=COLORS['cumulative'], linewidth=2, label='Cumulative Cash Position')

# Scatter for large transactions
large_inflows = daily[daily['Inflow'] > daily['Inflow'].quantile(0.9)]
large_outflows = daily[daily['Outflow'] > daily['Outflow'].quantile(0.9)]

ax2 = ax.twinx()
ax2.scatter(large_inflows.index, large_inflows['Inflow'], color=COLORS['inflow'],
            s=80, alpha=0.7, marker='^', label='Large Inflows', zorder=5)
ax2.scatter(large_outflows.index, large_outflows['Outflow'], color=COLORS['outflow'],
            s=80, alpha=0.7, marker='v', label='Large Outflows', zorder=5)

ax.set_xlabel('Date')
ax.set_ylabel('Cumulative Cash Position', color=COLORS['cumulative'])
ax2.set_ylabel('Transaction Amount')
ax.set_title('📈 Daily Cash Position Timeline with Large Transactions', fontsize=16, fontweight='bold', pad=15)

ax.yaxis.set_major_formatter(FuncFormatter(format_amount))
ax2.yaxis.set_major_formatter(FuncFormatter(format_amount))

# Combined legend
from matplotlib.lines import Line2D
legend_elements = [
    Line2D([0], [0], color=COLORS['cumulative'], linewidth=2, label='Cumulative Position'),
    Line2D([0], [0], marker='^', color='w', markerfacecolor=COLORS['inflow'], markersize=10, label='Large Inflows'),
    Line2D([0], [0], marker='v', color='w', markerfacecolor=COLORS['outflow'], markersize=10, label='Large Outflows'),
]
ax.legend(handles=legend_elements, loc='upper left', framealpha=0.9)

ax.grid(axis='both', alpha=0.3)
plt.tight_layout()
print("\n  📊 CHART 7: Daily Cash Position Timeline")
print("  → Close the chart window to continue...\n")
plt.show()


# ─── CHART 8: Monthly Comparison Dashboard ──────────────────
fig = plt.figure(figsize=(20, 16))
gs = fig.add_gridspec(2, 2, hspace=0.55, wspace=0.30)
axes = gs.subplots()

# 8a: Monthly transaction count — use short month labels horizontally
monthly_count = df_all.groupby('Month').size()
month_labels_8a = [str(m)[-5:] for m in monthly_count.index]  # e.g. "20-11"
axes[0, 0].bar(range(len(monthly_count)), monthly_count.values,
               color=COLORS['bar1'], alpha=0.85, edgecolor='white')
axes[0, 0].set_title('Transaction Count by Month', fontweight='bold', fontsize=13, pad=12)
axes[0, 0].set_xticks(range(len(monthly_count)))
axes[0, 0].set_xticklabels(month_labels_8a, rotation=0, ha='center', fontsize=7)
axes[0, 0].set_ylim(0, monthly_count.max() * 1.20)
total_txn = monthly_count.sum()
for i, v in enumerate(monthly_count.values):
    pct = v / total_txn * 100
    axes[0, 0].text(i, v + 1, f'{v} ({pct:.0f}%)', ha='center', fontweight='bold', fontsize=6)

# 8b: Average transaction size — horizontal labels
monthly_avg = df_all.groupby('Month')['TotalAmount'].mean()
month_labels_8b = [str(m)[-5:] for m in monthly_avg.index]
axes[0, 1].plot(range(len(monthly_avg)), monthly_avg.values,
                color=COLORS['net'], marker='s', linewidth=2, markersize=7)
axes[0, 1].set_title('Average Transaction Size by Month', fontweight='bold', fontsize=13, pad=12)
axes[0, 1].set_xticks(range(len(monthly_avg)))
axes[0, 1].set_xticklabels(month_labels_8b, rotation=0, ha='center', fontsize=7)
axes[0, 1].yaxis.set_major_formatter(FuncFormatter(format_amount))
axes[0, 1].grid(axis='y', alpha=0.3)

# 8c: Voucher type distribution — % inside bars only (no amount text on small bars)
vtype_year = df_all.groupby(['Year', 'VoucherType'])['TotalAmount'].sum().unstack(fill_value=0)
if 'VOUCHER TYPE' in vtype_year.columns:
    vtype_year = vtype_year.drop(columns=['VOUCHER TYPE'])
vtype_year.plot(kind='bar', ax=axes[1, 0],
                color=[vtype_colors.get(c, '#95a5a6') for c in vtype_year.columns],
                alpha=0.85, edgecolor='white', width=0.7)
axes[1, 0].set_title('Voucher Type Comparison: 2020 vs 2021', fontweight='bold', fontsize=13, pad=12)
axes[1, 0].tick_params(axis='x', rotation=0)
axes[1, 0].yaxis.set_major_formatter(FuncFormatter(format_amount))
axes[1, 0].legend(fontsize=8, loc='upper left')
vtype_year_totals = vtype_year.sum(axis=1)
max_h_8c = max(bar.get_height() for container in axes[1, 0].containers for bar in container)
axes[1, 0].set_ylim(0, max_h_8c * 1.12)
for idx, container in enumerate(axes[1, 0].containers):
    for bar_idx, bar in enumerate(container):
        h = bar.get_height()
        if h > 0:
            year_total = vtype_year_totals.iloc[bar_idx]
            pct = h / year_total * 100 if year_total > 0 else 0
            # Only show % inside tall bars; show amount+% above short bars
            if h > max_h_8c * 0.12:
                axes[1, 0].text(bar.get_x() + bar.get_width() / 2, h * 0.5,
                                f'{format_amount(h)}\n{pct:.0f}%', ha='center', va='center',
                                fontsize=5.5, fontweight='bold', color='white',
                                linespacing=1.3)
            else:
                axes[1, 0].text(bar.get_x() + bar.get_width() / 2, h + max_h_8c * 0.015,
                                f'{format_amount(h)} ({pct:.0f}%)', ha='center', va='bottom',
                                fontsize=5.5, fontweight='bold', color='#444')

# 8d: Inflow vs Outflow by year — labels inside bars
yearly_flow = df_all.groupby(['Year', 'FlowType'])['TotalAmount'].sum().unstack(fill_value=0)
x_pos = np.arange(len(yearly_flow))
width = 0.30
axes[1, 1].bar(x_pos - width/2, yearly_flow['Inflow'], width,
               label='Inflows', color=COLORS['inflow'], alpha=0.85, edgecolor='white')
axes[1, 1].bar(x_pos + width/2, yearly_flow['Outflow'], width,
               label='Outflows', color=COLORS['outflow'], alpha=0.85, edgecolor='white')
axes[1, 1].set_title('Year-over-Year: Inflow vs Outflow', fontweight='bold', fontsize=13, pad=12)
axes[1, 1].set_xticks(x_pos)
axes[1, 1].set_xticklabels(yearly_flow.index, fontsize=10)
axes[1, 1].yaxis.set_major_formatter(FuncFormatter(format_amount))
axes[1, 1].legend(fontsize=9)
max_val_8d = max(yearly_flow['Inflow'].max(), yearly_flow['Outflow'].max())
axes[1, 1].set_ylim(0, max_val_8d * 1.10)

# Place labels inside bars for 8d
for i, (inf, outf) in enumerate(zip(yearly_flow['Inflow'], yearly_flow['Outflow'])):
    year_total = inf + outf
    inf_pct = inf / year_total * 100 if year_total > 0 else 0
    outf_pct = outf / year_total * 100 if year_total > 0 else 0
    axes[1, 1].text(i - width/2, inf * 0.5,
                    f'{format_amount(inf)}\n({inf_pct:.0f}%)', ha='center', va='center',
                    fontsize=7, fontweight='bold', color='white', linespacing=1.2)
    axes[1, 1].text(i + width/2, outf * 0.5,
                    f'{format_amount(outf)}\n({outf_pct:.0f}%)', ha='center', va='center',
                    fontsize=7, fontweight='bold', color='white', linespacing=1.2)

fig.suptitle('📊 Monthly Comparison Dashboard', fontsize=18, fontweight='bold', y=0.98)
print("\n  📊 CHART 8: Monthly Comparison Dashboard")
print("  → Close the chart window to continue...\n")
plt.show()


# ─── FINAL SUMMARY EXPORT TO CSV ────────────────────────────
print_separator("EXPORTING SUMMARY DATA")

# Monthly summary CSV
monthly_export = monthly.copy()
monthly_export.index = monthly_export.index.astype(str)
monthly_export.to_csv('monthly_cashflow_summary.csv')
print("  ✅ Monthly Cash Flow Summary → monthly_cashflow_summary.csv")

# Full cleaned data CSV
df_all_export = df_all[['Date', 'VoucherType', 'Particulars', 'TotalAmount', 'FlowType', 'Year', 'MonthName']].copy()
df_all_export.to_csv('cleaned_transactions.csv', index=False)
print("  ✅ Cleaned Transactions → cleaned_transactions.csv")


# ─── FINAL INSIGHTS ─────────────────────────────────────────
print_separator("KEY INSIGHTS & RECOMMENDATIONS")

total_inflow = df_all[df_all['FlowType'] == 'Inflow']['TotalAmount'].sum()
total_outflow = df_all[df_all['FlowType'] == 'Outflow']['TotalAmount'].sum()
overall_net = total_inflow - total_outflow
overall_ratio = total_inflow / total_outflow if total_outflow > 0 else 0

surplus_months = (monthly['Net'] > 0).sum()
deficit_months = (monthly['Net'] <= 0).sum()
best_month = monthly['Net'].idxmax()
worst_month = monthly['Net'].idxmin()

print(f"""
  ┌─────────────────────────────────────────────────────┐
  │              CASH FLOW HEALTH SCORECARD              │
  ├─────────────────────────────────────────────────────┤
  │  Overall Net Cash Flow:    {overall_net:>14,.2f}       │
  │  Overall I/O Ratio:        {overall_ratio:>14.2f}x      │
  │  Surplus Months:           {surplus_months:>14}         │
  │  Deficit Months:           {deficit_months:>14}         │
  │  Best Month:               {str(best_month):>14}         │
  │  Worst Month:              {str(worst_month):>14}         │
  ├─────────────────────────────────────────────────────┤
  │  STATUS: {'✅ HEALTHY' if overall_ratio > 1.2 else '⚠️ CAUTION' if overall_ratio > 1.0 else '🔴 CRITICAL':>20}                       │
  └─────────────────────────────────────────────────────┘

  💡 KEY FINDINGS:
""")

if overall_ratio > 1:
    print(f"  1. ✅ Business is generating positive cash flow (ratio: {overall_ratio:.2f}x)")
else:
    print(f"  1. ⚠️ Business is burning cash faster than generating it (ratio: {overall_ratio:.2f}x)")

if surplus_months > deficit_months:
    print(f"  2. ✅ {surplus_months}/{surplus_months+deficit_months} months show positive net cash flow")
else:
    print(f"  2. ⚠️ Only {surplus_months}/{surplus_months+deficit_months} months show positive net cash flow")

# Growth comparison
if len(df_2020) > 0 and len(df_2021) > 0:
    inflow_20 = df_2020[df_2020['FlowType'] == 'Inflow']['TotalAmount'].sum()
    inflow_21_monthly = df_2021[df_2021['FlowType'] == 'Inflow']['TotalAmount'].sum() / df_2021['Month'].nunique()
    inflow_20_monthly = inflow_20 / max(df_2020['Month'].nunique(), 1)
    if inflow_20_monthly > 0:
        growth = ((inflow_21_monthly - inflow_20_monthly) / inflow_20_monthly) * 100
        print(f"  3. {'✅' if growth > 0 else '⚠️'} Monthly avg inflow changed by {growth:+.1f}% (2020→2021)")

print(f"  4. 📊 Best performing month: {best_month} (Net: {monthly.loc[best_month, 'Net']:,.2f})")
print(f"  5. 📊 Worst performing month: {worst_month} (Net: {monthly.loc[worst_month, 'Net']:,.2f})")

print(f"\n{'='*60}")
print(f"  Analysis complete! All 8 charts displayed.")
print(f"  Data exported:")
print(f"    → monthly_cashflow_summary.csv")
print(f"    → cleaned_transactions.csv")
print(f"{'='*60}")
