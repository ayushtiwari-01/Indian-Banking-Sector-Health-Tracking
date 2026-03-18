import pandas as pd
import openpyxl
import warnings
warnings.filterwarnings('ignore')

# ── Target banks ──────────────────────────────────────────
TARGET_BANKS = {
    'STATE BANK OF INDIA'         : 'SBI',
    'HDFC BANK LTD.'              : 'HDFC',
    'ICICI BANK LIMITED'          : 'ICICI',
    'AXIS BANK LIMITED'           : 'Axis',
    'KOTAK MAHINDRA BANK LIMITED' : 'Kotak',
    'PUNJAB NATIONAL BANK'        : 'PNB',
    'BANK OF BARODA'              : 'BOB',
    'CANARA BANK'                 : 'Canara',
    'UNION BANK OF INDIA'         : 'Union Bank',
    'INDUSIND BANK LTD.'          : 'IndusInd',
}

# ── Helper: forward-fill year column ─────────────────────
def load_sheet(path):
    wb = openpyxl.load_workbook(path)
    ws = wb.active
    rows = [r for r in ws.iter_rows(values_only=True)]
    df = pd.DataFrame(rows)
    return df

def ffill_year(series):
    last = None
    result = []
    for v in series:
        if v is not None and str(v).strip() not in ('', 'None'):
            last = v
        result.append(last)
    return result

# ══════════════════════════════════════════════════════════
# TABLE 3 — Capital Adequacy Ratio (CRAR)
# ══════════════════════════════════════════════════════════
def clean_crar(path):
    df = load_sheet(path)
    data = []
    year_col = ffill_year(df[1].tolist())
    for i, row in df.iterrows():
        bank = row[2]
        year = year_col[i]
        crar = row[11]
        if bank in TARGET_BANKS and isinstance(crar, (int, float)):
            yr = pd.to_datetime(year).year if hasattr(year, 'year') else int(str(year)[:4])
            data.append({'Bank': TARGET_BANKS[bank], 'Year': yr, 'CRAR': crar})
    return pd.DataFrame(data)

# ══════════════════════════════════════════════════════════
# TABLE 6 — NPA
# ══════════════════════════════════════════════════════════
def clean_npa(path):
    df = load_sheet(path)
    data = []
    year_col = ffill_year(df[1].tolist())
    for i, row in df.iterrows():
        bank = row[2]
        year = year_col[i]
        gross_npa = row[7]
        net_npa   = row[9]
        if bank in TARGET_BANKS and isinstance(gross_npa, (int, float)):
            yr = int(str(year)[:4]) if year else None
            data.append({
                'Bank'         : TARGET_BANKS[bank],
                'Year'         : yr,
                'Gross_NPA_Cr' : gross_npa,
                'Net_NPA_Cr'   : net_npa
            })
    return pd.DataFrame(data)

# ══════════════════════════════════════════════════════════
# TABLE 11 — Select Ratios (ROA, NIM, CASA, Net NPA %)
# ══════════════════════════════════════════════════════════
def clean_ratios(path):
    df = load_sheet(path)
    data = []
    year_col = ffill_year(df[1].tolist())
    for i, row in df.iterrows():
        bank = row[2]
        year = year_col[i]
        roa         = row[23]
        nim         = row[14]
        casa        = row[8]
        net_npa_pct = row[37]
        if bank in TARGET_BANKS and isinstance(roa, (int, float)):
            yr = int(str(year)[:4]) if year else None
            data.append({
                'Bank'        : TARGET_BANKS[bank],
                'Year'        : yr,
                'ROA'         : roa,
                'NIM'         : nim,
                'CASA_Ratio'  : casa,
                'Net_NPA_Pct' : net_npa_pct
            })
    return pd.DataFrame(data)

# ══════════════════════════════════════════════════════════
# MERGE ALL INTO MASTER
# ══════════════════════════════════════════════════════════
crar   = clean_crar  ('data/raw/table3_crar.xlsx')
npa    = clean_npa   ('data/raw/table6_npa.xlsx')
ratios = clean_ratios('data/raw/table11_ratios.xlsx')

print("CRAR shape:", crar.shape)
print(crar.head())
print("\nNPA shape:", npa.shape)
print(npa.head())
print("\nRatios shape:", ratios.shape)
print(ratios.head())

master = crar.merge(npa, on=['Bank','Year'], how='outer') \
             .merge(ratios, on=['Bank','Year'], how='outer')

# Add bank type
public = ['SBI', 'PNB', 'BOB', 'Canara', 'Union Bank']
master['Bank_Type'] = master['Bank'].apply(
    lambda x: 'Public' if x in public else 'Private'
)

master = master.sort_values(['Bank', 'Year']).reset_index(drop=True)

print("\n=== MASTER DATA ===")
print(master)
print('\nShape:', master.shape)
print('\nColumns:', master.columns.tolist())
print('\nMissing values:\n', master.isnull().sum())

master.to_csv('data/clean/master_banking_data.csv', index=False)
print('\nSaved to data/clean/master_banking_data.csv')