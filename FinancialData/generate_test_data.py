import pandas as pd
import numpy as np

# 1. GENERIRANJE ŠIFRANTA KONTOV (DimKonto)
konti_data = {
    "KontoID": ["7600", "4000", "4100", "4320", "1200", "2200", "3000"],
    "NazivKonta": ["Prihodki od prodaje", "Stroški materiala (COGS)", "Stroški dela", "Strošek amortizacije", "Terjatve do kupcev", "Obveznosti do dobaviteljev", "Zaloge"],
    "Razred": ["7", "4", "4", "4", "1", "2", "3"],
    "TipKonta": ["Prihodek", "Strošek", "Strošek", "Strošek", "Sredstvo", "Obveznost", "Sredstvo"],
    "IsBalanceSheet": [False, False, False, False, True, True, True]
}
df_konto = pd.DataFrame(konti_data)
df_konto.to_csv("DimKonto.csv", index=False, encoding="utf-8")

# 2. GENERIRANJE ŠIFRANTA STROŠKOVNIH MEST (DimSM)
sm_data = {
    "SM_ID": ["SM_PROD_A", "SM_PROD_B", "SM_UPRAVA", "SM_IT"],
    "NazivSM": ["Profitni center - Produkt A", "Profitni center - Produkt B", "Stroškovno mesto - Uprava", "Stroškovno mesto - IT"],
    "TipSM": ["Profit Center", "Profit Center", "Cost Center", "Cost Center"],
    "Skrbnik": ["Luka Novak", "Maja Horvat", "Peter Klemen", "Anže Car"]
}
df_sm = pd.DataFrame(sm_data)
df_sm.to_csv("DimSM.csv", index=False, encoding="utf-8")

# Nastavitev mesecev za leto 2026 (Format YYYYMM za sm_FRS)
meseci = [f"2026{str(m).zfill(2)}" for m in range(1, 13)]

# 3. GENERIRANJE DEJANSKIH KNJIŽB (FctKnjizbe - Realizacija)
knjizbe_list = []
np.random.seed(42) # Ponavljivi rezultati

for m in meseci:
    # Sezonski faktor (poletni upad, decembrska špica)
    m_num = int(m[-2:])
    sezona = 1.3 if m_num in [11, 12] else (0.7 if m_num in [7, 8] else 1.0)

    # Prihodki (v bazi negativni po dvostavnem knjigovodstvu)
    prih_A = -120000 * sezona * np.random.uniform(0.95, 1.05)
    prih_B = -80000 * sezona * np.random.uniform(0.93, 1.07)

    knjizbe_list.append({"MesecLeto": m, "KontoID": "7600", "SM_ID": "SM_PROD_A", "Znesek": prih_A})
    knjizbe_list.append({"MesecLeto": m, "KontoID": "7600", "SM_ID": "SM_PROD_B", "Znesek": prih_B})

    # COGS (Stroški materiala - cca 40% prihodkov)
    knjizbe_list.append({"MesecLeto": m, "KontoID": "4000", "SM_ID": "SM_PROD_A", "Znesek": abs(prih_A) * 0.40 * np.random.uniform(0.98, 1.05)})
    knjizbe_list.append({"MesecLeto": m, "KontoID": "4000", "SM_ID": "SM_PROD_B", "Znesek": abs(prih_B) * 0.42 * np.random.uniform(0.97, 1.04)})

    # Fiksni stroški (Dela, Amortizacija, IT, Uprava)
    knjizbe_list.append({"MesecLeto": m, "KontoID": "4100", "SM_ID": "SM_UPRAVA", "Znesek": 35000 * np.random.uniform(0.99, 1.01)})
    knjizbe_list.append({"MesecLeto": m, "KontoID": "4320", "SM_ID": "SM_UPRAVA", "Znesek": 8000}) # Amortizacija fiksna
    knjizbe_list.append({"MesecLeto": m, "KontoID": "4100", "SM_ID": "SM_IT", "Znesek": 12000})

    # Bilančna stanja (Kumulativni Snapshot za Balance Engine)
    knjizbe_list.append({"MesecLeto": m, "KontoID": "1200", "SM_ID": "SM_UPRAVA", "Znesek": abs(prih_A + prih_B) * 1.2}) # Terjatve
    knjizbe_list.append({"MesecLeto": m, "KontoID": "3000", "SM_ID": "SM_UPRAVA", "Znesek": 45000 * np.random.uniform(0.9, 1.1)})   # Zaloge
    knjizbe_list.append({"MesecLeto": m, "KontoID": "2200", "SM_ID": "SM_UPRAVA", "Znesek": 30000 * np.random.uniform(0.95, 1.05)}) # Obveznosti

df_knjizbe = pd.DataFrame(knjizbe_list)
df_knjizbe.to_csv("FctKnjizbe.csv", index=False, encoding="utf-8")

# 4. GENERIRANJE PLANA (FctPlan - Načrtovani podatki)
plan_list = []
for m in meseci:
    # Statični plan predvideva enakomerno rast brez ekstremnih nihanj
    plan_list.append({"MesecLeto": m, "KontoID": "7600", "SM_ID": "SM_PROD_A", "Znesek": -115000})
    plan_list.append({"MesecLeto": m, "KontoID": "7600", "SM_ID": "SM_PROD_B", "Znesek": -85000})
    plan_list.append({"MesecLeto": m, "KontoID": "4000", "SM_ID": "SM_PROD_A", "Znesek": 115000 * 0.39})
    plan_list.append({"MesecLeto": m, "KontoID": "4000", "SM_ID": "SM_PROD_B", "Znesek": 85000 * 0.40})
    plan_list.append({"MesecLeto": m, "KontoID": "4100", "SM_ID": "SM_UPRAVA", "Znesek": 34000})
    plan_list.append({"MesecLeto": m, "KontoID": "4320", "SM_ID": "SM_UPRAVA", "Znesek": 8000})
    plan_list.append({"MesecLeto": m, "KontoID": "4100", "SM_ID": "SM_IT", "Znesek": 11500})

df_plan = pd.DataFrame(plan_list)
df_plan.to_csv("FctPlan.csv", index=False, encoding="utf-8")

print("STATUS: Vse 4 sm_FRS testne datoteke so uspešno ustvarjene v vaši mapi!")
