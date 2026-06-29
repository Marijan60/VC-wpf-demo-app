# sm_FRS – Test Data (Financial Reporting System)

Generated test datasets for a Slovenian-style financial reporting / controlling
model (double-entry bookkeeping). All amounts follow the convention that
revenue is stored as a **negative** value (credit) and costs as **positive**
(debit).

Regenerate everything with:

```bash
pip install pandas numpy
python3 generate_test_data.py
```

`np.random.seed(42)` makes the fact tables reproducible.

## Files

| File | Type | Rows | Description |
|------|------|------|-------------|
| `DimKonto.csv` | Dimension | 7 | Chart of accounts (konti) |
| `DimSM.csv` | Dimension | 4 | Cost / profit centers (stroškovna mesta) |
| `FctKnjizbe.csv` | Fact | 120 | Actuals / realization (12 months × 10 postings) |
| `FctPlan.csv` | Fact | 84 | Budget / plan (12 months × 7 postings) |

Period (`MesecLeto`) is formatted `YYYYMM` for the year 2026.

### DimKonto.csv
Account master. `IsBalanceSheet = True` marks balance-sheet accounts
(snapshot stock values); `False` marks P&L accounts (flows).

| Column | Meaning |
|--------|---------|
| `KontoID` | Account number |
| `NazivKonta` | Account name |
| `Razred` | Account class (leading digit) |
| `TipKonta` | Prihodek / Strošek / Sredstvo / Obveznost |
| `IsBalanceSheet` | Balance-sheet vs. P&L flag |

### DimSM.csv
Cost-/profit-center master.

| Column | Meaning |
|--------|---------|
| `SM_ID` | Center code |
| `NazivSM` | Center name |
| `TipSM` | Profit Center / Cost Center |
| `Skrbnik` | Owner |

### FctKnjizbe.csv (Actuals)
Monthly postings with a seasonal factor (summer dip in Jul/Aug, year-end peak
in Nov/Dec). Includes P&L flows (revenue, COGS, labor, depreciation, IT) and
cumulative balance-sheet snapshots (receivables, inventory, payables) for a
balance engine.

### FctPlan.csv (Plan)
Static budget assuming smooth growth without the seasonal swings — used as the
baseline for plan-vs-actual variance analysis.

| Column (both fact tables) | Meaning |
|---------------------------|---------|
| `MesecLeto` | Period `YYYYMM` |
| `KontoID` | Account (→ `DimKonto`) |
| `SM_ID` | Cost/profit center (→ `DimSM`) |
| `Znesek` | Amount (revenue negative, cost positive) |
