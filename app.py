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
    {"ticker": tk, "nombre": tk, "sector": cat, "arquetipo": "CRYPTO_CYCLE" if "-USD" in tk else "ESTANDAR", "sniper": "🟡 Amarillo"}
    for tk, cat in MAPA_CATEGORIAS_OPTIMAS.items()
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
# MOTOR INTRADÍA PARA Z-SCORES DEL DÍA (SIN PRIMERA MEDIA HORA)
# ---------------------------------------------------------
def normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))

def normal_pdf(z: float) -> float:
    return (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * (z ** 2))

@st.cache_data(ttl=180)
def calcular_zscores_intradia_limpios():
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

            ultima_fecha = df_s.index[-1].date()
            df_dia = df_s[df_s.index.date == ultima_fecha].copy()
            if len(df_dia) < 10:
                continue

            inicio_sesion = df_dia.index[0]
            corte_ruido = inicio_sesion + pd.Timedelta(minutes=30)
            df_limpio = df_dia[df_dia.index >= corte_ruido].copy()
            if len(df_limpio) < 4:
                continue

            tp = (df_limpio["High"].astype(float) + df_limpio["Low"].astype(float) + df_limpio["Close"].astype(float)) / 3.0
            vol = df_limpio["Volume"].astype(float)
            vol_sum = float(vol.sum())

            if vol_sum > 0:
                vwap_limpio = (tp * vol).cumsum() / vol.cumsum().replace(0, np.nan)
                media_ref = float(vwap_limpio.iloc[-1])
                desviaciones = df_limpio["Close"].astype(float) - vwap_limpio
            else:
                media_ref = float(df_limpio["Close"].astype(float).mean())
                desviaciones = df_limpio["Close"].astype(float) - media_ref

            std_limpia = float(desviaciones.std())
            precio_ult = float(df_limpio["Close"].iloc[-1])

            if std_limpia <= 0 or pd.isna(std_limpia) or pd.isna(media_ref):
                continue

            z_val = (precio_ult - media_ref) / std_limpia
            prob_acum = normal_cdf(z_val) * 100.0

            # Dirección y velocidad del Z-Score en los últimos 10 minutos (2 velas de 5m atrás)
            delta_z_10m = 0.0
            if len(df_limpio) >= 3:
                precio_hace_10m = float(df_limpio["Close"].iloc[-3])
                if vol_sum > 0:
                    media_hace_10m = float(vwap_limpio.iloc[-3])
                else:
                    media_hace_10m = float(df_limpio["Close"].iloc[:-2].astype(float).mean())
                if pd.notna(media_hace_10m):
                    z_hace_10m = (precio_hace_10m - media_hace_10m) / std_limpia
                    delta_z_10m = z_val - z_hace_10m

            if delta_z_10m >= 0.50:
                tendencia_z_10m = "↑↑↑"
            elif delta_z_10m >= 0.25:
                tendencia_z_10m = "↑↑"
            elif delta_z_10m >= 0.10:
                tendencia_z_10m = "↑"
            elif delta_z_10m <= -0.50:
                tendencia_z_10m = "↓↓↓"
            elif delta_z_10m <= -0.25:
                tendencia_z_10m = "↓↓"
            elif delta_z_10m <= -0.10:
                tendencia_z_10m = "↓"
            else:
                tendencia_z_10m = "—"

            filas_z.append({
                "Acción": sym,
                "Sector": meta_map[sym]["sector"],
                "Zscore": round(float(z_val), 2),
                "Tend. Z (10m)": tendencia_z_10m,
                "ΔZ 10m": round(float(delta_z_10m), 2),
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
# 4. CLASIFICACIÓN DE MERCADO Y CÁLCULO DINÁMICO IBKR TIERED
# ---------------------------------------------------------
SUFIJOS_NO_US = (
    ".MX", ".KS", ".TW", ".TWO", ".HK", ".T", ".DE", ".AS", ".PA", ".TO", ".V", ".L", ".SW"
)

OPCIONES_MODO_COMISION = [
    "Sin filtro (Todos)",
    "Óptimo IBKR (piso $0.70 RT · ≤ 100 acc.)",
    "Moderado (≤ $1.00 RT · aprox. ≥ $14 con $2K)",
    "Personalizado (máx. USD RT)",
]

def clasificar_mercado(ticker: str) -> str:
    """Clasifica el ticker en Cripto, No-US o US según sufijos."""
    t = str(ticker).upper().strip()
    if t.endswith("-USD"):
        return "Cripto"
    if any(t.endswith(suf) for suf in SUFIJOS_NO_US):
        return "No-US"
    return "US"

def agregar_metricas_comision(
    df: pd.DataFrame,
    col_ticker: str,
    col_precio: str,
    bala_usd: float,
    modo_comision: str,
    max_com_rt: float
) -> pd.DataFrame:
    """
    Calcula dinámicamente Mercado, Acciones_Bala, Capital_Real_USD,
    Com_RT_Est_USD, Com_RT_bps y Apta_Intradia sin alterar el universo base.
    """
    out = df.copy()
    if out.empty:
        for col in ["Mercado", "Acciones_Bala", "Capital_Real_USD", "Com_RT_Est_USD", "Com_RT_bps", "Apta_Intradia"]:
            out[col] = pd.Series(dtype="object" if col in ("Mercado", "Apta_Intradia") else "float64")
        return out

    out["Mercado"] = out[col_ticker].apply(clasificar_mercado)
    precio_num = pd.to_numeric(out[col_precio], errors="coerce")
    es_us_valido = (out["Mercado"] == "US") & (precio_num > 0) & (bala_usd > 0)

    acciones = np.where(es_us_valido, np.floor(bala_usd / precio_num), np.nan)
    out["Acciones_Bala"] = acciones

    cap_real = np.where(es_us_valido & (out["Acciones_Bala"] >= 1), out["Acciones_Bala"] * precio_num, np.nan)
    out["Capital_Real_USD"] = np.round(cap_real, 2)

    com_rt = np.where(
        es_us_valido & (out["Acciones_Bala"] >= 1),
        2.0 * np.maximum(0.35, out["Acciones_Bala"] * 0.0035),
        np.nan
    )
    out["Com_RT_Est_USD"] = np.round(com_rt, 2)

    com_bps = np.where(
        pd.notna(out["Com_RT_Est_USD"]) & pd.notna(out["Capital_Real_USD"]) & (out["Capital_Real_USD"] > 0),
        (out["Com_RT_Est_USD"] / out["Capital_Real_USD"]) * 10000.0,
        np.nan
    )
    out["Com_RT_bps"] = np.round(com_bps, 2)

    if modo_comision == OPCIONES_MODO_COMISION[0]:  # Sin filtro (Todos)
        out["Apta_Intradia"] = out["Acciones_Bala"].fillna(0) >= 1
    elif modo_comision == OPCIONES_MODO_COMISION[1]:  # Óptimo IBKR (<= 100 acc.)
        out["Apta_Intradia"] = (
            (out["Mercado"] == "US")
            & (out["Acciones_Bala"] >= 1)
            & (out["Acciones_Bala"] <= 100)
        )
    elif modo_comision == OPCIONES_MODO_COMISION[2]:  # Moderado (<= $1.00 RT)
        out["Apta_Intradia"] = (
            (out["Mercado"] == "US")
            & (out["Acciones_Bala"] >= 1)
            & (out["Com_RT_Est_USD"] <= 1.00)
        )
    else:  # Personalizado (<= max_com_rt)
        out["Apta_Intradia"] = (
            (out["Mercado"] == "US")
            & (out["Acciones_Bala"] >= 1)
            & (out["Com_RT_Est_USD"] <= max_com_rt)
        )

    out["Apta_Intradia"] = out["Apta_Intradia"].fillna(False).astype(bool)
    return out

def aplicar_filtro_comision(df_con_metricas: pd.DataFrame, modo_comision: str, activo_en_pagina: bool) -> pd.DataFrame:
    """Filtra únicamente la vista en pantalla cuando el filtro está activo en la página."""
    if not activo_en_pagina or modo_comision == OPCIONES_MODO_COMISION[0]:
        return df_con_metricas
    return df_con_metricas[df_con_metricas["Apta_Intradia"]].copy()

# ---------------------------------------------------------
# CABECERA PRINCIPAL
# ---------------------------------------------------------
st.title("🏛️ TABLERO MÁXIMO | SNIPER & COCKPIT TOTAL")
st.caption(f"Universo activo: {len(UNIVERSO)} instrumentos | Detección Cuantitativa, Sniper, Microcaps, BMV & Internacionales IBKR")

# ---------------------------------------------------------
# PANEL LATERAL COMPARTIDO: FILTRO DINÁMICO IBKR TIERED
# ---------------------------------------------------------
st.sidebar.header("💸 Filtro Comisiones IBKR (Tiered Cash)")
if "bala_intradia_usd" not in st.session_state:
    st.session_state["bala_intradia_usd"] = 2000
if "modo_comision_ibkr" not in st.session_state:
    st.session_state["modo_comision_ibkr"] = OPCIONES_MODO_COMISION[1]
if "max_com_rt_ibkr" not in st.session_state:
    st.session_state["max_com_rt_ibkr"] = 1.20
if "aplicar_filtro_com_en" not in st.session_state:
    st.session_state["aplicar_filtro_com_en"] = ["Z Scores del Día", "MegaGrid"]

bala_usd = st.sidebar.number_input(
    "Tamaño de Bala Intradía (USD):",
    min_value=500,
    value=int(st.session_state["bala_intradia_usd"]),
    step=500,
    key="bala_intradia_usd"
)

modo_comision = st.sidebar.selectbox(
    "Modo de Comisiones (Intradía):",
    options=OPCIONES_MODO_COMISION,
    index=OPCIONES_MODO_COMISION.index(st.session_state["modo_comision_ibkr"]),
    key="modo_comision_ibkr"
)

if modo_comision == OPCIONES_MODO_COMISION[3]:
    max_com_rt = st.sidebar.slider(
        "Comisión máx. Ida y Vuelta (USD RT):",
        min_value=0.70,
        max_value=3.00,
        value=float(st.session_state["max_com_rt_ibkr"]),
        step=0.10,
        key="max_com_rt_ibkr"
    )
else:
    max_com_rt = float(st.session_state["max_com_rt_ibkr"])

aplicar_en = st.sidebar.multiselect(
    "Aplicar filtro en:",
    options=["Z Scores del Día", "MegaGrid"],
    default=st.session_state["aplicar_filtro_com_en"],
    key="aplicar_filtro_com_en"
)

precio_min_optimo = bala_usd / 100.0
st.sidebar.caption(f"Piso óptimo $0.70 RT (≤ 100 acc.): **≥ ${precio_min_optimo:,.2f}** con bala de ${bala_usd:,.0f}")
st.sidebar.divider()

with st.spinner("Descargando precios en bloque y fundamentales actualizados (caché 1 hora)..."):
    df_raw = cargar_datos_universo()

COLUMN_CONFIG_IPAD = {
    "Ticker": st.column_config.TextColumn("Ticker", pinned=True, width="small"),
    "Mercado": st.column_config.TextColumn("Mercado", width="small"),
    "Score_Total_%": st.column_config.NumberColumn("Score %", format="%.2f%%"),
    "Precio_Actual": st.column_config.NumberColumn("Precio", format="$%.2f"),
    "Acciones_Bala": st.column_config.NumberColumn("Acciones_Bala", format="%d"),
    "Com_RT_Est_USD": st.column_config.NumberColumn("Com_RT_Est_USD", format="$%.2f"),
    "Com_RT_bps": st.column_config.NumberColumn("Com_RT_bps", format="%.1f bps"),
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
        # Enriquecer con columnas de Mercado y Comisiones IBKR (sin tocar el universo base)
        df_z_metricas = agregar_metricas_comision(
            df_z_dia, "Acción", "Precio", bala_usd, modo_comision, max_com_rt
        )
        total_z_us = int((df_z_metricas["Mercado"] == "US").sum())
        filtro_z_activo = "Z Scores del Día" in aplicar_en
        df_z_base_vista = aplicar_filtro_comision(df_z_metricas, modo_comision, filtro_z_activo)
        mostrados_z_us = int((df_z_base_vista["Mercado"] == "US").sum())

        st.caption(
            f"Mostrando **{mostrados_z_us} / {total_z_us}** tickers US (Z-Score) · "
            f"Piso óptimo $0.70 RT: **≥ ${precio_min_optimo:,.2f}** · "
            f"Filtro: **{modo_comision if filtro_z_activo else 'Desactivado en esta página'}** · "
            f"Bala: **${bala_usd:,.0f}**"
        )

        # -----------------------------------------------------
        # BLOQUE B: CAMPANA DE GAUSS DE ACCIONES CON FILTRO POR CATEGORÍA Y TICKERS
        # -----------------------------------------------------
        st.subheader("🔔 Campana de Gauss de Acciones (Con Filtro de Categoría & Comparador 1-2 Tickers)")
        col_f1, col_f2 = st.columns([2, 1])

        with col_f1:
            categorias_unicas = sorted(df_z_base_vista["Sector"].unique())
            cats_seleccionadas = st.multiselect(
                "Filtrar por Categoría (para limpiar puntos y evitar repetir trades correlacionados):",
                options=categorias_unicas,
                default=categorias_unicas,
                key="filtro_cat_gauss_acciones"
            )

        with col_f2:
            tickers_disponibles = sorted(df_z_base_vista["Acción"].unique())
            tickers_foco = st.multiselect(
                "🔍 Aislar / Comparar 1 o 2 Tickers (ej. META o META + GOOG):",
                options=tickers_disponibles,
                default=[],
                max_selections=2,
                key="filtro_tickers_foco_gauss"
            )

        if tickers_foco:
            df_z_filtrado = df_z_base_vista[df_z_base_vista["Acción"].isin(tickers_foco)].copy()
        else:
            df_z_filtrado = df_z_base_vista[df_z_base_vista["Sector"].isin(cats_seleccionadas)].copy()

        if df_z_filtrado.empty:
            st.info("Selecciona al menos una categoría o ticker en los filtros superiores.")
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
            modo_puntos = "markers+text" if tickers_foco else "markers"
            for cat_nombre in sorted(df_z_filtrado["Sector"].unique()):
                sub = df_z_filtrado[df_z_filtrado["Sector"] == cat_nombre]
                fig.add_trace(go.Scatter(
                    x=sub["Zscore"],
                    y=sub["Densidad_Y"],
                    mode=modo_puntos,
                    text=sub["Acción"] if tickers_foco else None,
                    textposition="top center",
                    textfont=dict(size=13, color="#FFFFFF"),
                    name=cat_nombre.split(". ", 1)[-1],
                    customdata=np.stack([
                        sub["Acción"],
                        sub["Sector"],
                        sub["Probabilidad Asociada (%)"],
                        sub["Nombre"],
                        sub["Tend. Z (10m)"],
                        sub["ΔZ 10m"]
                    ], axis=-1),
                    marker=dict(
                        size=15 if tickers_foco else 10,
                        color=COLORES_CATEGORIA.get(cat_nombre, "#4FC3F7"),
                        line=dict(width=1.5 if tickers_foco else 1.1, color="#FFFFFF"),
                        opacity=0.95
                    ),
                    hovertemplate=(
                        "<b>%{customdata[0]}</b> (%{customdata[3]})<br>"
                        "Categoría: %{customdata[1]}<br>"
                        "Z-Score: <b>%{x:+.2f}</b> | 10m: <b>%{customdata[4]} (%{customdata[5]:+.2f})</b><br>"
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
            # 2. Tabla de Zscores del día con columnas de comisión IBKR y Tendencia Z (10m)
            st.subheader("📋 Tabla de Zscores del día (con Comisiones IBKR)")
            cols_z_tabla = [
                "Acción", "Mercado", "Sector", "Zscore", "Tend. Z (10m)", "ΔZ 10m",
                "Probabilidad Asociada (%)", "Acciones_Bala", "Com_RT_Est_USD", "Com_RT_bps"
            ]
            tabla_z = df_z_filtrado[cols_z_tabla].copy()
            st.dataframe(
                tabla_z,
                use_container_width=True,
                height=550,
                hide_index=True,
                column_config={
                    "Acción": st.column_config.TextColumn("Acción", pinned=True),
                    "Mercado": st.column_config.TextColumn("Mercado", width="small"),
                    "Sector": st.column_config.TextColumn("Categoría"),
                    "Zscore": st.column_config.NumberColumn("Zscore", format="%+.2f"),
                    "Tend. Z (10m)": st.column_config.TextColumn("Tend. Z (10m)", width="small"),
                    "ΔZ 10m": st.column_config.NumberColumn("ΔZ 10m", format="%+.2f"),
                    "Probabilidad Asociada (%)": st.column_config.NumberColumn("Probabilidad Asociada (%)", format="%.2f%%"),
                    "Acciones_Bala": st.column_config.NumberColumn("Acciones_Bala", format="%d"),
                    "Com_RT_Est_USD": st.column_config.NumberColumn("Com_RT_Est_USD", format="$%.2f"),
                    "Com_RT_bps": st.column_config.NumberColumn("Com_RT_bps", format="%.1f bps"),
                }
            )
            st.download_button(
                label="📥 Descargar CSV Z-Scores (Vista filtrada con comisiones)",
                data=df_z_filtrado[cols_z_tabla + ["Capital_Real_USD", "Apta_Intradia"]].to_csv(index=False).encode("utf-8"),
                file_name=f"{datetime.today().strftime('%Y-%m-%dT%H-%M')}_zscores_ibkr.csv",
                mime="text/csv",
                use_container_width=True
            )
            st.caption("Comisión base estimada IBKR Tiered ($0.0035/acc., mín. $0.35/orden). No incluye pequeños cargos de bolsa, clearing o regulatorios (unos centavos extra en fills reales).")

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

    df_raw_metricas = agregar_metricas_comision(
        df_raw, "Ticker", "Precio_Actual", bala_usd, modo_comision, max_com_rt
    )
    total_mg_todos = len(df_raw_metricas)
    total_mg_us = int((df_raw_metricas["Mercado"] == "US").sum())
    filtro_mg_activo = "MegaGrid" in aplicar_en

    df_filtrado = aplicar_filtro_comision(df_raw_metricas, modo_comision, filtro_mg_activo)
    if sector_sel != "Todos": df_filtrado = df_filtrado[df_filtrado["Sector"] == sector_sel]
    if sniper_sel != "Todas": df_filtrado = df_filtrado[df_filtrado["Sniper_Score"] == sniper_sel]
    if score_min > 0: df_filtrado = df_filtrado[df_filtrado["Score_Total_%"] >= score_min]
    if busqueda_ticker: df_filtrado = df_filtrado[df_filtrado["Ticker"].str.contains(busqueda_ticker)]

    df_filtrado = df_filtrado.sort_values(by="Score_Total_%", ascending=False).reset_index(drop=True)
    mostrados_mg_us = int((df_filtrado["Mercado"] == "US").sum())

    st.caption(
        f"Mostrando **{mostrados_mg_us} / {total_mg_us}** tickers US (de **{total_mg_todos}** totales) · "
        f"Filtro: **{modo_comision if filtro_mg_activo else 'Desactivado en esta página'}** · "
        f"Bala: **${bala_usd:,.0f}** · Piso óptimo $0.70 RT: **≥ ${precio_min_optimo:,.2f}**"
    )

    st.download_button(
        label="📥 Descargar MegaGrid CSV (Vista filtrada con comisiones)",
        data=df_filtrado.to_csv(index=False).encode('utf-8'),
        file_name=f"{datetime.today().strftime('%Y-%m-%dT%H-%M')}_export_ibkr.csv",
        mime="text/csv",
        use_container_width=True
    )

    columnas_ordenadas = [
        "Ticker", "Mercado", "Nombre", "Sector", "Sniper_Score", "Score_Total_%",
        "Precio_Actual", "Acciones_Bala", "Com_RT_Est_USD", "Com_RT_bps",
        "Chg_Dia_%", "Chg_Semana_%", "Chg_Mes_%", "Z_Score_20D",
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
    st.caption("Comisión base estimada IBKR Tiered ($0.0035/acc., mín. $0.35/orden). No incluye pequeños cargos de bolsa, clearing o regulatorios (unos centavos extra en fills reales).")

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
