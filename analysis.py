import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os
import warnings
warnings.filterwarnings('ignore')

# ── Load master data ──────────────────────────────────────
df = pd.read_csv('data/clean/master_banking_data.csv')

# Create outputs folder for charts
os.makedirs('outputs/charts', exist_ok=True)

# ── Color scheme ──────────────────────────────────────────
PUBLIC_COLOR  = '#1f4e79'
PRIVATE_COLOR = '#c55a11'
COLORS = {
    'SBI':'#1f4e79','PNB':'#2e75b6','BOB':'#4472c4',
    'Canara':'#70ad47','Union Bank':'#375623',
    'HDFC':'#c55a11','ICICI':'#e97132',
    'Axis':'#ffc000','Kotak':'#ff0000','IndusInd':'#7030a0'
}

def save(name):
    plt.tight_layout()
    plt.savefig(f'outputs/charts/{name}.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f'Saved: {name}.png')

# ══════════════════════════════════════════════════════════
# CHART 1 — Gross NPA Trend (line chart, all banks)
# ══════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(12, 6))
for bank, grp in df.dropna(subset=['Gross_NPA_Cr']).groupby('Bank'):
    ax.plot(grp['Year'], grp['Gross_NPA_Cr']/1000,
            marker='o', label=bank, color=COLORS.get(bank))
ax.set_title('Gross NPA Trend (2021–2025)', fontsize=14, fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Gross NPA (₹ Thousand Crore)')
ax.legend(loc='upper right', fontsize=8)
ax.grid(axis='y', linestyle='--', alpha=0.5)
save('chart1_gross_npa_trend')

# ══════════════════════════════════════════════════════════
# CHART 2 — Net NPA % Trend (stress indicator)
# ══════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(12, 6))
for bank, grp in df.groupby('Bank'):
    ax.plot(grp['Year'], grp['Net_NPA_Pct'],
            marker='o', label=bank, color=COLORS.get(bank))
ax.axhline(y=2.0, color='red', linestyle='--', linewidth=1.2, label='Stress Threshold (2%)')
ax.set_title('Net NPA % Trend (2021–2025) — Stress Indicator', fontsize=14, fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('Net NPA to Net Advances (%)')
ax.legend(loc='upper right', fontsize=8)
ax.grid(axis='y', linestyle='--', alpha=0.5)
save('chart2_net_npa_pct_trend')

# ══════════════════════════════════════════════════════════
# CHART 3 — Capital Adequacy (CRAR) — bar chart 2025
# ══════════════════════════════════════════════════════════
latest = df[df['Year'] == 2025].sort_values('CRAR', ascending=True)
colors = [PUBLIC_COLOR if t == 'Public' else PRIVATE_COLOR
          for t in latest['Bank_Type']]
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(latest['Bank'], latest['CRAR'], color=colors)
ax.axvline(x=11.5, color='red', linestyle='--', linewidth=1.2, label='RBI Minimum (11.5%)')
ax.set_title('Capital Adequacy Ratio (CRAR) — March 2025', fontsize=14, fontweight='bold')
ax.set_xlabel('CRAR (%)')
ax.legend()
# Add value labels
for bar, val in zip(bars, latest['CRAR']):
    ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
            f'{val:.1f}%', va='center', fontsize=9)
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=PUBLIC_COLOR, label='Public Sector'),
                   Patch(facecolor=PRIVATE_COLOR, label='Private Sector')]
ax.legend(handles=legend_elements + ax.get_legend_handles_labels()[0], fontsize=9)
save('chart3_crar_2025')

# ══════════════════════════════════════════════════════════
# CHART 4 — ROA Trend (profitability)
# ══════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(12, 6))
for bank, grp in df.groupby('Bank'):
    ax.plot(grp['Year'], grp['ROA'],
            marker='o', label=bank, color=COLORS.get(bank))
ax.axhline(y=1.0, color='green', linestyle='--', linewidth=1.2, label='Healthy ROA Benchmark (1%)')
ax.axhline(y=0.0, color='red', linestyle='--', linewidth=1.0, alpha=0.5)
ax.set_title('Return on Assets (ROA) Trend (2021–2025)', fontsize=14, fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('ROA (%)')
ax.legend(loc='upper left', fontsize=8)
ax.grid(axis='y', linestyle='--', alpha=0.5)
save('chart4_roa_trend')

# ══════════════════════════════════════════════════════════
# CHART 5 — NIM Comparison (Public vs Private 2025)
# ══════════════════════════════════════════════════════════
latest_nim = df[df['Year'] == 2025].sort_values('NIM', ascending=True)
colors_nim = [PUBLIC_COLOR if t == 'Public' else PRIVATE_COLOR
              for t in latest_nim['Bank_Type']]
fig, ax = plt.subplots(figsize=(10, 6))
bars = ax.barh(latest_nim['Bank'], latest_nim['NIM'], color=colors_nim)
ax.set_title('Net Interest Margin (NIM) — March 2025', fontsize=14, fontweight='bold')
ax.set_xlabel('NIM (%)')
for bar, val in zip(bars, latest_nim['NIM']):
    ax.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height()/2,
            f'{val:.2f}%', va='center', fontsize=9)
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=PUBLIC_COLOR, label='Public Sector'),
                   Patch(facecolor=PRIVATE_COLOR, label='Private Sector')]
ax.legend(handles=legend_elements, fontsize=9)
save('chart5_nim_2025')

# ══════════════════════════════════════════════════════════
# CHART 6 — CASA Ratio Trend
# ══════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(12, 6))
for bank, grp in df.groupby('Bank'):
    ax.plot(grp['Year'], grp['CASA_Ratio'],
            marker='o', label=bank, color=COLORS.get(bank))
ax.set_title('CASA Ratio Trend (2021–2025)', fontsize=14, fontweight='bold')
ax.set_xlabel('Year')
ax.set_ylabel('CASA Ratio (%)')
ax.legend(loc='upper right', fontsize=8)
ax.grid(axis='y', linestyle='--', alpha=0.5)
save('chart6_casa_trend')

# ══════════════════════════════════════════════════════════
# SUMMARY STATS — for POV brief
# ══════════════════════════════════════════════════════════
print('\n=== KEY FINDINGS ===\n')

# NPA improvement
npa_2021 = df[df['Year']==2021][['Bank','Net_NPA_Pct']].set_index('Bank')
npa_2025 = df[df['Year']==2025][['Bank','Net_NPA_Pct']].set_index('Bank')
npa_change = (npa_2025 - npa_2021).dropna().rename(columns={'Net_NPA_Pct':'Change'})
print('Net NPA % Change (2021 to 2025):')
print(npa_change.sort_values('Change'))

# ROA 2025
print('\nROA 2025 (sorted):')
print(df[df['Year']==2025][['Bank','ROA','Bank_Type']].sort_values('ROA', ascending=False).to_string(index=False))

# CRAR 2025
print('\nCRAR 2025 (sorted):')
print(df[df['Year']==2025][['Bank','CRAR','Bank_Type']].sort_values('CRAR', ascending=False).to_string(index=False))

print('\nAll charts saved to outputs/charts/')