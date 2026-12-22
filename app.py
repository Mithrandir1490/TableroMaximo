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
                        sub["Nombre"]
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
            # 2. Tabla de Zscores del día con columnas de comisión IBKR
            st.subheader("📋 Tabla de Zscores del día (con Comisiones IBKR)")
            cols_z_tabla = [
                "Acción", "Mercado", "Sector", "Zscore", "Probabilidad Asociada (%)",
                "Acciones_Bala", "Com_RT_Est_USD", "Com_RT_bps"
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
