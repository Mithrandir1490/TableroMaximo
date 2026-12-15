import math
import time
import random
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

# ---------------------------------------------------------
# CONFIGURACIÓN DE PÁGINA ANCHA (TERMINAL STYLE)
# ---------------------------------------------------------
st.set_page_config(
    page_title="Tablero Máximo | Sniper & Intelligence Cockpit",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main { background-color: #0E1117; }
    .stDataFrame { border-radius: 8px; }
    div[data-testid="stMetricValue"] { font-size: 22px; font-weight: bold; }
    .calc-card { background-color: #1A1C24; padding: 20px; border-radius: 10px; border: 1px solid #2B547E; }
    .trigger-card { background-color: #2E1A1A; border-left: 5px solid #FF5252; padding: 15px; border-radius: 5px; margin-bottom: 10px; }
    .z-detail-card { background-color: #131B2E; border-left: 5px solid #4FC3F7; padding: 16px; border-radius: 8px; margin-top: 10px; }
    .pair-card { background-color: #14221E; border-left: 5px solid #00E676; padding: 16px; border-radius: 8px; margin-bottom: 14px; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 1. TAXONOMÍA OPTIMIZADA (10 CATEGORÍAS ECONÓMICAS PURAS)
# ---------------------------------------------------------
MAPA_CATEGORIAS_OPTIMAS = {
    # 1. Semis & Hardware IA
    "NVDA": "1. Semis & Hardware IA", "MU": "1. Semis & Hardware IA", "AMD": "1. Semis & Hardware IA",
    "AVGO": "1. Semis & Hardware IA", "TSM": "1. Semis & Hardware IA", "AAOI": "1. Semis & Hardware IA",
    "ADI": "1. Semis & Hardware IA", "ALAB": "1. Semis & Hardware IA", "ALMU": "1. Semis & Hardware IA",
    "AMAT": "1. Semis & Hardware IA", "AMKR": "1. Semis & Hardware IA", "ARM": "1. Semis & Hardware IA",
    "ASML": "1. Semis & Hardware IA", "AXTI": "1. Semis & Hardware IA", "CDNS": "1. Semis & Hardware IA",
    "COHR": "1. Semis & Hardware IA", "CRDO": "1. Semis & Hardware IA", "GFS": "1. Semis & Hardware IA",
    "INTC": "1. Semis & Hardware IA", "KLAC": "1. Semis & Hardware IA", "LASR": "1. Semis & Hardware IA",
    "LITE": "1. Semis & Hardware IA", "LRCX": "1. Semis & Hardware IA", "LSCC": "1. Semis & Hardware IA",
    "MCHP": "1. Semis & Hardware IA", "MRVL": "1. Semis & Hardware IA", "MTSI": "1. Semis & Hardware IA",
    "NVTS": "1. Semis & Hardware IA", "NXPI": "1. Semis & Hardware IA", "ONTO": "1. Semis & Hardware IA",
    "POET": "1. Semis & Hardware IA", "QCOM": "1. Semis & Hardware IA", "RMBS": "1. Semis & Hardware IA",
    "SIMO": "1. Semis & Hardware IA", "SITM": "1. Semis & Hardware IA", "SLAB": "1. Semis & Hardware IA",
    "SMCI": "1. Semis & Hardware IA", "SNPS": "1. Semis & Hardware IA", "TER": "1. Semis & Hardware IA",
    "TXN": "1. Semis & Hardware IA", "VIAV": "1. Semis & Hardware IA", "VPG": "1. Semis & Hardware IA",
    "ENTG": "1. Semis & Hardware IA", "4186.T": "1. Semis & Hardware IA", "4004.T": "1. Semis & Hardware IA",
    "4063.T": "1. Semis & Hardware IA", "3436.T": "1. Semis & Hardware IA", "6488.TWO": "1. Semis & Hardware IA",
    "7731.T": "1. Semis & Hardware IA", "7751.T": "1. Semis & Hardware IA", "8035.T": "1. Semis & Hardware IA",
    "ASMI.AS": "1. Semis & Hardware IA", "CAMT": "1. Semis & Hardware IA", "3661.TW": "1. Semis & Hardware IA",
    "005930.KS": "1. Semis & Hardware IA", "000660.KS": "1. Semis & Hardware IA", "STX": "1. Semis & Hardware IA",
    "WDC": "1. Semis & Hardware IA", "SNDK": "1. Semis & Hardware IA", "4062.T": "1. Semis & Hardware IA",
    "3037.TW": "1. Semis & Hardware IA", "BESI.AS": "1. Semis & Hardware IA", "ASX": "1. Semis & Hardware IA",
    "APH": "1. Semis & Hardware IA", "FN": "1. Semis & Hardware IA", "CLS": "1. Semis & Hardware IA",
    "JBL": "1. Semis & Hardware IA", "6981.T": "1. Semis & Hardware IA", "6762.T": "1. Semis & Hardware IA",
    "DELL": "1. Semis & Hardware IA", "HPE": "1. Semis & Hardware IA", "2317.TW": "1. Semis & Hardware IA",
    "2382.TW": "1. Semis & Hardware IA", "3231.TW": "1. Semis & Hardware IA", "6669.TW": "1. Semis & Hardware IA",
    "6857.T": "1. Semis & Hardware IA", "ASYS": "1. Semis & Hardware IA", "HPQ": "1. Semis & Hardware IA",
    "LNVGY": "1. Semis & Hardware IA",

    # 2. Software, Cloud & Ciberseguridad
    "PLTR": "2. Software, Cloud & Ciberseguridad", "CRWD": "2. Software, Cloud & Ciberseguridad",
    "NET": "2. Software, Cloud & Ciberseguridad", "APP": "2. Software, Cloud & Ciberseguridad",
    "ACN": "2. Software, Cloud & Ciberseguridad", "ADBE": "2. Software, Cloud & Ciberseguridad",
    "ADP": "2. Software, Cloud & Ciberseguridad", "ANET": "2. Software, Cloud & Ciberseguridad",
    "CRM": "2. Software, Cloud & Ciberseguridad", "CSCO": "2. Software, Cloud & Ciberseguridad",
    "CSU.TO": "2. Software, Cloud & Ciberseguridad", "DDOG": "2. Software, Cloud & Ciberseguridad",
    "DSY.PA": "2. Software, Cloud & Ciberseguridad", "FDS": "2. Software, Cloud & Ciberseguridad",
    "FICO": "2. Software, Cloud & Ciberseguridad", "FRSH": "2. Software, Cloud & Ciberseguridad",
    "FTNT": "2. Software, Cloud & Ciberseguridad", "IBM": "2. Software, Cloud & Ciberseguridad",
    "INTU": "2. Software, Cloud & Ciberseguridad", "NOW": "2. Software, Cloud & Ciberseguridad",
    "OKTA": "2. Software, Cloud & Ciberseguridad", "ORCL": "2. Software, Cloud & Ciberseguridad",
    "PANW": "2. Software, Cloud & Ciberseguridad", "PATH": "2. Software, Cloud & Ciberseguridad",
    "PEGA": "2. Software, Cloud & Ciberseguridad", "PTC": "2. Software, Cloud & Ciberseguridad",
    "SHOP": "2. Software, Cloud & Ciberseguridad", "SNOW": "2. Software, Cloud & Ciberseguridad",
    "TOST": "2. Software, Cloud & Ciberseguridad", "TTD": "2. Software, Cloud & Ciberseguridad",
    "UI": "2. Software, Cloud & Ciberseguridad", "VRSN": "2. Software, Cloud & Ciberseguridad",
    "WDAY": "2. Software, Cloud & Ciberseguridad", "WKL.AS": "2. Software, Cloud & Ciberseguridad",
    "ZETA": "2. Software, Cloud & Ciberseguridad", "ZS": "2. Software, Cloud & Ciberseguridad",
    "MDB": "2. Software, Cloud & Ciberseguridad", "ESTC": "2. Software, Cloud & Ciberseguridad",
    "CFLT": "2. Software, Cloud & Ciberseguridad", "SAP": "2. Software, Cloud & Ciberseguridad",
    "S": "2. Software, Cloud & Ciberseguridad", "CYBR": "2. Software, Cloud & Ciberseguridad",
    "CHKP": "2. Software, Cloud & Ciberseguridad", "TOI.V": "2. Software, Cloud & Ciberseguridad",
    "III": "2. Software, Cloud & Ciberseguridad", "PTRN": "2. Software, Cloud & Ciberseguridad",
    "BSY": "2. Software, Cloud & Ciberseguridad", "ADSK": "2. Software, Cloud & Ciberseguridad",
    "TRMB": "2. Software, Cloud & Ciberseguridad",

    # 3. Mega-Tech & Plataformas Digitales
    "AMZN": "3. Mega-Tech & Consumo Digital", "META": "3. Mega-Tech & Consumo Digital",
    "GOOG": "3. Mega-Tech & Consumo Digital", "GOOGL": "3. Mega-Tech & Consumo Digital",
    "MSFT": "3. Mega-Tech & Consumo Digital", "AAPL": "3. Mega-Tech & Consumo Digital",
    "BABA": "3. Mega-Tech & Consumo Digital", "NFLX": "3. Mega-Tech & Consumo Digital",
    "UBER": "3. Mega-Tech & Consumo Digital", "SPOT": "3. Mega-Tech & Consumo Digital",
    "RDDT": "3. Mega-Tech & Consumo Digital", "RBLX": "3. Mega-Tech & Consumo Digital",
    "ROKU": "3. Mega-Tech & Consumo Digital", "BIDU": "3. Mega-Tech & Consumo Digital",
    "DUOL": "3. Mega-Tech & Consumo Digital", "SE": "3. Mega-Tech & Consumo Digital",
    "CPNG": "3. Mega-Tech & Consumo Digital", "1810.HK": "3. Mega-Tech & Consumo Digital",

    # 4. Energía IA, Nuclear & Data Centers
    "VST": "4. Energía IA, Nuclear & Data Centers", "VRT": "4. Energía IA, Nuclear & Data Centers",
    "APLD": "4. Energía IA, Nuclear & Data Centers", "BE": "4. Energía IA, Nuclear & Data Centers",
    "BWXT": "4. Energía IA, Nuclear & Data Centers", "CCJ": "4. Energía IA, Nuclear & Data Centers",
    "CEG": "4. Energía IA, Nuclear & Data Centers", "CIFR": "4. Energía IA, Nuclear & Data Centers",
    "CLSK": "4. Energía IA, Nuclear & Data Centers", "ETN": "4. Energía IA, Nuclear & Data Centers",
    "FSLR": "4. Energía IA, Nuclear & Data Centers", "GEV": "4. Energía IA, Nuclear & Data Centers",
    "IREN": "4. Energía IA, Nuclear & Data Centers", "LEU": "4. Energía IA, Nuclear & Data Centers",
    "LTBR": "4. Energía IA, Nuclear & Data Centers", "NBIS": "4. Energía IA, Nuclear & Data Centers",
    "NEE": "4. Energía IA, Nuclear & Data Centers", "NRG": "4. Energía IA, Nuclear & Data Centers",
    "OKLO": "4. Energía IA, Nuclear & Data Centers", "PWR": "4. Energía IA, Nuclear & Data Centers",
    "SMR": "4. Energía IA, Nuclear & Data Centers", "SRE": "4. Energía IA, Nuclear & Data Centers",
    "STRL": "4. Energía IA, Nuclear & Data Centers", "UUUU": "4. Energía IA, Nuclear & Data Centers",
    "TLN": "4. Energía IA, Nuclear & Data Centers", "ABBN.SW": "4. Energía IA, Nuclear & Data Centers",
    "HUBB": "4. Energía IA, Nuclear & Data Centers", "POWL": "4. Energía IA, Nuclear & Data Centers",
    "MOD": "4. Energía IA, Nuclear & Data Centers", "NVT": "4. Energía IA, Nuclear & Data Centers",
    "TT": "4. Energía IA, Nuclear & Data Centers", "JCI": "4. Energía IA, Nuclear & Data Centers",
    "CARR": "4. Energía IA, Nuclear & Data Centers", "EQIX": "4. Energía IA, Nuclear & Data Centers",
    "DLR": "4. Energía IA, Nuclear & Data Centers", "IRM": "4. Energía IA, Nuclear & Data Centers",
    "CORZ": "4. Energía IA, Nuclear & Data Centers", "WULF": "4. Energía IA, Nuclear & Data Centers",
    "UEC": "4. Energía IA, Nuclear & Data Centers", "SU.PA": "4. Energía IA, Nuclear & Data Centers",
    "SIE.DE": "4. Energía IA, Nuclear & Data Centers", "HPS-A.TO": "4. Energía IA, Nuclear & Data Centers",
    "ACFN": "4. Energía IA, Nuclear & Data Centers", "TGEN": "4. Energía IA, Nuclear & Data Centers",

    # 5. Espacio, Defensa & Robótica
    "ACHR": "5. Espacio, Defensa & Robótica", "AEVA": "5. Espacio, Defensa & Robótica",
    "ASTS": "5. Espacio, Defensa & Robótica", "AVAV": "5. Espacio, Defensa & Robótica",
    "CGNX": "5. Espacio, Defensa & Robótica", "GILT": "5. Espacio, Defensa & Robótica",
    "IRDM": "5. Espacio, Defensa & Robótica", "LAZR": "5. Espacio, Defensa & Robótica",
    "LUNR": "5. Espacio, Defensa & Robótica", "ONDS": "5. Espacio, Defensa & Robótica",
    "OUST": "5. Espacio, Defensa & Robótica", "PL": "5. Espacio, Defensa & Robótica",
    "RDW": "5. Espacio, Defensa & Robótica", "RKLB": "5. Espacio, Defensa & Robótica",
    "ROK": "5. Espacio, Defensa & Robótica", "SATS": "5. Espacio, Defensa & Robótica",
    "SERV": "5. Espacio, Defensa & Robótica", "SPIR": "5. Espacio, Defensa & Robótica",
    "SYM": "5. Espacio, Defensa & Robótica", "VSAT": "5. Espacio, Defensa & Robótica",
    "ZBRA": "5. Espacio, Defensa & Robótica", "6954.T": "5. Espacio, Defensa & Robótica",
    "6506.T": "5. Espacio, Defensa & Robótica", "6861.T": "5. Espacio, Defensa & Robótica",
    "HSAI": "5. Espacio, Defensa & Robótica", "RCAT": "5. Espacio, Defensa & Robótica",
    "DRS": "5. Espacio, Defensa & Robótica", "BAH": "5. Espacio, Defensa & Robótica",
    "BBAI": "5. Espacio, Defensa & Robótica", "LMT": "5. Espacio, Defensa & Robótica",
    "MRCY": "5. Espacio, Defensa & Robótica", "BKSY": "5. Espacio, Defensa & Robótica",
    "MBLY": "5. Espacio, Defensa & Robótica", "JOBY": "5. Espacio, Defensa & Robótica",
    "AXON": "5. Espacio, Defensa & Robótica", "BA": "5. Espacio, Defensa & Robótica",
    "GD": "5. Espacio, Defensa & Robótica", "GE": "5. Espacio, Defensa & Robótica",
    "HWM": "5. Espacio, Defensa & Robótica", "KTOS": "5. Espacio, Defensa & Robótica",
    "LHX": "5. Espacio, Defensa & Robótica", "NOC": "5. Espacio, Defensa & Robótica",
    "OSS": "5. Espacio, Defensa & Robótica", "RTX": "5. Espacio, Defensa & Robótica",
    "TDG": "5. Espacio, Defensa & Robótica", "TDY": "5. Espacio, Defensa & Robótica",
    "RHM.DE": "5. Espacio, Defensa & Robótica", "RR.L": "5. Espacio, Defensa & Robótica",
    "OPXS": "5. Espacio, Defensa & Robótica", "PNG.V": "5. Espacio, Defensa & Robótica",

    # 6. Cuántica & Frontera Tech
    "IONQ": "6. Cuántica & Frontera Tech", "QBTS": "6. Cuántica & Frontera Tech",
    "RGTI": "6. Cuántica & Frontera Tech", "ARQQ": "6. Cuántica & Frontera Tech",
    "KEYS": "6. Cuántica & Frontera Tech", "FORM": "6. Cuántica & Frontera Tech",
    "LAES": "6. Cuántica & Frontera Tech", "AMSC": "6. Cuántica & Frontera Tech",
    "QS": "6. Cuántica & Frontera Tech", "SLDP": "6. Cuántica & Frontera Tech",
    "ENVX": "6. Cuántica & Frontera Tech", "MVST": "6. Cuántica & Frontera Tech",

    # 7. Salud, Farma & Biotech
    "ABBV": "7. Salud, Farma & Biotech", "AMGN": "7. Salud, Farma & Biotech",
    "BEAM": "7. Salud, Farma & Biotech", "BMNR": "7. Salud, Farma & Biotech",
    "BSX": "7. Salud, Farma & Biotech", "CORT": "7. Salud, Farma & Biotech",
    "CRSP": "7. Salud, Farma & Biotech", "DHR": "7. Salud, Farma & Biotech",
    "GRAL": "7. Salud, Farma & Biotech", "HIMS": "7. Salud, Farma & Biotech",
    "INSM": "7. Salud, Farma & Biotech", "JNJ": "7. Salud, Farma & Biotech",
    "LLY": "7. Salud, Farma & Biotech", "MDT": "7. Salud, Farma & Biotech",
    "MOH": "7. Salud, Farma & Biotech", "MRNA": "7. Salud, Farma & Biotech",
    "NVO": "7. Salud, Farma & Biotech", "OMCL": "7. Salud, Farma & Biotech",
    "OSCR": "7. Salud, Farma & Biotech", "PLSE": "7. Salud, Farma & Biotech",
    "PRCT": "7. Salud, Farma & Biotech", "PRME": "7. Salud, Farma & Biotech",
    "REGN": "7. Salud, Farma & Biotech", "RVMD": "7. Salud, Farma & Biotech",
    "RXRX": "7. Salud, Farma & Biotech", "SYK": "7. Salud, Farma & Biotech",
    "TEM": "7. Salud, Farma & Biotech", "TWST": "7. Salud, Farma & Biotech",
    "UNH": "7. Salud, Farma & Biotech", "UTHR": "7. Salud, Farma & Biotech",
    "VRTX": "7. Salud, Farma & Biotech", "ZTS": "7. Salud, Farma & Biotech",
    "SDGR": "7. Salud, Farma & Biotech", "ABSI": "7. Salud, Farma & Biotech",
    "ABCL": "7. Salud, Farma & Biotech", "RLAY": "7. Salud, Farma & Biotech",
    "GENB": "7. Salud, Farma & Biotech", "3696.HK": "7. Salud, Farma & Biotech",
    "2228.HK": "7. Salud, Farma & Biotech", "AZN": "7. Salud, Farma & Biotech",
    "ROG.SW": "7. Salud, Farma & Biotech", "SNY": "7. Salud, Farma & Biotech",
    "NTRA": "7. Salud, Farma & Biotech", "GH": "7. Salud, Farma & Biotech",
    "EXAS": "7. Salud, Farma & Biotech", "ILMN": "7. Salud, Farma & Biotech",
    "PACB": "7. Salud, Farma & Biotech", "GEHC": "7. Salud, Farma & Biotech",
    "SHL.DE": "7. Salud, Farma & Biotech", "DXCM": "7. Salud, Farma & Biotech",
    "ISRG": "7. Salud, Farma & Biotech", "DNA": "7. Salud, Farma & Biotech",
    "NTLA": "7. Salud, Farma & Biotech", "ABT": "7. Salud, Farma & Biotech",
    "IDXX": "7. Salud, Farma & Biotech", "QTRX": "7. Salud, Farma & Biotech",
    "SBC": "7. Salud, Farma & Biotech",

    # 8. Finanzas, FinTech & Cripto
    "HOOD": "8. Finanzas, FinTech & Cripto", "ADYEN.AS": "8. Finanzas, FinTech & Cripto",
    "AX": "8. Finanzas, FinTech & Cripto", "BAM": "8. Finanzas, FinTech & Cripto",
    "BETR": "8. Finanzas, FinTech & Cripto", "BLK": "8. Finanzas, FinTech & Cripto",
    "COIN": "8. Finanzas, FinTech & Cripto", "DLO": "8. Finanzas, FinTech & Cripto",
    "GS": "8. Finanzas, FinTech & Cripto", "ICE": "8. Finanzas, FinTech & Cripto",
    "JPM": "8. Finanzas, FinTech & Cripto", "MA": "8. Finanzas, FinTech & Cripto",
    "MCO": "8. Finanzas, FinTech & Cripto", "MELI": "8. Finanzas, FinTech & Cripto",
    "NU": "8. Finanzas, FinTech & Cripto", "PGY": "8. Finanzas, FinTech & Cripto",
    "PYPL": "8. Finanzas, FinTech & Cripto", "SCHW": "8. Finanzas, FinTech & Cripto",
    "SOFI": "8. Finanzas, FinTech & Cripto", "SPGI": "8. Finanzas, FinTech & Cripto",
    "V": "8. Finanzas, FinTech & Cripto", "UPST": "8. Finanzas, FinTech & Cripto",
    "GFNORTEO.MX": "8. Finanzas, FinTech & Cripto", "GENTERA.MX": "8. Finanzas, FinTech & Cripto",
    "Q.MX": "8. Finanzas, FinTech & Cripto", "IBN": "8. Finanzas, FinTech & Cripto",
    "BTC-USD": "8. Finanzas, FinTech & Cripto", "ETH-USD": "8. Finanzas, FinTech & Cripto",
    "SOL-USD": "8. Finanzas, FinTech & Cripto", "MSTR": "8. Finanzas, FinTech & Cripto",
    "MARA": "8. Finanzas, FinTech & Cripto", "RIOT": "8. Finanzas, FinTech & Cripto",

    # 9. Consumo, Lujo & Viajes
    "ABNB": "9. Consumo, Lujo & Viajes", "BKNG": "9. Consumo, Lujo & Viajes",
    "COST": "9. Consumo, Lujo & Viajes", "DECK": "9. Consumo, Lujo & Viajes",
    "DPZ": "9. Consumo, Lujo & Viajes", "EXPE": "9. Consumo, Lujo & Viajes",
    "FOX": "9. Consumo, Lujo & Viajes", "GRMN": "9. Consumo, Lujo & Viajes",
    "HD": "9. Consumo, Lujo & Viajes", "LULU": "9. Consumo, Lujo & Viajes",
    "MNST": "9. Consumo, Lujo & Viajes", "OPEN": "9. Consumo, Lujo & Viajes",
    "QSR": "9. Consumo, Lujo & Viajes", "RACE": "9. Consumo, Lujo & Viajes",
    "TGT": "9. Consumo, Lujo & Viajes", "TSLA": "9. Consumo, Lujo & Viajes",
    "WMT": "9. Consumo, Lujo & Viajes", "LOW": "9. Consumo, Lujo & Viajes",
    "MCD": "9. Consumo, Lujo & Viajes", "CMG": "9. Consumo, Lujo & Viajes",
    "TJX": "9. Consumo, Lujo & Viajes", "PG": "9. Consumo, Lujo & Viajes",
    "KO": "9. Consumo, Lujo & Viajes", "PEP": "9. Consumo, Lujo & Viajes",
    "MDLZ": "9. Consumo, Lujo & Viajes", "KHC": "9. Consumo, Lujo & Viajes",
    "CPB": "9. Consumo, Lujo & Viajes", "GIS": "9. Consumo, Lujo & Viajes",
    "KR": "9. Consumo, Lujo & Viajes", "ACI": "9. Consumo, Lujo & Viajes",
    "RMS.PA": "9. Consumo, Lujo & Viajes", "CFR.SW": "9. Consumo, Lujo & Viajes",
    "KER.PA": "9. Consumo, Lujo & Viajes", "TPR": "9. Consumo, Lujo & Viajes",
    "CPRI": "9. Consumo, Lujo & Viajes", "LYV": "9. Consumo, Lujo & Viajes",
    "TKO": "9. Consumo, Lujo & Viajes", "FWONK": "9. Consumo, Lujo & Viajes",
    "MSGS": "9. Consumo, Lujo & Viajes", "DIS": "9. Consumo, Lujo & Viajes",
    "MAR": "9. Consumo, Lujo & Viajes", "HLT": "9. Consumo, Lujo & Viajes",
    "RCL": "9. Consumo, Lujo & Viajes", "CCL": "9. Consumo, Lujo & Viajes",
    "DAL": "9. Consumo, Lujo & Viajes", "UAL": "9. Consumo, Lujo & Viajes",
    "ITX.MC": "9. Consumo, Lujo & Viajes", "9983.T": "9. Consumo, Lujo & Viajes",
    "ROST": "9. Consumo, Lujo & Viajes", "ONON": "9. Consumo, Lujo & Viajes",
    "AS": "9. Consumo, Lujo & Viajes", "NKE": "9. Consumo, Lujo & Viajes",
    "ADS.DE": "9. Consumo, Lujo & Viajes", "MC.PA": "9. Consumo, Lujo & Viajes",
    "PM": "9. Consumo, Lujo & Viajes", "MO": "9. Consumo, Lujo & Viajes",
    "BTI": "9. Consumo, Lujo & Viajes", "DEO": "9. Consumo, Lujo & Viajes",
    "STZ": "9. Consumo, Lujo & Viajes", "BUD": "9. Consumo, Lujo & Viajes",
    "BF.B": "9. Consumo, Lujo & Viajes", "LVS": "9. Consumo, Lujo & Viajes",
    "WYNN": "9. Consumo, Lujo & Viajes", "VOLARA.MX": "9. Consumo, Lujo & Viajes",
    "GRUMAB.MX": "9. Consumo, Lujo & Viajes", "LIVEPOLC-1.MX": "9. Consumo, Lujo & Viajes",
    "ALSEA.MX": "9. Consumo, Lujo & Viajes", "FEMSAUBD.MX": "9. Consumo, Lujo & Viajes",
    "WALMEX.MX": "9. Consumo, Lujo & Viajes", "LEAT": "9. Consumo, Lujo & Viajes",

    # 10. Industria, Materiales & Defensivos
    "BHP": "10. Industria, Materiales & Defensivos", "RIO": "10. Industria, Materiales & Defensivos",
    "APD": "10. Industria, Materiales & Defensivos", "AI.PA": "10. Industria, Materiales & Defensivos",
    "DD": "10. Industria, Materiales & Defensivos", "DOW": "10. Industria, Materiales & Defensivos",
    "ALB": "10. Industria, Materiales & Defensivos", "BLDR": "10. Industria, Materiales & Defensivos",
    "UNP": "10. Industria, Materiales & Defensivos", "CAT": "10. Industria, Materiales & Defensivos",
    "CPRT": "10. Industria, Materiales & Defensivos", "CVX": "10. Industria, Materiales & Defensivos",
    "DE": "10. Industria, Materiales & Defensivos", "EC": "10. Industria, Materiales & Defensivos",
    "ENB": "10. Industria, Materiales & Defensivos", "FCX": "10. Industria, Materiales & Defensivos",
    "FIX": "10. Industria, Materiales & Defensivos", "GHM": "10. Industria, Materiales & Defensivos",
    "GLW": "10. Industria, Materiales & Defensivos", "GNRC": "10. Industria, Materiales & Defensivos",
    "GOLD": "10. Industria, Materiales & Defensivos", "HON": "10. Industria, Materiales & Defensivos",
    "LECO": "10. Industria, Materiales & Defensivos", "LIN": "10. Industria, Materiales & Defensivos",
    "MP": "10. Industria, Materiales & Defensivos", "O": "10. Industria, Materiales & Defensivos",
    "OII": "10. Industria, Materiales & Defensivos", "SCCO": "10. Industria, Materiales & Defensivos",
    "TECK": "10. Industria, Materiales & Defensivos", "TMC": "10. Industria, Materiales & Defensivos",
    "TMQ": "10. Industria, Materiales & Defensivos", "TPL": "10. Industria, Materiales & Defensivos",
    "UAMY": "10. Industria, Materiales & Defensivos", "URI": "10. Industria, Materiales & Defensivos",
    "USAR": "10. Industria, Materiales & Defensivos", "WM": "10. Industria, Materiales & Defensivos",
    "XOM": "10. Industria, Materiales & Defensivos", "RSG": "10. Industria, Materiales & Defensivos",
    "WCN": "10. Industria, Materiales & Defensivos", "SCI": "10. Industria, Materiales & Defensivos",
    "CSV": "10. Industria, Materiales & Defensivos", "MATW": "10. Industria, Materiales & Defensivos",
    "ROL": "10. Industria, Materiales & Defensivos", "RTO": "10. Industria, Materiales & Defensivos",
    "CTAS": "10. Industria, Materiales & Defensivos", "UNF": "10. Industria, Materiales & Defensivos",
    "AWK": "10. Industria, Materiales & Defensivos", "WTRG": "10. Industria, Materiales & Defensivos",
    "CWT": "10. Industria, Materiales & Defensivos", "NTR": "10. Industria, Materiales & Defensivos",
    "MOS": "10. Industria, Materiales & Defensivos", "CF": "10. Industria, Materiales & Defensivos",
    "ADM": "10. Industria, Materiales & Defensivos", "BG": "10. Industria, Materiales & Defensivos",
    "TSN": "10. Industria, Materiales & Defensivos", "WY": "10. Industria, Materiales & Defensivos",
    "RYN": "10. Industria, Materiales & Defensivos", "VICI": "10. Industria, Materiales & Defensivos",
    "PAC": "10. Industria, Materiales & Defensivos", "OMAB": "10. Industria, Materiales & Defensivos",
    "AENA.MC": "10. Industria, Materiales & Defensivos", "EPD": "10. Industria, Materiales & Defensivos",
    "KMI": "10. Industria, Materiales & Defensivos", "IAM": "10. Industria, Materiales & Defensivos",
    "TPC": "10. Industria, Materiales & Defensivos", "PPIH": "10. Industria, Materiales & Defensivos",
    "SIF": "10. Industria, Materiales & Defensivos", "BRM.V": "10. Industria, Materiales & Defensivos",
    "RELL": "10. Industria, Materiales & Defensivos", "MUEL": "10. Industria, Materiales & Defensivos",
    "PINFRA.MX": "10. Industria, Materiales & Defensivos", "ORBIA.MX": "10. Industria, Materiales & Defensivos",
    "GMEXICOB.MX": "10. Industria, Materiales & Defensivos", "ASURB.MX": "10. Industria, Materiales & Defensivos",
    "GCC.MX": "10. Industria, Materiales & Defensivos", "VESTA.MX": "10. Industria, Materiales & Defensivos",
    "VIST": "10. Industria, Materiales & Defensivos", "GLD": "10. Industria, Materiales & Defensivos",
    "USO": "10. Industria, Materiales & Defensivos", "NEM": "10. Industria, Materiales & Defensivos",
    "AEM": "10. Industria, Materiales & Defensivos", "FNV": "10. Industria, Materiales & Defensivos",
    "WPM": "10. Industria, Materiales & Defensivos",
}

COLORES_CATEGORIA = {
    "1. Semis & Hardware IA": "#00E5FF",
    "2. Software, Cloud & Ciberseguridad": "#7C4DFF",
    "3. Mega-Tech & Consumo Digital": "#2979FF",
    "4. Energía IA, Nuclear & Data Centers": "#FFEA00",
    "5. Espacio, Defensa & Robótica": "#FF6D00",
    "6. Cuántica & Frontera Tech": "#F50057",
    "7. Salud, Farma & Biotech": "#00E676",
    "8. Finanzas, FinTech & Cripto": "#FFD740",
    "9. Consumo, Lujo & Viajes": "#FF80AB",
    "10. Industria, Materiales & Defensivos": "#B0BEC5",
}

# ---------------------------------------------------------
# 2. UNIVERSO MAESTRO COMPLETO (SIN DUPLICADOS)
# ---------------------------------------------------------
UNIVERSO_RAW = [
    # Hyperscalers & Big Tech
    {"ticker": "NVDA", "nombre": "NVIDIA Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "MU", "nombre": "Micron Technology", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "AMD", "nombre": "Advanced Micro Devices", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "AVGO", "nombre": "Broadcom Inc.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "TSM", "nombre": "Taiwan Semiconductor (TSMC)", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "PLTR", "nombre": "Palantir Technologies", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "CRWD", "nombre": "CrowdStrike Holdings", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "NET", "nombre": "Cloudflare Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "APP", "nombre": "AppLovin Corp.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "HOOD", "nombre": "Robinhood Markets", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "VST", "nombre": "Vistra Corp.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "VRT", "nombre": "Vertiv Holdings", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "AMZN", "nombre": "Amazon.com Inc.", "sector": "Hyperscalers & Big Tech", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "META", "nombre": "Meta Platforms", "sector": "Hyperscalers & Big Tech", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "GOOG", "nombre": "Alphabet Inc. (Class C)", "sector": "Hyperscalers & Big Tech", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "GOOGL", "nombre": "Alphabet Inc. (Class A)", "sector": "Hyperscalers & Big Tech", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "MSFT", "nombre": "Microsoft Corp.", "sector": "Hyperscalers & Big Tech", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "AAPL", "nombre": "Apple Inc.", "sector": "Hyperscalers & Big Tech", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "BABA", "nombre": "Alibaba Group", "sector": "Hyperscalers & Big Tech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},

    # AI Compute, Semis & Hardware (base + ampliación)
    {"ticker": "AAOI", "nombre": "Applied Optoelectronics", "sector": "AI Compute & Semis", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "ADI", "nombre": "Analog Devices", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ALAB", "nombre": "Astera Labs", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ALMU", "nombre": "Aeluma Inc.", "sector": "AI Compute & Semis", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "AMAT", "nombre": "Applied Materials", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "AMKR", "nombre": "Amkor Technology", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ARM", "nombre": "ARM Holdings", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "ASML", "nombre": "ASML Holding", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "AXTI", "nombre": "AXT Inc.", "sector": "AI Compute & Semis", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "CDNS", "nombre": "Cadence Design Systems", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "COHR", "nombre": "Coherent Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CRDO", "nombre": "Credo Technology", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "GFS", "nombre": "GlobalFoundries", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "INTC", "nombre": "Intel Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "KLAC", "nombre": "KLA Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "LASR", "nombre": "nLIGHT Inc.", "sector": "AI Compute & Semis", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "LITE", "nombre": "Lumentum Holdings", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "LRCX", "nombre": "Lam Research", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "LSCC", "nombre": "Lattice Semiconductor", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MCHP", "nombre": "Microchip Technology", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MRVL", "nombre": "Marvell Technology", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "MTSI", "nombre": "MACOM Technology Solutions", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "NVTS", "nombre": "Navitas Semiconductor", "sector": "AI Compute & Semis", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "NXPI", "nombre": "NXP Semiconductors", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ONTO", "nombre": "Onto Innovation", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "POET", "nombre": "POET Technologies", "sector": "AI Compute & Semis", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "QCOM", "nombre": "Qualcomm Inc.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "RMBS", "nombre": "Rambus Inc.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SIMO", "nombre": "Silicon Motion", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SITM", "nombre": "SiTime Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SLAB", "nombre": "Silicon Laboratories", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SMCI", "nombre": "Super Micro Computer", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "SNPS", "nombre": "Synopsys Inc.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TER", "nombre": "Teradyne Inc.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TXN", "nombre": "Texas Instruments", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "VIAV", "nombre": "Viavi Solutions", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "VPG", "nombre": "Vishay Precision Group", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BHP", "nombre": "BHP Group", "sector": "AI Compute & Semis", "arquetipo": "COMMODITY_MACRO", "sniper": "🟡 Amarillo"},
    {"ticker": "RIO", "nombre": "Rio Tinto Group", "sector": "AI Compute & Semis", "arquetipo": "COMMODITY_MACRO", "sniper": "🟡 Amarillo"},
    {"ticker": "UEC", "nombre": "Uranium Energy Corp.", "sector": "AI Compute & Semis", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "APD", "nombre": "Air Products and Chemicals", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "AI.PA", "nombre": "Air Liquide", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ENTG", "nombre": "Entegris Inc.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "DD", "nombre": "DuPont de Nemours", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "4186.T", "nombre": "Tokyo Ohka Kogyo", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "4004.T", "nombre": "Resonac Holdings", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "4063.T", "nombre": "Shin-Etsu Chemical", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "3436.T", "nombre": "SUMCO Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "6488.TWO", "nombre": "GlobalWafers Co.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SIE.DE", "nombre": "Siemens AG", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "7731.T", "nombre": "Nikon Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "7751.T", "nombre": "Canon Inc.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "8035.T", "nombre": "Tokyo Electron", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ASMI.AS", "nombre": "ASM International", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CAMT", "nombre": "Camtek Ltd.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "3661.TW", "nombre": "Alchip Technologies", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "005930.KS", "nombre": "Samsung Electronics", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "000660.KS", "nombre": "SK Hynix", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "STX", "nombre": "Seagate Technology", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "WDC", "nombre": "Western Digital", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SNDK", "nombre": "SanDisk Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "4062.T", "nombre": "Ibiden Co.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "3037.TW", "nombre": "Unimicron Technology", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BESI.AS", "nombre": "BE Semiconductor Industries", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ASX", "nombre": "ASE Technology Holding", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "APH", "nombre": "Amphenol Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "FN", "nombre": "Fabrinet", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CLS", "nombre": "Celestica Inc.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "JBL", "nombre": "Jabil Inc.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "6981.T", "nombre": "Murata Manufacturing", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "6762.T", "nombre": "TDK Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "DELL", "nombre": "Dell Technologies", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "HPE", "nombre": "Hewlett Packard Enterprise", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "2317.TW", "nombre": "Hon Hai Precision (Foxconn)", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "2382.TW", "nombre": "Quanta Computer", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "3231.TW", "nombre": "Wistron Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "6669.TW", "nombre": "Wiwynn Corp.", "sector": "AI Compute & Semis", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},

    # SaaS, Ciberseguridad, Datos & AI Platforms
    {"ticker": "ACN", "nombre": "Accenture plc", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ADBE", "nombre": "Adobe Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ADP", "nombre": "Automatic Data Processing", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ANET", "nombre": "Arista Networks", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "CRM", "nombre": "Salesforce Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CSCO", "nombre": "Cisco Systems", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CSU.TO", "nombre": "Constellation Software", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "DDOG", "nombre": "Datadog Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "DSY.PA", "nombre": "Dassault Systemes", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "FDS", "nombre": "FactSet Research Systems", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "FICO", "nombre": "Fair Isaac Corp.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "FRSH", "nombre": "Freshworks Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "FTNT", "nombre": "Fortinet Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "IBM", "nombre": "International Business Machines", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "INTU", "nombre": "Intuit Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "NOW", "nombre": "ServiceNow Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "OKTA", "nombre": "Okta Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ORCL", "nombre": "Oracle Corp.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "PANW", "nombre": "Palo Alto Networks", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "PATH", "nombre": "UiPath Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "PEGA", "nombre": "Pegasystems Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "PTC", "nombre": "PTC Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "RBLX", "nombre": "Roblox Corp.", "sector": "SaaS & Ciberseguridad", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "RDDT", "nombre": "Reddit Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "ROKU", "nombre": "Roku Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SHOP", "nombre": "Shopify Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SNOW", "nombre": "Snowflake Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SPOT", "nombre": "Spotify Technology", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TOST", "nombre": "Toast Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TTD", "nombre": "The Trade Desk", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "UI", "nombre": "Ubiquiti Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "VRSN", "nombre": "VeriSign Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "WDAY", "nombre": "Workday Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "WKL.AS", "nombre": "Wolters Kluwer", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ZETA", "nombre": "Zeta Global Holdings", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ZS", "nombre": "Zscaler Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "MDB", "nombre": "MongoDB Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ESTC", "nombre": "Elastic N.V.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CFLT", "nombre": "Confluent Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BIDU", "nombre": "Baidu Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SAP", "nombre": "SAP SE", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "DUOL", "nombre": "Duolingo Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "S", "nombre": "SentinelOne Inc.", "sector": "SaaS & Ciberseguridad", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴 Rojo"},
    {"ticker": "CYBR", "nombre": "CyberArk Software", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CHKP", "nombre": "Check Point Software", "sector": "SaaS & Ciberseguridad", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},

    # Energía AI, Enfriamiento, REITs, Nuclear & Nube
    {"ticker": "APLD", "nombre": "Applied Digital Corp.", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "BE", "nombre": "Bloom Energy", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "BWXT", "nombre": "BWX Technologies", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CCJ", "nombre": "Cameco Corp.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CEG", "nombre": "Constellation Energy", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CIFR", "nombre": "Cipher Mining", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "CLSK", "nombre": "CleanSpark Inc.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "ETN", "nombre": "Eaton Corp.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "FSLR", "nombre": "First Solar Inc.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "GEV", "nombre": "GE Vernova", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "IREN", "nombre": "Iris Energy", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "LEU", "nombre": "Centrus Energy", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LTBR", "nombre": "Lightbridge Corp.", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "NBIS", "nombre": "Nebius Group", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "NEE", "nombre": "NextEra Energy", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "NRG", "nombre": "NRG Energy", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "OKLO", "nombre": "Oklo Inc.", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "PWR", "nombre": "Quanta Services", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SMR", "nombre": "NuScale Power", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "SRE", "nombre": "Sempra", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "STRL", "nombre": "Sterling Infrastructure", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "UUUU", "nombre": "Energy Fuels Inc.", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "TLN", "nombre": "Talen Energy Corp.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ABBN.SW", "nombre": "ABB Ltd.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "HUBB", "nombre": "Hubbell Inc.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "POWL", "nombre": "Powell Industries", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "MOD", "nombre": "Modine Manufacturing", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "NVT", "nombre": "nVent Electric plc", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TT", "nombre": "Trane Technologies", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "JCI", "nombre": "Johnson Controls International", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CARR", "nombre": "Carrier Global Corp.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "EQIX", "nombre": "Equinix Inc.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "DLR", "nombre": "Digital Realty Trust", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "IRM", "nombre": "Iron Mountain Inc.", "sector": "Energía AI & Nuclear", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CORZ", "nombre": "Core Scientific Inc.", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "WULF", "nombre": "TeraWulf Inc.", "sector": "Energía AI & Nuclear", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},

    # Edge AI, Robótica, Defensa, Espacio & TechBio
    {"ticker": "ACHR", "nombre": "Archer Aviation", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "AEVA", "nombre": "Aeva Technologies", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "ARQQ", "nombre": "Arqit Quantum", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "ASTS", "nombre": "AST SpaceMobile", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "AVAV", "nombre": "AeroVironment Inc.", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CGNX", "nombre": "Cognex Corp.", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "GHM", "nombre": "Graham Corp.", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "GILT", "nombre": "Gilat Satellite Networks", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "IRDM", "nombre": "Iridium Communications", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "ISRG", "nombre": "Intuitive Surgical", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "LAZR", "nombre": "Luminar Technologies", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "LUNR", "nombre": "Intuitive Machines", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "OII", "nombre": "Oceaneering International", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ONDS", "nombre": "Ondas Holdings", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "OUST", "nombre": "Ouster Inc.", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "PL", "nombre": "Planet Labs PBC", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "RDW", "nombre": "Redwire Corp.", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "RKLB", "nombre": "Rocket Lab USA", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "ROK", "nombre": "Rockwell Automation", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SATS", "nombre": "EchoStar Corp.", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "SERV", "nombre": "Serve Robotics", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "SPIR", "nombre": "Spire Global", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "SYM", "nombre": "Symbotic Inc.", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "VSAT", "nombre": "Viasat Inc.", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ZBRA", "nombre": "Zebra Technologies", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "1810.HK", "nombre": "Xiaomi Corp.", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "HPQ", "nombre": "HP Inc.", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LNVGY", "nombre": "Lenovo Group", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "6954.T", "nombre": "FANUC Corp.", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "6506.T", "nombre": "Yaskawa Electric", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "6861.T", "nombre": "Keyence Corp.", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "HSAI", "nombre": "Hesai Group", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴 Rojo"},
    {"ticker": "RCAT", "nombre": "Red Cat Holdings", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "DRS", "nombre": "Leonardo DRS", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "BAH", "nombre": "Booz Allen Hamilton", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BBAI", "nombre": "BigBear.ai Holdings", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "LMT", "nombre": "Lockheed Martin", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MRCY", "nombre": "Mercury Systems", "sector": "Espacio & Robótica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BKSY", "nombre": "BlackSky Technology", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "MBLY", "nombre": "Mobileye Global", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴 Rojo"},
    {"ticker": "JOBY", "nombre": "Joby Aviation", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "UPST", "nombre": "Upstart Holdings", "sector": "Espacio & Robótica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},

    # Salud, GLP-1 & TechBio
    {"ticker": "ABBV", "nombre": "AbbVie Inc.", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "AMGN", "nombre": "Amgen Inc.", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BEAM", "nombre": "Beam Therapeutics", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "BMNR", "nombre": "Biomea Fusion", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "BSX", "nombre": "Boston Scientific", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CORT", "nombre": "Corcept Therapeutics", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CRSP", "nombre": "CRISPR Therapeutics", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "DHR", "nombre": "Danaher Corp.", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "GRAL", "nombre": "Grail Inc.", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "HIMS", "nombre": "Hims & Hers Health", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "INSM", "nombre": "Insmed Inc.", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "JNJ", "nombre": "Johnson & Johnson", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LLY", "nombre": "Eli Lilly and Co.", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "MDT", "nombre": "Medtronic plc", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MOH", "nombre": "Molina Healthcare", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MRNA", "nombre": "Moderna Inc.", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "NVO", "nombre": "Novo Nordisk", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "OMCL", "nombre": "Omnicell Inc.", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "OSCR", "nombre": "Oscar Health", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "PLSE", "nombre": "Pulse Biosciences", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "PRCT", "nombre": "PROCEPT BioRobotics", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "PRME", "nombre": "Prime Medicine", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "REGN", "nombre": "Regeneron Pharmaceuticals", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "RVMD", "nombre": "Revolution Medicines", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "RXRX", "nombre": "Recursion Pharmaceuticals", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "SYK", "nombre": "Stryker Corp.", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "TEM", "nombre": "Tempus AI", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "TWST", "nombre": "Twist Bioscience", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "UNH", "nombre": "UnitedHealth Group", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "UTHR", "nombre": "United Therapeutics", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "VRTX", "nombre": "Vertex Pharmaceuticals", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ZTS", "nombre": "Zoetis Inc.", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SDGR", "nombre": "Schrödinger Inc.", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴 Rojo"},
    {"ticker": "ABSI", "nombre": "Absci Corp.", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "ABCL", "nombre": "AbCellera Biologics", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "RLAY", "nombre": "Relay Therapeutics", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "GENB", "nombre": "Genmab / Biotech", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "IAM", "nombre": "IAMGOLD / Biotech", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "3696.HK", "nombre": "Health & Happiness / HK TechBio", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "2228.HK", "nombre": "Sino Biopharmaceutical", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "AZN", "nombre": "AstraZeneca plc", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ROG.SW", "nombre": "Roche Holding", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SNY", "nombre": "Sanofi", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "NTRA", "nombre": "Natera Inc.", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴 Rojo"},
    {"ticker": "GH", "nombre": "Guardant Health", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "EXAS", "nombre": "Exact Sciences", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴 Rojo"},
    {"ticker": "ILMN", "nombre": "Illumina Inc.", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "PACB", "nombre": "Pacific Biosciences", "sector": "Salud & Biomedicina", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "GEHC", "nombre": "GE HealthCare", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SHL.DE", "nombre": "Siemens Healthineers", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "DXCM", "nombre": "DexCom Inc.", "sector": "Salud & Biomedicina", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},

    # Cuántica y Sectores Futuristas
    {"ticker": "IONQ", "nombre": "IonQ Inc.", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "QBTS", "nombre": "D-Wave Quantum", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "RGTI", "nombre": "Rigetti Computing", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "KEYS", "nombre": "Keysight Technologies", "sector": "Computación Cuántica", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "FORM", "nombre": "FormFactor Inc.", "sector": "Computación Cuántica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LAES", "nombre": "SEALSQ Corp.", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "AMSC", "nombre": "American Superconductor", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴 Rojo"},
    {"ticker": "DNA", "nombre": "Ginkgo Bioworks", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "NTLA", "nombre": "Intellia Therapeutics", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "QS", "nombre": "QuantumScape Corp.", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "SLDP", "nombre": "Solid Power Inc.", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "ENVX", "nombre": "Enovix Corp.", "sector": "Computación Cuántica", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "DOW", "nombre": "Dow Inc.", "sector": "Computación Cuántica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ALB", "nombre": "Albemarle Corp.", "sector": "Computación Cuántica", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "ABT", "nombre": "Abbott Laboratories", "sector": "Computación Cuántica", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "BSY", "nombre": "Bentley Systems", "sector": "Computación Cuántica", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ADSK", "nombre": "Autodesk Inc.", "sector": "Computación Cuántica", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TRMB", "nombre": "Trimble Inc.", "sector": "Computación Cuántica", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},

    # Finanzas, Neobancos & FinTech
    {"ticker": "ADYEN.AS", "nombre": "Adyen N.V.", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "AX", "nombre": "Axos Financial", "sector": "Finanzas & FinTech", "arquetipo": "FINANCIALS", "sniper": "🟡 Amarillo"},
    {"ticker": "BAM", "nombre": "Brookfield Asset Management", "sector": "Finanzas & FinTech", "arquetipo": "FINANCIALS", "sniper": "🟢 Verde"},
    {"ticker": "BETR", "nombre": "Better Home & Finance", "sector": "Finanzas & FinTech", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "BLK", "nombre": "BlackRock Inc.", "sector": "Finanzas & FinTech", "arquetipo": "FINANCIALS", "sniper": "🟡 Amarillo"},
    {"ticker": "COIN", "nombre": "Coinbase Global", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "DLO", "nombre": "DLocal Limited", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "GS", "nombre": "Goldman Sachs Group", "sector": "Finanzas & FinTech", "arquetipo": "FINANCIALS", "sniper": "🟡 Amarillo"},
    {"ticker": "ICE", "nombre": "Intercontinental Exchange", "sector": "Finanzas & FinTech", "arquetipo": "FINANCIALS", "sniper": "🟢 Verde"},
    {"ticker": "JPM", "nombre": "JPMorgan Chase", "sector": "Finanzas & FinTech", "arquetipo": "FINANCIALS", "sniper": "🟡 Amarillo"},
    {"ticker": "MA", "nombre": "Mastercard Inc.", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "MCO", "nombre": "Moody's Corp.", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "MELI", "nombre": "MercadoLibre", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "NU", "nombre": "Nu Holdings (Nubank)", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "PGY", "nombre": "Pagaya Technologies", "sector": "Finanzas & FinTech", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "PYPL", "nombre": "PayPal Holdings", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SCHW", "nombre": "Charles Schwab Corp.", "sector": "Finanzas & FinTech", "arquetipo": "FINANCIALS", "sniper": "🟡 Amarillo"},
    {"ticker": "SOFI", "nombre": "SoFi Technologies", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SPGI", "nombre": "S&P Global Inc.", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "V", "nombre": "Visa Inc.", "sector": "Finanzas & FinTech", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},

    # Consumo Tradicional, Lujo, Viajes & Eventos
    {"ticker": "ABNB", "nombre": "Airbnb Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BKNG", "nombre": "Booking Holdings", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "BLDR", "nombre": "Builders FirstSource", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "COST", "nombre": "Costco Wholesale", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CPNG", "nombre": "Coupang Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "DECK", "nombre": "Deckers Outdoor", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "DPZ", "nombre": "Domino's Pizza", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "EXPE", "nombre": "Expedia Group", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "FOX", "nombre": "Fox Corp.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "GRMN", "nombre": "Garmin Ltd.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "HD", "nombre": "Home Depot", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LULU", "nombre": "Lululemon Athletica", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "MNST", "nombre": "Monster Beverage", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "NFLX", "nombre": "Netflix Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "OPEN", "nombre": "Opendoor Technologies", "sector": "Consumo & Lujo", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "QSR", "nombre": "Restaurant Brands International", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "RACE", "nombre": "Ferrari N.V.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SE", "nombre": "Sea Limited", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TGT", "nombre": "Target Corp.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "TSLA", "nombre": "Tesla Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "UBER", "nombre": "Uber Technologies", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "WMT", "nombre": "Walmart Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LOW", "nombre": "Lowe's Companies", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MCD", "nombre": "McDonald's Corp.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CMG", "nombre": "Chipotle Mexican Grill", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TJX", "nombre": "TJX Companies", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "UNP", "nombre": "Union Pacific Corp.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "PG", "nombre": "Procter & Gamble", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "KO", "nombre": "Coca-Cola Co.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "PEP", "nombre": "PepsiCo Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MDLZ", "nombre": "Mondelez International", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "KHC", "nombre": "Kraft Heinz Co.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "CPB", "nombre": "Campbell Soup Co.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "GIS", "nombre": "General Mills Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "KR", "nombre": "Kroger Co.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ACI", "nombre": "Albertsons Companies", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "RMS.PA", "nombre": "Hermès International", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "CFR.SW", "nombre": "Compagnie Financière Richemont", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "KER.PA", "nombre": "Kering SA", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "TPR", "nombre": "Tapestry Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CPRI", "nombre": "Capri Holdings", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "LYV", "nombre": "Live Nation Entertainment", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TKO", "nombre": "TKO Group Holdings", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "FWONK", "nombre": "Formula One Group", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "MSGS", "nombre": "Madison Square Garden Sports", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "DIS", "nombre": "Walt Disney Co.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MAR", "nombre": "Marriott International", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "HLT", "nombre": "Hilton Worldwide", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "RCL", "nombre": "Royal Caribbean Group", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CCL", "nombre": "Carnival Corp.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "DAL", "nombre": "Delta Air Lines", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "UAL", "nombre": "United Airlines Holdings", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ITX.MC", "nombre": "Industria de Diseño Textil (Inditex)", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "9983.T", "nombre": "Fast Retailing (Uniqlo)", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ROST", "nombre": "Ross Stores Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ONON", "nombre": "On Holding AG", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "AS", "nombre": "Amer Sports Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "NKE", "nombre": "Nike Inc.", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "ADS.DE", "nombre": "adidas AG", "sector": "Consumo & Lujo", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},

    # Industria, Infraestructura & Defensa
    {"ticker": "AXON", "nombre": "Axon Enterprise", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "BA", "nombre": "Boeing Co.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "CAT", "nombre": "Caterpillar Inc.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CPRT", "nombre": "Copart Inc.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "CVX", "nombre": "Chevron Corp.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "DE", "nombre": "Deere & Company", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "EC", "nombre": "Ecopetrol S.A.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "ENB", "nombre": "Enbridge Inc.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "FCX", "nombre": "Freeport-McMoRan", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "FIX", "nombre": "Comfort Systems USA", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "GD", "nombre": "General Dynamics", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "GE", "nombre": "GE Aerospace", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "GLW", "nombre": "Corning Inc.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "GNRC", "nombre": "Generac Holdings", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "GOLD", "nombre": "Barrick Gold Corp.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "HON", "nombre": "Honeywell International", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "HWM", "nombre": "Howmet Aerospace", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "KTOS", "nombre": "Kratos Defense & Security", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "LECO", "nombre": "Lincoln Electric", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LHX", "nombre": "L3Harris Technologies", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LIN", "nombre": "Linde plc", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MP", "nombre": "MP Materials", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "MVST", "nombre": "Microvast Holdings", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "NOC", "nombre": "Northrop Grumman", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "O", "nombre": "Realty Income Corp.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "OSS", "nombre": "One Stop Systems", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "RTX", "nombre": "RTX Corp.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SCCO", "nombre": "Southern Copper Corp.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "TDG", "nombre": "TransDigm Group", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TDY", "nombre": "Teledyne Technologies", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "TECK", "nombre": "Teck Resources", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "TMC", "nombre": "The Metals Company", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "TMQ", "nombre": "Trilogy Metals", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "TPL", "nombre": "Texas Pacific Land Corp.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "UAMY", "nombre": "United States Antimony", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "URI", "nombre": "United Rentals", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "USAR", "nombre": "USA Rare Earth", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "WM", "nombre": "Waste Management", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "XOM", "nombre": "Exxon Mobil Corp.", "sector": "Industria, Infraestructura & Defensa", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},

    # Descorrelacionados: Basura, Agua, Agro, Peajes & Energía/Real Estate Defensivo
    {"ticker": "RSG", "nombre": "Republic Services", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "WCN", "nombre": "Waste Connections", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SCI", "nombre": "Service Corp. International", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CSV", "nombre": "Carriage Services", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "MATW", "nombre": "Matthews International", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "ROL", "nombre": "Rollins Inc.", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "RTO", "nombre": "Rentokil Initial", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CTAS", "nombre": "Cintas Corp.", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "UNF", "nombre": "UniFirst Corp.", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "AWK", "nombre": "American Water Works", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "WTRG", "nombre": "Essential Utilities", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "CWT", "nombre": "California Water Service", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "NTR", "nombre": "Nutrien Ltd.", "sector": "Descorrelacionados & Defensivos", "arquetipo": "COMMODITY_MACRO", "sniper": "🟡 Amarillo"},
    {"ticker": "MOS", "nombre": "Mosaic Co.", "sector": "Descorrelacionados & Defensivos", "arquetipo": "COMMODITY_MACRO", "sniper": "🔴 Rojo"},
    {"ticker": "CF", "nombre": "CF Industries Holdings", "sector": "Descorrelacionados & Defensivos", "arquetipo": "COMMODITY_MACRO", "sniper": "🟡 Amarillo"},
    {"ticker": "ADM", "nombre": "Archer-Daniels-Midland", "sector": "Descorrelacionados & Defensivos", "arquetipo": "COMMODITY_MACRO", "sniper": "🟡 Amarillo"},
    {"ticker": "BG", "nombre": "Bunge Global", "sector": "Descorrelacionados & Defensivos", "arquetipo": "COMMODITY_MACRO", "sniper": "🟡 Amarillo"},
    {"ticker": "TSN", "nombre": "Tyson Foods", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "WY", "nombre": "Weyerhaeuser Co.", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "RYN", "nombre": "Rayonier Inc.", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "IDXX", "nombre": "IDEXX Laboratories", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "PM", "nombre": "Philip Morris International", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "MO", "nombre": "Altria Group", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BTI", "nombre": "British American Tobacco", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "DEO", "nombre": "Diageo plc", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "STZ", "nombre": "Constellation Brands", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BUD", "nombre": "Anheuser-Busch InBev", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "BF.B", "nombre": "Brown-Forman Corp.", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "VICI", "nombre": "VICI Properties", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LVS", "nombre": "Las Vegas Sands", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "WYNN", "nombre": "Wynn Resorts", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "PAC", "nombre": "Grupo Aeroportuario del Pacífico", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "OMAB", "nombre": "Grupo Aeroportuario del Centro Norte", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "AENA.MC", "nombre": "Aena S.M.E.", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "EPD", "nombre": "Enterprise Products Partners", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "KMI", "nombre": "Kinder Morgan", "sector": "Descorrelacionados & Defensivos", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},

    # Microcaps & Small Caps
    {"ticker": "OPXS", "nombre": "Optex Systems", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TPC", "nombre": "Tutor Perini", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "PPIH", "nombre": "Perma-Pipe International", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ACFN", "nombre": "Acorn Energy", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ASYS", "nombre": "Amtech Systems", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "SIF", "nombre": "SIFCO Industries", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "PNG.V", "nombre": "Kraken Robotics", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "BRM.V", "nombre": "Biorem Inc.", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "III", "nombre": "Information Services Group", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "PTRN", "nombre": "Pattern Group", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SBC", "nombre": "SBC Medical Group", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "RELL", "nombre": "Richardson Electronics", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "QTRX", "nombre": "Quanterix Corp.", "sector": "Microcaps & Small Caps", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴 Rojo"},
    {"ticker": "MUEL", "nombre": "Paul Mueller Co.", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "LEAT", "nombre": "Leatt Corp.", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "HPS-A.TO", "nombre": "Hammond Power Solutions", "sector": "Microcaps & Small Caps", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "TGEN", "nombre": "Tecogen Inc.", "sector": "Microcaps & Small Caps", "arquetipo": "GROWTH_PRE_PROFIT", "sniper": "🔴 Rojo"},

    # Bolsa Mexicana (BMV)
    {"ticker": "VOLARA.MX", "nombre": "Volaris", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "PINFRA.MX", "nombre": "Pinfra", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "GRUMAB.MX", "nombre": "Gruma", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "LIVEPOLC-1.MX", "nombre": "El Puerto de Liverpool", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "ORBIA.MX", "nombre": "Orbia Advance Corp.", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🔴 Rojo"},
    {"ticker": "GMEXICOB.MX", "nombre": "Grupo México", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ASURB.MX", "nombre": "Grupo Aeroportuario del Sureste", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "GCC.MX", "nombre": "GCC (Grupo Cementos Chihuahua)", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "ALSEA.MX", "nombre": "Alsea", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "VESTA.MX", "nombre": "Corporación Inmobiliaria Vesta", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "GFNORTEO.MX", "nombre": "Grupo Financiero Banorte", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "FINANCIALS", "sniper": "🟢 Verde"},
    {"ticker": "GENTERA.MX", "nombre": "Gentera (Compartamos)", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "FINANCIALS", "sniper": "🟢 Verde"},
    {"ticker": "FEMSAUBD.MX", "nombre": "FEMSA", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "Q.MX", "nombre": "Quálitas Controladora", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "FINANCIALS", "sniper": "🟢 Verde"},
    {"ticker": "WALMEX.MX", "nombre": "Walmart de México", "sector": "Bolsa Mexicana (BMV)", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},

    # Internacionales (IBKR)
    {"ticker": "RHM.DE", "nombre": "Rheinmetall AG", "sector": "Internacionales (IBKR)", "arquetipo": "ESTANDAR", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "RR.L", "nombre": "Rolls-Royce Holdings", "sector": "Internacionales (IBKR)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "SU.PA", "nombre": "Schneider Electric", "sector": "Internacionales (IBKR)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "6857.T", "nombre": "Advantest Corp.", "sector": "Internacionales (IBKR)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "MC.PA", "nombre": "LVMH Moët Hennessy", "sector": "Internacionales (IBKR)", "arquetipo": "ESTANDAR", "sniper": "🟡 Amarillo"},
    {"ticker": "TOI.V", "nombre": "Topicus.com Inc.", "sector": "Internacionales (IBKR)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "VIST", "nombre": "Vista Energy", "sector": "Internacionales (IBKR)", "arquetipo": "ESTANDAR", "sniper": "🟢 Verde"},
    {"ticker": "IBN", "nombre": "ICICI Bank", "sector": "Internacionales (IBKR)", "arquetipo": "FINANCIALS", "sniper": "🟢 Verde"},

    # Criptoactivos
    {"ticker": "BTC-USD", "nombre": "Bitcoin Spot", "sector": "Criptoactivos", "arquetipo": "CRYPTO_CYCLE", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "ETH-USD", "nombre": "Ethereum Spot", "sector": "Criptoactivos", "arquetipo": "CRYPTO_CYCLE", "sniper": "🟢🟢 Muy Verde"},
    {"ticker": "SOL-USD", "nombre": "Solana Spot", "sector": "Criptoactivos", "arquetipo": "CRYPTO_CYCLE", "sniper": "🟢 Verde"},
    {"ticker": "MSTR", "nombre": "Strategy (MicroStrategy)", "sector": "Criptoactivos", "arquetipo": "CRYPTO_CYCLE", "sniper": "🔴 Rojo"},
    {"ticker": "MARA", "nombre": "MARA Holdings (Marathon)", "sector": "Criptoactivos", "arquetipo": "CRYPTO_CYCLE", "sniper": "🔴🔴 Muy Rojo"},
    {"ticker": "RIOT", "nombre": "Riot Platforms", "sector": "Criptoactivos", "arquetipo": "CRYPTO_CYCLE", "sniper": "🔴🔴 Muy Rojo"},

    # Commodities & Futuros
    {"ticker": "GLD", "nombre": "SPDR Gold Shares (Oro)", "sector": "Commodities & Futuros", "arquetipo": "COMMODITY_MACRO", "sniper": "🟡 Amarillo"},
    {"ticker": "USO", "nombre": "United States Oil Fund (Crudo)", "sector": "Commodities & Futuros", "arquetipo": "COMMODITY_MACRO", "sniper": "🔴 Rojo"},
    {"ticker": "NEM", "nombre": "Newmont Corp.", "sector": "Commodities & Futuros", "arquetipo": "COMMODITY_MACRO", "sniper": "🟡 Amarillo"},
    {"ticker": "AEM", "nombre": "Agnico Eagle Mines", "sector": "Commodities & Futuros", "arquetipo": "COMMODITY_MACRO", "sniper": "🟢 Verde"},
    {"ticker": "FNV", "nombre": "Franco-Nevada Corp.", "sector": "Commodities & Futuros", "arquetipo": "COMMODITY_MACRO", "sniper": "🟢 Verde"},
    {"ticker": "WPM", "nombre": "Wheaton Precious Metals", "sector": "Commodities & Futuros", "arquetipo": "COMMODITY_MACRO", "sniper": "🟢 Verde"},
]

_vistos = set()
UNIVERSO = []
for _item in UNIVERSO_RAW:
    if _item["ticker"] not in _vistos:
        _vistos.add(_item["ticker"])
        _item_opt = dict(_item)
        _item_opt["sector"] = MAPA_CATEGORIAS_OPTIMAS.get(
            _item["ticker"], "10. Industria, Materiales & Defensivos"
        )
        UNIVERSO.append(_item_opt)

# ---------------------------------------------------------
# 3. MOTOR DE EXTRACCIÓN ROBUSTO (BATCH PRECIOS + INFO CON REINTENTO)
# ---------------------------------------------------------
def obtener_info_segura(sym):
    for intento in range(2):
        try:
            time.sleep(random.uniform(0.12, 0.28))
            info = yf.Ticker(sym).info
            if info and len(info) > 5:
                return info
        except Exception:
            time.sleep(0.6 * (intento + 1))
    return {}

def procesar_ticker_con_hist(args):
    item, hist = args
    sym = item["ticker"]
    arq = item["arquetipo"]

    try:
        if hist is None or hist.empty or len(hist) < 25:
            return None

        close = hist["Close"].dropna()
        high = hist["High"].dropna()
        low = hist["Low"].dropna()
        if len(close) < 25:
            return None

        precio_actual = float(close.iloc[-1])
        chg_dia = float(((close.iloc[-1] - close.iloc[-2]) / close.iloc[-2]) * 100)
        chg_semana = float(((close.iloc[-1] - close.iloc[-6]) / close.iloc[-6]) * 100)
        chg_mes = float(((close.iloc[-1] - close.iloc[-22]) / close.iloc[-22]) * 100)

        max_365 = float(high.max())
        min_365 = float(low.min())
        dif_vs_max = ((precio_actual - max_365) / max_365) * 100
        dif_vs_min = ((precio_actual - min_365) / min_365) * 100
        upside_b1 = min(100.0, max(0.0, ((max_365 - precio_actual) / precio_actual) * 100))

        sma_20 = float(close.rolling(window=20).mean().iloc[-1])
        std_20 = float(close.rolling(window=20).std().iloc[-1])
        z_score_20d = ((precio_actual - sma_20) / std_20) if std_20 > 0 else 0.0

        if arq in ["CRYPTO_CYCLE", "COMMODITY_MACRO"] or "-USD" in sym:
            pe_actual, peg_ratio = np.nan, np.nan
            margen_op, crec_ventas, crec_eps = np.nan, np.nan, np.nan
            target_price = max_365 * 1.05
            upside_b2 = upside_b1
            upside_b3 = 15.0
            upside_b4 = 20.0
        else:
            info = obtener_info_segura(sym)
            pe_actual = info.get("forwardPE") or info.get("trailingPE")
            pe_actual = float(pe_actual) if pe_actual is not None and pe_actual > 0 else np.nan

            raw_margin = info.get("operatingMargins")
            margen_op = (float(raw_margin) * 100) if raw_margin is not None else np.nan

            raw_rev = info.get("revenueGrowth")
            crec_ventas = (float(raw_rev) * 100) if raw_rev is not None else np.nan

            raw_eps = info.get("earningsGrowth")
            if raw_eps is None:
                raw_eps = info.get("earningsQuarterlyGrowth")
            crec_eps = (float(raw_eps) * 100) if raw_eps is not None else np.nan

            peg_raw = info.get("pegRatio") or info.get("trailingPegRatio")
            if peg_raw is not None and peg_raw > 0:
                peg_ratio = float(peg_raw)
            elif pd.notna(pe_actual) and pd.notna(crec_eps) and crec_eps > 5:
                peg_ratio = pe_actual / crec_eps
            else:
                peg_ratio = np.nan

            target_raw = info.get("targetMeanPrice")
            target_price = float(target_raw) if target_raw is not None and target_raw > 0 else np.nan

            if pd.notna(pe_actual) and pe_actual > 0:
                upside_b2 = min(100.0, max(0.0, abs(dif_vs_max)))
            else:
                upside_b2 = 0.0

            upside_b3 = min(40.0, max(0.0, margen_op)) if pd.notna(margen_op) else 0.0

            crecs = [x for x in [crec_ventas, crec_eps] if pd.notna(x)]
            upside_b4 = min(100.0, max(0.0, float(np.mean(crecs)))) if crecs else 0.0

        upside_b5 = min(100.0, ((target_price - precio_actual) / precio_actual) * 100) if pd.notna(target_price) else np.nan
        b5_calc = max(0.0, upside_b5) if pd.notna(upside_b5) else 0.0

        score_total = (upside_b4 * 0.30) + (b5_calc * 0.25) + (upside_b3 * 0.20) + (upside_b2 * 0.15) + (upside_b1 * 0.10)

        return {
            "Ticker": sym,
            "Nombre": item["nombre"],
            "Sector": item["sector"],
            "Sniper_Score": item.get("sniper", "🟡 Amarillo"),
            "Score_Total_%": round(score_total, 2),
            "Precio_Actual": round(precio_actual, 2),
            "Chg_Dia_%": round(chg_dia, 2),
            "Chg_Semana_%": round(chg_semana, 2),
            "Chg_Mes_%": round(chg_mes, 2),
            "Z_Score_20D": round(z_score_20d, 2),
            "Max_365D": round(max_365, 2),
            "Min_365D": round(min_365, 2),
            "Dif_%_vs_Max": round(dif_vs_max, 2),
            "Dif_%_vs_Min": round(dif_vs_min, 2),
            "Upside_B1_%": round(upside_b1, 2),
            "PE_Actual": round(pe_actual, 2) if pd.notna(pe_actual) else np.nan,
            "PEG_Ratio": round(peg_ratio, 2) if pd.notna(peg_ratio) else np.nan,
            "Upside_B2_%": round(upside_b2, 2),
            "Margen_Op_%": round(margen_op, 2) if pd.notna(margen_op) else np.nan,
            "Upside_B3_%": round(upside_b3, 2),
            "Crec_EPS_%": round(crec_eps, 2) if pd.notna(crec_eps) else np.nan,
            "Crec_Ventas_%": round(crec_ventas, 2) if pd.notna(crec_ventas) else np.nan,
            "Upside_B4_%": round(upside_b4, 2),
            "Target_WallSt": round(target_price, 2) if pd.notna(target_price) else np.nan,
            "Upside_B5_%": round(upside_b5, 2) if pd.notna(upside_b5) else np.nan,
        }
    except Exception:
        return None

@st.cache_data(ttl=3600)
def cargar_datos_universo():
    tickers = [item["ticker"] for item in UNIVERSO]
    batch_data = yf.download(
        tickers=tickers,
        period="1y",
        group_by="ticker",
        threads=True,
        progress=False
    )

    tareas = []
    for item in UNIVERSO:
        sym = item["ticker"]
        try:
            hist_sym = batch_data[sym].dropna(how="all") if sym in batch_data.columns.get_level_values(0) else None
        except Exception:
            hist_sym = None
        tareas.append((item, hist_sym))

    with ThreadPoolExecutor(max_workers=3) as executor:
        resultados = list(executor.map(procesar_ticker_con_hist, tareas))

    filas = [r for r in resultados if r is not None]
    return pd.DataFrame(filas)

# ---------------------------------------------------------
# 3. MOTOR INTRADÍA PARA Z-SCORES DEL DÍA (SIN PRIMERA MEDIA HORA)
# ---------------------------------------------------------
def normal_cdf(z: float) -> float:
    """Función de distribución acumulada normal estándar Φ(z)."""
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

def normal_pdf(z: float) -> float:
    """Densidad de probabilidad normal estándar φ(z) para ubicar puntos en la campana."""
    return (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * (z ** 2))

@st.cache_data(ttl=180)
def calcular_zscores_intradia_limpios():
    """
    Descarga velas de 5 minutos (5d para cubrir fines de semana/festivos),
    toma la última sesión activa de cada acción, descarta los primeros 30 minutos
    desde la apertura de esa sesión (ruido de subasta/apertura que sesga media y std)
    y calcula el Z-Score limpio respecto al VWAP intradía y su probabilidad asociada.
    """
    tickers = [item["ticker"] for item in UNIVERSO]
    meta_map = {item["ticker"]: item for item in UNIVERSO}

    data_5m = yf.download(
        tickers=tickers,
        period="5d",
        interval="5m",
        group_by="ticker",
        threads=True,
        progress=False,
        prepost=False
    )

    filas_z = []
    es_multi = isinstance(data_5m.columns, pd.MultiIndex)

    for sym in tickers:
        try:
            raw = data_5m[sym] if es_multi else data_5m
            if raw is None or raw.empty:
                continue

            cols = ["High", "Low", "Close", "Volume"]
            if any(c not in raw.columns for c in cols):
                continue

            df_s = raw[cols].dropna().copy()
            if df_s.empty:
                continue

            # Tomar la última sesión disponible para el instrumento
            ultima_fecha = df_s.index[-1].date()
            df_dia = df_s[df_s.index.date == ultima_fecha].copy()
            if len(df_dia) < 10:
                continue

            # Descartar la primera media hora desde la primera vela de la sesión
            inicio_sesion = df_dia.index[0]
            corte_ruido = inicio_sesion + pd.Timedelta(minutes=30)
            df_limpio = df_dia[df_dia.index >= corte_ruido].copy()

            # Si recién abrió el mercado y aún no pasan 30 min, exigir al menos 4 velas limpias
            if len(df_limpio) < 4:
                continue

            # VWAP limpio post-primera media hora (sin el sesgo de apertura)
            tp = (df_limpio["High"].astype(float) + df_limpio["Low"].astype(float) + df_limpio["Close"].astype(float)) / 3.0
            vol = df_limpio["Volume"].astype(float)
            vol_sum = float(vol.sum())

            if vol_sum > 0:
                vwap_limpio = (tp * vol).cumsum() / vol.cumsum().replace(0, np.nan)
                media_ref = float(vwap_limpio.iloc[-1])
                desviaciones = df_limpio["Close"].astype(float) - vwap_limpio
            else:
                # Respaldo para activos sin volumen reportado en 5m (ej. algunos índices/FX)
                media_ref = float(df_limpio["Close"].astype(float).mean())
                desviaciones = df_limpio["Close"].astype(float) - media_ref

            std_limpia = float(desviaciones.std())
            precio_ult = float(df_limpio["Close"].iloc[-1])

            if std_limpia <= 0 or pd.isna(std_limpia) or pd.isna(media_ref):
                continue

            z_val = (precio_ult - media_ref) / std_limpia
            prob_acum = normal_cdf(z_val) * 100.0  # Percentil acumulado Φ(Z)

            filas_z.append({
                "Acción": sym,
                "Sector": meta_map[sym]["sector"],
                "Zscore": round(float(z_val), 2),
                "Probabilidad Asociada (%)": round(float(prob_acum), 2),
                "Densidad_Y": normal_pdf(float(z_val)),
                "Nombre": meta_map[sym]["nombre"],
                "Precio": round(precio_ult, 2),
                "Sesión": str(ultima_fecha),
            })
        except Exception:
            continue

    df_z = pd.DataFrame(filas_z)
    if not df_z.empty:
        df_z = df_z.sort_values(by="Zscore", ascending=True).reset_index(drop=True)
    return df_z

# ---------------------------------------------------------
# CABECERA PRINCIPAL
# ---------------------------------------------------------
st.title("🏛️ TABLERO MÁXIMO | SNIPER & COCKPIT TOTAL")
st.caption(f"Universo activo: {len(UNIVERSO)} instrumentos | Detección Cuantitativa, Sniper, Microcaps, BMV & Internacionales IBKR")

with st.spinner("Descargando precios en bloque y fundamentales actualizados (caché 1 hora)..."):
    df_raw = cargar_datos_universo()

COLUMN_CONFIG_IPAD = {
    "Ticker": st.column_config.TextColumn("Ticker", pinned=True, width="small"),
    "Score_Total_%": st.column_config.NumberColumn("Score %", format="%.2f%%"),
    "Precio_Actual": st.column_config.NumberColumn("Precio", format="$%.2f"),
    "Z_Score_20D": st.column_config.NumberColumn("Z-Score", format="%.2f"),
    "PE_Actual": st.column_config.NumberColumn("P/E", format="%.1f"),
    "PEG_Ratio": st.column_config.NumberColumn("PEG", format="%.2f"),
    "Margen_Op_%": st.column_config.NumberColumn("Margen Op%", format="%.1f%%"),
    "Target_WallSt": st.column_config.NumberColumn("Target WS", format="$%.2f"),
    "Upside_B5_%": st.column_config.NumberColumn("Upside WS%", format="%.1f%%"),
}

# ---------------------------------------------------------
# PESTAÑAS DEL DASHBOARD
# ---------------------------------------------------------
tab_zscores, tab_triggers, tab1, tab2, tab3 = st.tabs([
    "📊 Zscores del día",
    "🎯 SEÑALES DE COMPRA (TRIGGERS)",
    "⚡ Mega-Grid Base",
    "🧮 Calculadora de Retorno",
    "📚 Metodología"
])

# ---------------------------------------------------------
# NUEVA PESTAÑA: ZSCORES DEL DÍA + CAMPANA DE GAUSS INTERACTIVA
# ---------------------------------------------------------
with tab_zscores:
    col_z_hdr1, col_z_hdr2 = st.columns([3, 1])
    with col_z_hdr1:
        st.header("📊 Zscores del día & Rotación de Categorías (Sin ruido inicial)")
        st.caption("Cálculo intradía (velas 5m) excluyendo los primeros 30 minutos de apertura para eliminar el sesgo en media y desviación estándar.")
    with col_z_hdr2:
        if st.button("🔄 Refrescar Z-Scores ahora", use_container_width=True):
            calcular_zscores_intradia_limpios.clear()
            st.rerun()

    with st.spinner("Calculando Z-Scores intradía limpios (excluyendo primera media hora)..."):
        df_z_dia = calcular_zscores_intradia_limpios()

    if df_z_dia.empty:
        st.warning("Aún no hay suficientes velas intradía posteriores a los primeros 30 minutos de apertura para calcular Z-Scores.")
    else:
        # -----------------------------------------------------
        # BLOQUE A: CAMPANA DE GAUSS DE CATEGORÍAS (FLUJO DE CAPITAL & PAIRS)
        # -----------------------------------------------------
        st.subheader("🧭 Campana de Gauss por Categoría (Fuerza Relativa & Rotación Macro)")
        st.caption("Cada nodo muestra el Z-Score promedio de la categoría. Úsalo para detectar de dónde sale el capital y hacia dónde entra (Pairs Trading entre categorías).")

        df_cat = (
            df_z_dia.groupby("Sector", as_index=False)
            .agg(
                Zscore_Cat=("Zscore", "mean"),
                Acciones_Activas=("Acción", "count"),
                Top_Lider=("Acción", lambda s: s.iloc[np.argmax(df_z_dia.loc[s.index, "Zscore"].values)]),
                Top_Rezagada=("Acción", lambda s: s.iloc[np.argmin(df_z_dia.loc[s.index, "Zscore"].values)]),
            )
            .sort_values(by="Zscore_Cat", ascending=True)
            .reset_index(drop=True)
        )
        df_cat["Zscore_Cat"] = df_cat["Zscore_Cat"].round(2)
        df_cat["Prob_Cat_%"] = df_cat["Zscore_Cat"].apply(lambda z: round(normal_cdf(z) * 100.0, 2))
        df_cat["Densidad_Y"] = df_cat["Zscore_Cat"].apply(normal_pdf)
        df_cat["Etiqueta_Corta"] = df_cat["Sector"].apply(lambda x: x.split(". ", 1)[-1])

        # Tarjeta automática de Spread Estadístico Máximo (Pairs Trading Inter-Categorías)
        if len(df_cat) >= 2:
            cat_debil = df_cat.iloc[0]
            cat_fuerte = df_cat.iloc[-1]
            spread_z = float(cat_fuerte["Zscore_Cat"] - cat_debil["Zscore_Cat"])
            st.markdown(f"""
            <div class="pair-card">
                <h4 style="margin:0 0 6px 0; color:#00E676;">⚖️ Spread Estadístico Máximo entre Categorías (ΔZ = {spread_z:.2f} σ)</h4>
                <p style="margin:0; font-size:15px;">
                    🟢 <b>Entrada de Capital (Líder):</b> {cat_fuerte['Sector']} (<b>Z = {cat_fuerte['Zscore_Cat']:+.2f}σ</b> | Ej: {cat_fuerte['Top_Lider']})<br>
                    🔴 <b>Salida de Capital (Rezagada):</b> {cat_debil['Sector']} (<b>Z = {cat_debil['Zscore_Cat']:+.2f}σ</b> | Ej: {cat_debil['Top_Rezagada']})
                </p>
            </div>
            """, unsafe_allow_html=True)

        z_min_cat = min(-3.2, float(df_cat["Zscore_Cat"].min()) - 0.4)
        z_max_cat = max(3.2, float(df_cat["Zscore_Cat"].max()) + 0.4)
        x_curva_cat = np.linspace(z_min_cat, z_max_cat, 350)
        y_curva_cat = (1.0 / np.sqrt(2.0 * np.pi)) * np.exp(-0.5 * (x_curva_cat ** 2))

        fig_cat = go.Figure()
        fig_cat.add_trace(go.Scatter(
            x=x_curva_cat,
            y=y_curva_cat,
            mode="lines",
            line=dict(color="#00E676", width=2.5),
            fill="tozeroy",
            fillcolor="rgba(0, 230, 118, 0.10)",
            hoverinfo="skip"
        ))

        for z_ref, et_ref, col_ref in [
            (-2.0, "-2σ", "rgba(255, 82, 82, 0.50)"),
            (-1.0, "-1σ", "rgba(255, 193, 7, 0.30)"),
            (0.0, "μ (0)", "rgba(255, 255, 255, 0.35)"),
            (1.0, "+1σ", "rgba(255, 193, 7, 0.30)"),
            (2.0, "+2σ", "rgba(0, 230, 118, 0.50)"),
        ]:
            fig_cat.add_vline(x=z_ref, line_dash="dash", line_color=col_ref, annotation_text=et_ref, annotation_position="top")

        fig_cat.add_trace(go.Scatter(
            x=df_cat["Zscore_Cat"],
            y=df_cat["Densidad_Y"],
            mode="markers+text",
            text=df_cat["Etiqueta_Corta"],
            textposition="top center",
            textfont=dict(size=11, color="#FFFFFF"),
            customdata=np.stack([
                df_cat["Sector"],
                df_cat["Prob_Cat_%"],
                df_cat["Acciones_Activas"],
                df_cat["Top_Lider"],
                df_cat["Top_Rezagada"],
            ], axis=-1),
            marker=dict(
                size=16,
                color=[COLORES_CATEGORIA.get(s, "#4FC3F7") for s in df_cat["Sector"]],
                line=dict(width=2, color="#FFFFFF"),
            ),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Z-Score Promedio: <b>%{x:+.2f}σ</b><br>"
                "Probabilidad Acumulada: <b>%{customdata[1]:.2f}%</b><br>"
                "Acciones activas: %{customdata[2]}<br>"
                "Más fuerte: %{customdata[3]} | Más débil: %{customdata[4]}"
                "<extra></extra>"
            )
        ))

        fig_cat.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0E1117",
            plot_bgcolor="#131722",
            height=390,
            margin=dict(l=20, r=20, t=35, b=20),
            xaxis_title="Z-Score Promedio de la Categoría (Fuerza Relativa Intradía)",
            yaxis_title="Densidad f(Z)",
            showlegend=False,
            clickmode="event+select"
        )

        ev_cat = st.plotly_chart(
            fig_cat,
            use_container_width=True,
            on_select="rerun",
            selection_mode="points",
            key="gauss_categorias_chart"
        )

        pts_cat = []
        if ev_cat and isinstance(ev_cat, dict):
            pts_cat = ev_cat.get("selection", {}).get("points", [])
        elif hasattr(ev_cat, "selection"):
            pts_cat = ev_cat.selection.get("points", [])

        if pts_cat:
            cd_c = pts_cat[0].get("customdata", [])
            if len(cd_c) >= 5:
                st.markdown(f"""
                <div class="pair-card">
                    <h4 style="margin:0 0 6px 0; color:#00E676;">🧭 Categoría Seleccionada: <b>{cd_c[0]}</b></h4>
                    <p style="margin:0; font-size:15px;">
                        <b>Z-Score Promedio:</b> {pts_cat[0].get('x', 0):+.2f} σ &nbsp;|&nbsp;
                        <b>Probabilidad Asociada:</b> {cd_c[1]:.2f}% &nbsp;|&nbsp;
                        <b>Líder:</b> {cd_c[3]} &nbsp;|&nbsp;
                        <b>Rezagada:</b> {cd_c[4]}
                    </p>
                </div>
                """, unsafe_allow_html=True)

        st.divider()

        # -----------------------------------------------------
        # BLOQUE B: CAMPANA DE GAUSS DE ACCIONES CON FILTRO POR CATEGORÍA
        # -----------------------------------------------------
        st.subheader("🔔 Campana de Gauss de Acciones (Con Filtro de Categoría Anti-Correlación)")
        categorias_unicas = sorted(df_z_dia["Sector"].unique())
        cats_seleccionadas = st.multiselect(
            "Filtrar por Categoría (selecciona una o varias para limpiar puntos y evitar repetir trades del mismo sector):",
            options=categorias_unicas,
            default=categorias_unicas,
            key="filtro_cat_gauss_acciones"
        )

        df_z_filtrado = df_z_dia[df_z_dia["Sector"].isin(cats_seleccionadas)].copy()

        if df_z_filtrado.empty:
            st.info("Selecciona al menos una categoría en el filtro superior.")
        else:
            z_min_plot = min(-3.8, float(df_z_filtrado["Zscore"].min()) - 0.3)
            z_max_plot = max(3.8, float(df_z_filtrado["Zscore"].max()) + 0.3)
            x_curva = np.linspace(z_min_plot, z_max_plot, 400)
            y_curva = (1.0 / np.sqrt(2.0 * np.pi)) * np.exp(-0.5 * (x_curva ** 2))

            fig = go.Figure()

            # Curva teórica de Gauss
            fig.add_trace(go.Scatter(
                x=x_curva,
                y=y_curva,
                mode="lines",
                name="Distribución Normal N(0,1)",
                line=dict(color="#4FC3F7", width=2.5),
                fill="tozeroy",
                fillcolor="rgba(79, 195, 247, 0.10)",
                hoverinfo="skip"
            ))

            # Líneas guía de desviaciones estándar
            for z_ref, etiqueta_ref, color_ref in [
                (-2.0, "-2σ", "rgba(255, 82, 82, 0.55)"),
                (-1.0, "-1σ", "rgba(255, 193, 7, 0.35)"),
                (0.0, "μ (0)", "rgba(255, 255, 255, 0.35)"),
                (1.0, "+1σ", "rgba(255, 193, 7, 0.35)"),
                (2.0, "+2σ", "rgba(76, 175, 80, 0.55)"),
            ]:
                fig.add_vline(
                    x=z_ref,
                    line_dash="dash",
                    line_color=color_ref,
                    annotation_text=etiqueta_ref,
                    annotation_position="top"
                )

            # Trazar una serie por categoría para colores claros y leyenda interactiva
            for cat_nombre in sorted(df_z_filtrado["Sector"].unique()):
                sub = df_z_filtrado[df_z_filtrado["Sector"] == cat_nombre]
                fig.add_trace(go.Scatter(
                    x=sub["Zscore"],
                    y=sub["Densidad_Y"],
                    mode="markers",
                    name=cat_nombre.split(". ", 1)[-1],
                    customdata=np.stack([
                        sub["Acción"],
                        sub["Sector"],
                        sub["Probabilidad Asociada (%)"],
                        sub["Nombre"]
                    ], axis=-1),
                    marker=dict(
                        size=10,
                        color=COLORES_CATEGORIA.get(cat_nombre, "#4FC3F7"),
                        line=dict(width=1.1, color="#FFFFFF"),
                        opacity=0.92
                    ),
                    hovertemplate=(
                        "<b>%{customdata[0]}</b> (%{customdata[3]})<br>"
                        "Categoría: %{customdata[1]}<br>"
                        "Z-Score: <b>%{x:+.2f}</b><br>"
                        "Probabilidad Asociada: <b>%{customdata[2]:.2f}%</b>"
                        "<extra></extra>"
                    )
                ))

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="#0E1117",
                plot_bgcolor="#131722",
                height=440,
                margin=dict(l=20, r=20, t=35, b=20),
                xaxis_title="Valor Z (Desviaciones Estándar respecto al VWAP limpio post-apertura)",
                yaxis_title="Densidad de Probabilidad f(Z)",
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                clickmode="event+select"
            )

            evento_click = st.plotly_chart(
                fig,
                use_container_width=True,
                on_select="rerun",
                selection_mode="points",
                key="gauss_zscores_chart"
            )

            # Mostrar ficha inmediata si el usuario dio clic en algún punto de la campana
            puntos_sel = []
            if evento_click and isinstance(evento_click, dict):
                puntos_sel = evento_click.get("selection", {}).get("points", [])
            elif hasattr(evento_click, "selection"):
                puntos_sel = evento_click.selection.get("points", [])

            if puntos_sel:
                pt = puntos_sel[0]
                cd = pt.get("customdata", [])
                if len(cd) >= 4:
                    st.markdown(f"""
                    <div class="z-detail-card">
                        <h4 style="margin:0 0 6px 0; color:#4FC3F7;">📍 Acción Seleccionada en la Campana: <b>{cd[0]}</b> — {cd[3]}</h4>
                        <p style="margin:0; font-size:16px;">
                            <b>Valor Z:</b> {pt.get('x', 0):+.2f} σ &nbsp;|&nbsp;
                            <b>Probabilidad Asociada:</b> {cd[2]:.2f}% &nbsp;|&nbsp;
                            <b>Categoría:</b> {cd[1]}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

            # 2. Tabla Limpia de Exactamente 4 Columnas
            st.subheader("📋 Tabla de Zscores del día (4 Columnas)")
            tabla_4_cols = df_z_filtrado[["Acción", "Sector", "Zscore", "Probabilidad Asociada (%)"]].copy()
            st.dataframe(
                tabla_4_cols,
                use_container_width=True,
                height=550,
                hide_index=True,
                column_config={
                    "Acción": st.column_config.TextColumn("Acción", pinned=True),
                    "Sector": st.column_config.TextColumn("Categoría"),
                    "Zscore": st.column_config.NumberColumn("Zscore", format="%+.2f"),
                    "Probabilidad Asociada (%)": st.column_config.NumberColumn("Probabilidad Asociada (%)", format="%.2f%%"),
                }
            )

with tab_triggers:
    st.header("🚨 Filtro de Capitulación Dinámica (Z-Score)")
    st.markdown("Activos de Grado Institucional (**Verdes**) con anomalía de desviación estándar (**Z-Score <= -1.5**).")

    df_triggers = df_raw[
        (df_raw['Z_Score_20D'] <= -1.5) &
        (df_raw['Precio_Actual'] >= 5.0) &
        (df_raw['Sniper_Score'].str.contains('Verde', na=False))
    ].copy().sort_values(by='Z_Score_20D', ascending=True)

    if df_triggers.empty:
        st.success("✅ Mercado en Equilibrio: Ningún activo verde presenta hoy anomalías de pánico (Z <= -1.5).")
    else:
        for _, row in df_triggers.iterrows():
            upside_txt = f"+{row['Upside_B5_%']:.2f}%" if pd.notna(row['Upside_B5_%']) else "N/D"
            st.markdown(f"""
            <div class="trigger-card">
                <h3 style="margin-top:0;">{row['Ticker']} - {row['Nombre']} ({row['Sector']})</h3>
                <p style="font-size: 18px; margin-bottom: 5px;"><strong>Z-Score:</strong> <span style="color: #FF5252;">{row['Z_Score_20D']:.2f} σ</span></p>
                <p style="margin-bottom: 5px;"><strong>Precio:</strong> ${row['Precio_Actual']:.2f} | <strong>Día:</strong> {row['Chg_Dia_%']:.2f}% | <strong>Semana:</strong> {row['Chg_Semana_%']:.2f}%</p>
                <p style="margin-bottom: 0px;"><strong>Calidad:</strong> {row['Sniper_Score']} | <strong>Upside Analistas:</strong> {upside_txt}</p>
            </div>
            """, unsafe_allow_html=True)

        st.subheader("Datos Crudos de Anomalías")
        cols_trigger = ['Ticker', 'Sector', 'Sniper_Score', 'Z_Score_20D', 'Precio_Actual', 'Chg_Dia_%', 'Chg_Semana_%', 'PE_Actual', 'PEG_Ratio', 'Margen_Op_%', 'Upside_B5_%']
        st.dataframe(
            df_triggers[cols_trigger],
            use_container_width=True,
            hide_index=True,
            column_config=COLUMN_CONFIG_IPAD
        )

with tab1:
    st.sidebar.header("🕹️ Filtros del Tablero")
    sectores_disponibles = ["Todos"] + sorted(list(df_raw["Sector"].unique()))
    sector_sel = st.sidebar.selectbox("Filtrar por Sector:", sectores_disponibles)
    escalas_sniper = ["Todas", "🟢🟢 Muy Verde", "🟢 Verde", "🟡 Amarillo", "🔴 Rojo", "🔴🔴 Muy Rojo"]
    sniper_sel = st.sidebar.selectbox("Filtrar Calificación Sniper:", escalas_sniper)
    score_min = st.sidebar.slider("Score Upside Mínimo (%):", min_value=0.0, max_value=60.0, value=0.0, step=1.0)
    busqueda_ticker = st.sidebar.text_input("Buscar Ticker:", "").upper().strip()

    if st.sidebar.button("🔄 Actualizar Cotizaciones"):
        st.cache_data.clear()
        st.rerun()

    df_filtrado = df_raw.copy()
    if sector_sel != "Todos": df_filtrado = df_filtrado[df_filtrado["Sector"] == sector_sel]
    if sniper_sel != "Todas": df_filtrado = df_filtrado[df_filtrado["Sniper_Score"] == sniper_sel]
    if score_min > 0: df_filtrado = df_filtrado[df_filtrado["Score_Total_%"] >= score_min]
    if busqueda_ticker: df_filtrado = df_filtrado[df_filtrado["Ticker"].str.contains(busqueda_ticker)]

    df_filtrado = df_filtrado.sort_values(by="Score_Total_%", ascending=False).reset_index(drop=True)

    st.download_button(
        label="📥 Descargar Tablero Completo en CSV",
        data=df_filtrado.to_csv(index=False).encode('utf-8'),
        file_name=f"{datetime.today().strftime('%Y-%m-%dT%H-%M')}_export.csv",
        mime="text/csv",
        use_container_width=True
    )

    columnas_ordenadas = [
        "Ticker", "Nombre", "Sector", "Sniper_Score", "Score_Total_%",
        "Precio_Actual", "Chg_Dia_%", "Chg_Semana_%", "Chg_Mes_%", "Z_Score_20D",
        "Dif_%_vs_Max", "Dif_%_vs_Min", "Upside_B1_%",
        "PE_Actual", "PEG_Ratio", "Upside_B2_%",
        "Margen_Op_%", "Upside_B3_%",
        "Crec_EPS_%", "Crec_Ventas_%", "Upside_B4_%",
        "Target_WallSt", "Upside_B5_%"
    ]

    st.dataframe(
        df_filtrado[columnas_ordenadas],
        use_container_width=True,
        height=750,
        hide_index=True,
        column_config=COLUMN_CONFIG_IPAD
    )

with tab2:
    st.subheader("🧮 Calculadora de Retorno Proyectado")
    col_calc1, col_calc2 = st.columns([1, 1])

    with col_calc1:
        calc_ticker = st.selectbox("Ticker a Evaluar:", sorted(df_raw["Ticker"].unique()), index=0)
        datos_calc = df_raw[df_raw["Ticker"] == calc_ticker].iloc[0]
        p_actual = datos_calc["Precio_Actual"]
        score_pct = datos_calc["Score_Total_%"]

        monto_invertir = st.number_input("Monto:", min_value=10.0, max_value=10000000.0, value=1000.0, step=100.0)
        st.info(f"**Empresa:** {datos_calc['Nombre']}\n\n**Sector:** {datos_calc['Sector']}\n\n**Rating Sniper:** {datos_calc['Sniper_Score']}\n\n**Precio:** `${p_actual:,.2f}`")

    with col_calc2:
        precio_proyectado = p_actual * (1 + (score_pct / 100))
        ganancia_usd = monto_invertir * (score_pct / 100)
        capital_final = monto_invertir + ganancia_usd

        st.markdown(f"""
        <div class="calc-card">
            <h4 style="color: #4CAF50; margin-top: 0;">🎯 Proyección Cuantitativa</h4>
            <p style="font-size: 16px; margin-bottom: 5px;">• <b>Precio Actual:</b> ${p_actual:,.2f}</p>
            <p style="font-size: 18px; margin-bottom: 5px;">• <b>Precio Estimado:</b> <span style="color: #64B5F6; font-weight: bold;">${precio_proyectado:,.2f}</span></p>
            <hr style="border-color: #2B547E;">
            <p style="font-size: 20px; margin-bottom: 5px;">💵 <b>Ganancia Estimada:</b> <span style="color: #4CAF50; font-weight: bold;">+${ganancia_usd:,.2f} (+{score_pct:.2f}%)</span></p>
            <p style="font-size: 22px; margin-bottom: 0;">💼 <b>Capital Final:</b> <span style="color: #FFFFFF; font-weight: bold;">${capital_final:,.2f}</span></p>
        </div>
        """, unsafe_allow_html=True)

with tab3:
    st.subheader("📚 Metodología & Clasificación Sniper de 5 Escalas")
    st.markdown("""
    ### 🎯 Las 5 Escalas de Calidad para Capturar Rebotes (Sniper Trading)
    
- 🟢🟢 **Muy Verde (Élite Sniper):** Monopolios tecnológicos, hiperescaladores y hardware crítico con alta liquidez institucional y Beta > 2.0.
- 🟢 **Verde (Bueno para Rebotes):** Negocios de alta calidad con márgenes sólidos y beneficios consistentes.
- 🟡 **Amarillo (Neutral / Lento):** Compañías defensivas, financieras tradicionales o industriales pesadas.
- 🔴 **Rojo (Riesgo Estructural):** Empresas con problemas operativos, alta deuda, materias primas cíclicas o litigios.
- 🔴🔴 **Muy Rojo (Trampa de Caída / Extremo Riesgo):** Compañías sin beneficios (*pre-profit*), biotecnología en fase clínica o micro-caps especulativas.
    """)
