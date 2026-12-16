import streamlit as st
import pandas as pd
import os
import math
from datetime import datetime, timedelta, timezone

from liga_mx_predictor_skeleton import (
    EQUIPOS, ALTITUD_EQUIPO, PARTIDOS, HORARIOS_PARTIDO, ARBITROS_LIGA_MX,
    horario_partido, datos_reales_partido, nombre_jornada, nombre_jornada_corto, es_liguilla,
    ARBITRO_DEFAULT, CORNERS_EQUIPO, DATOS_REALES_LIGAMX, TORNEO_ACTUAL, TORNEO_LEGADO, NOMBRE_TORNEO,
)
from liga_mx_algoritmo import (
    calcular_lambdas, simular_temporada, simular_temporada_montecarlo,
    simular_partido, analizar_apuestas, armar_parlay, tabla_actual_real,
    ALTITUD_UMBRAL, BONUS_ALTITUD_LOCAL, FACTOR_FATIGA_LEAGUES_CUP,
    PROMEDIO_LIGA_AMARILLAS, PROMEDIO_LIGA_ROJAS,
    ELO_BASE, ELO_ACTUALIZADO, resumen_movimiento_elo, n_partidos_procesados,
    PARAMS_MOTOR, RHO_DIXON_COLES,
    simular_jornada_completa, detectar_jornada_actual, armar_super_parlay_jornada,
)

try:
    from liga_mx_supabase import (
        guardar_prediccion, guardar_apuestas, cargar_historial_apuestas,
        calcular_stats_apuestas, calcular_stats_por_mercado, calcular_mercados_suspendidos,
        actualizar_aciertos_pendientes,
        guardar_parlay_diario, cargar_historial_parlays, actualizar_parlays_pendientes,
        guardar_apuesta_real, cargar_apuestas_reales, calcular_roi_real, actualizar_resultado_apuesta_real,
        calcular_ev_apuestas_reales, actualizar_apuestas_reales_pendientes,
        eliminar_apuesta_real, marcar_reembolsada_apuesta_real,
        cargar_historial_predicciones, calcular_brier_score, calcular_calibracion_por_bin,
        comparar_modelo_vs_baseline, calcular_log_loss,
        calcular_sesgo_por_equipo, guardar_jornada_completa,
        calibrar_confianza_por_mercado,
    )
    SUPABASE_MODULO_DISPONIBLE = True
except ImportError:
    SUPABASE_MODULO_DISPONIBLE = False

try:
    from liga_mx_clima import obtener_clima_partido, factor_clima as _calc_factor_clima
    CLIMA_MODULO_DISPONIBLE = True
except ImportError:
    CLIMA_MODULO_DISPONIBLE = False

try:
    from liga_mx_cuotas import obtener_cuotas_jornada
    CUOTAS_MODULO_DISPONIBLE = True
except ImportError:
    CUOTAS_MODULO_DISPONIBLE = False

try:
    SUPABASE_URL = st.secrets.get("SUPABASE_URL_LIGAMX", None)
    SUPABASE_KEY = st.secrets.get("SUPABASE_KEY_LIGAMX", None)
except Exception:
    SUPABASE_URL = os.environ.get("SUPABASE_URL_LIGAMX", None)
    SUPABASE_KEY = os.environ.get("SUPABASE_KEY_LIGAMX", None)

try:
    WEATHER_API_KEY = st.secrets.get("WEATHER_API_KEY", None)
except Exception:
    WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", None)

try:
    from liga_mx_vision import extraer_apuesta_de_imagen
    VISION_MODULO_DISPONIBLE = True
except ImportError:
    VISION_MODULO_DISPONIBLE = False

try:
    ODDS_API_KEY = st.secrets.get("ODDS_API_KEY", None)
except Exception:
    ODDS_API_KEY = os.environ.get("ODDS_API_KEY", None)

try:
    ANTHROPIC_API_KEY = st.secrets.get("ANTHROPIC_API_KEY", None)
except Exception:
    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", None)

VISION_DISPONIBLE = VISION_MODULO_DISPONIBLE and bool(ANTHROPIC_API_KEY)

SUPABASE_DISPONIBLE = SUPABASE_MODULO_DISPONIBLE and SUPABASE_URL and SUPABASE_KEY

st.set_page_config(
    page_title=f"Liga MX · {NOMBRE_TORNEO} · Predictor",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────────────
# PESOS DEL MODELO — fijos en el código, no ajustables desde la interfaz.
# Si algún día quieres recalibrar, cámbialos aquí (no en la UI).
# ─────────────────────────────────────────────────────────────────────────
PESO_ELO = 1.0
PESO_ALTITUD = 1.0
PESO_ARBITRO = 1.0
N_SIMS_PARTIDO = 10_000_000

# ─────────────────────────────────────────────────────────────────────────
# ESTILO — mismo lenguaje visual que el Mundial-predictor: verde/blanco/
# rojo (México) + magenta Liga MX como acento.
# ─────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400;500;600&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
h1, h2, h3 { font-family: 'Bebas Neue', sans-serif; letter-spacing: 2px; }
.stApp { background: #0a1410; color: #e8f0ea; }
.block-container { padding: 2rem 2rem 4rem; max-width: 1100px; }
.hero { background: linear-gradient(135deg, #0d2818 0%, #1a2e1f 40%, #2a0d14 100%); border: 1px solid #1f4a2e; border-radius: 12px; padding: 0.9rem 1.4rem; margin-bottom: 0.5rem; position: relative; overflow: hidden; }
.hero::before { content: "⚽"; position: absolute; right: 1.5rem; top: 50%; transform: translateY(-50%); font-size: 3rem; opacity: 0.07; }
.hero-title { font-family: 'Bebas Neue', sans-serif; font-size: 2rem; letter-spacing: 4px; color: #e5007d; margin: 0; line-height: 1; }
.hero-sub { color: #8fbfa0; font-size: 0.8rem; margin-top: 0.4rem; letter-spacing: 1px; text-transform: uppercase; }
.prob-bar { display:flex; height:12px; border-radius:6px; overflow:hidden; margin:0.75rem 0; }
.bar-a { background:#006341; } .bar-draw { background:#4b5563; } .bar-b { background:#CE1126; }
.result-box { background: linear-gradient(135deg, #0d2818, #1a2e1f); border: 1px solid #1f4a2e; border-radius: 14px; padding: 1.5rem 1rem; text-align: center; }
.result-box-draw { border-color: #374151; } .result-box-b { border-color: #4a1f26; }
.team-name { font-family: 'Bebas Neue', sans-serif; font-size: 1.3rem; letter-spacing: 2px; color: #e8f0ea; margin: 0.2rem 0; }
.prob-pct { font-family: 'Bebas Neue', sans-serif; font-size: 3rem; line-height:1; color: #4ade80; }
.prob-pct-b { color: #f87171; } .prob-pct-draw { color: #9ca3af; }
.prob-lbl { font-size: 0.6rem; color: #6b9b7d; letter-spacing: 2px; text-transform: uppercase; }
.goles-esp { font-family: 'Bebas Neue', sans-serif; font-size: 1.6rem; color: #e5007d; }
.score-badge { display:inline-block; background:#12241a; border:1px solid #1f4a2e; border-radius:8px; padding:0.3rem 0.9rem; margin:0.15rem; font-family:'Bebas Neue', sans-serif; font-size:1.1rem; color:#e8f0ea; text-align:center; }
.score-badge-top { background:#2a0d1a; border-color:#e5007d; color:#e5007d; }
.tag { display:inline-block; border-radius:20px; padding:2px 10px; font-size:0.65rem; letter-spacing:1px; text-transform:uppercase; margin-right:0.4rem; }
.tag-played  { background:#1a3a2a; color:#4ade80; border:1px solid #2d6b45; }
.tag-pending { background:#2a0d1a; color:#e5007d; border:1px solid #5a1a3a; }
.metric-box { background:#0f1e15; border:1px solid #1f4a2e; border-radius:10px; padding:0.9rem; text-align:center; }
.metric-val { font-family:'Bebas Neue',sans-serif; font-size:2rem; color:#e5007d; line-height:1; }
.metric-lbl { font-size:0.6rem; color:#6b9b7d; letter-spacing:1px; text-transform:uppercase; margin-top:0.2rem; }
.model-note { background:#0d1a12; border-left:3px solid #006341; border-radius:0 8px 8px 0; padding:0.7rem 1rem; font-size:0.75rem; color:#8fbfa0; margin-top:1.2rem; }
.bet-card { border-radius:10px; padding:0.9rem; height:100%; }
.bet-card-alta { background:#0d2818; border:1px solid #2d6b45; }
.value-bet-badge { display:inline-block; background:linear-gradient(135deg,#3a2a00,#5a4000); border:1px solid #f0c040; color:#f0c040; border-radius:6px; padding:1px 8px; font-size:0.58rem; letter-spacing:1px; text-transform:uppercase; margin-top:0.3rem; font-weight:600; }
.no-apostable-badge { display:inline-block; background:#2a2018; border:1px solid #6b5a3a; color:#b8a67a; border-radius:6px; padding:1px 8px; font-size:0.58rem; letter-spacing:0.5px; margin-top:0.3rem; font-weight:500; }
.bet-card-media { background:#12241a; border:1px solid #1f4a2e; }
.parlay-card { background:linear-gradient(135deg,#1a1500,#2a2000); border:1px solid #e5007d; border-radius:10px; padding:0.8rem 1rem; margin-top:0.75rem; }
.disclaimer-banner { background: linear-gradient(135deg, #2a1500, #3a1e00); border: 1px solid #5a3a00; border-radius: 8px; padding: 0.35rem 1rem; margin-bottom: 0.8rem; font-size: 0.68rem; color: #f0c040; line-height: 1.5; text-align: center; }
.stButton > button { background: linear-gradient(135deg,#006341,#e5007d) !important; font-size:1rem !important; color:white !important; border:none !important; border-radius:8px !important; font-family:'Bebas Neue', sans-serif !important; letter-spacing:2px !important; padding:0.6rem 2rem !important; width:100% !important; }
.stButton > button:hover { filter: brightness(1.15); }
/* Tarjetas de resumen clicables (Historial de apuestas): un botón
   invisible cubre toda la tarjeta, así se ve igual que antes pero filtra. */
div[class*="st-key-tarj_ap_"] { position:relative; gap:0 !important; }
div[class*="st-key-btn_ap_"] { position:absolute !important; inset:0; width:100% !important; height:100% !important; z-index:2; margin:0 !important; }
div[class*="st-key-btn_ap_"] .stButton, div[class*="st-key-btn_ap_"] .stButton div, div[class*="st-key-btn_ap_"] button { width:100% !important; height:100% !important; }
div[class*="st-key-btn_ap_"] button { opacity:0 !important; cursor:pointer; padding:0 !important; min-height:0 !important; }
div[class*="st-key-tarj_ap_"] .metric-box { transition:border-color .15s, transform .15s; }
div[class*="st-key-tarj_ap_"]:hover .metric-box { border-color:#4ade80; transform:translateY(-2px); }
.metric-box-activa { border-color:#e5007d !important; box-shadow:0 0 0 1px #e5007d, 0 0 14px rgba(229,0,125,.25); }
.metric-hint { font-size:0.55rem; color:#3f6b50; margin-top:0.25rem; letter-spacing:0.5px; }
.stSelectbox > div > div { background:#0f1e15 !important; border:1px solid #1f4a2e !important; color:#e8f0ea !important; border-radius:8px !important; }
.resumen-grid { display:grid; grid-template-columns:repeat(4, 1fr); gap:0.75rem; margin-bottom:0.8rem; }
/* Celular: menos margen, portada más chica, resumen en 2x2 y números menos gigantes */
@media (max-width: 640px) {
  .block-container { padding: 3.5rem 0.75rem 3rem; }
  .hero { padding: 0.7rem 1rem; }
  .hero-title { font-size: 1.5rem; letter-spacing: 2px; }
  .hero-sub { font-size: 0.62rem; }
  .hero::before { display: none; }
  .disclaimer-banner { font-size: 0.62rem; padding: 0.3rem 0.6rem; }
  .resumen-grid { grid-template-columns:repeat(2, 1fr); gap:0.5rem; }
  .metric-box { padding: 0.6rem 0.4rem; }
  .metric-val { font-size: 1.5rem; }
  .prob-pct { font-size: 2.2rem; }
  .result-box { padding: 1rem 0.6rem; }
}
</style>
""", unsafe_allow_html=True)

# Portada y aviso legal compactos (antes ocupaban media pantalla) — el
# resumen de métricas va justo debajo, ver más abajo junto a
# _partidos_de_hoy().
st.markdown("""
<div class="hero">
  <div class="hero-title">LIGA MX · APERTURA 2026</div>
  <div class="hero-sub">Monte Carlo · 10,000,000 simulaciones · Poisson ajustado + Árbitro + Clima</div>
</div>
<div class="disclaimer-banner">
⚠️ Proyecto educativo, sin fines de lucro · <b>no es asesoría de apuestas ni garantía de resultados</b> ·
apuesta responsablemente, solo en plataformas legales y si eres mayor de edad (18+).
</div>""", unsafe_allow_html=True)

BANDERAS_EQUIPO = {
    "America": "🦅", "Atlante": "🐎", "Atlas": "🦊", "Atletico San Luis": "🐶",
    "Cruz Azul": "🚂", "Guadalajara": "🐐", "FC Juarez": "🐴", "Leon": "🦁",
    "Monterrey": "🤠", "Necaxa": "⚡", "Pachuca": "🐹", "Puebla": "🎽",
    "Pumas UNAM": "🐾", "Queretaro": "🐔", "Santos Laguna": "⚔️",
    "Tijuana": "🐕", "Tigres": "🐯", "Toluca": "👹",
}

def flag(t):
    return BANDERAS_EQUIPO.get(t, "⚽")

def tag(cls, txt):
    return f'<span class="tag {cls}">{txt}</span>'


def _badge_value_bet(ap: dict) -> str:
    """
    HTML del badge "💰 VALUE BET" para una apuesta, si trae value_bet
    con tiene_valor=True (ver liga_mx_algoritmo.analizar_apuestas() y
    liga_mx_cuotas.calcular_value_bet()). Cadena vacía si no aplica —
    ninguna cuota disponible, o el EV no superó el umbral configurado en
    liga_mx_cuotas.UMBRAL_VALUE_EV — para poder insertarlo directo en
    cualquier f-string de tarjeta sin condicionales repetidos.
    """
    vb = ap.get("value_bet")
    if not vb or not vb.get("tiene_valor"):
        return ""
    ev = vb.get("ev_pct")
    return f'<div class="value-bet-badge">💰 Value Bet · EV +{ev:.1f}%</div>'


def _badge_no_apostable(ap: dict) -> str:
    """
    HTML del badge "⚠️ No apostable" — QUEDÓ SIN EFECTO PRÁCTICO por
    decisión posterior del usuario: liga_mx_algoritmo.analizar_apuestas()
    ahora DESCARTA por completo (no la agrega a la lista de sugerencias)
    cualquier línea de Total de Goles que ninguna casa real ofrezca,
    en vez de incluirla marcada con "no_apostable": True como antes.

    Esta función se deja intacta (no se elimina del código ni de las
    tarjetas que la llaman) por si en el futuro se prefiere volver al
    comportamiento anterior de "mostrar con advertencia" — hoy nunca
    encuentra "no_apostable" en una apuesta (esas simplemente no
    llegan aquí) y siempre devuelve cadena vacía.
    """
    if not ap.get("no_apostable"):
        return ""
    return '<div class="no-apostable-badge">⚠️ Sin cuota real disponible</div>'

if "historial_apuestas_sesion" not in st.session_state:
    st.session_state["historial_apuestas_sesion"] = []

def _registrar_apuestas_sesion(local, visit, jornada, sugs, r=None, resultado_real=None):
    ya_registrado = any(
        h["local"] == local and h["visit"] == visit for h in st.session_state["historial_apuestas_sesion"]
    )
    if not ya_registrado:
        for s in sugs:
            if s["nivel"] != "ALTA":
                continue
            st.session_state["historial_apuestas_sesion"].append({
                "local": local, "visit": visit, "jornada": jornada,
                "mercado": s["mercado"], "seleccion": s["seleccion"], "confianza": s["confianza"],
                "hora_registro": datetime.now().strftime("%H:%M:%S"),
            })

    # Persistencia real en Supabase (si está conectado)
    if SUPABASE_DISPONIBLE:
        try:
            if r is not None:
                guardar_prediccion(SUPABASE_URL, SUPABASE_KEY, local, visit, jornada, r, resultado_real)
            guardar_apuestas(SUPABASE_URL, SUPABASE_KEY, local, visit, jornada, sugs, resultado_real)
        except Exception:
            pass

# ─────────────────────────────────────────────────────────────────────────
# TABS — misma barra que el Mundial-predictor
# ─────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────
# Auto-actualizar aciertos pendientes contra resultados reales (1 vez
# por sesión, igual patrón que el Mundial-predictor)
# ─────────────────────────────────────────────────────────────────────────
if SUPABASE_DISPONIBLE and not st.session_state.get("aciertos_lm_actualizados"):
    partidos_jugados = [p for p in PARTIDOS if p[4] is not None]
    if partidos_jugados:
        try:
            actualizar_aciertos_pendientes(SUPABASE_URL, SUPABASE_KEY, partidos_jugados)
            actualizar_parlays_pendientes(SUPABASE_URL, SUPABASE_KEY, partidos_jugados)
            actualizar_apuestas_reales_pendientes(SUPABASE_URL, SUPABASE_KEY, partidos_jugados)
        except Exception:
            pass
    st.session_state["aciertos_lm_actualizados"] = True


# ─────────────────────────────────────────────────────────────────────────
# APUESTAS MÁS FUERTES DE HOY — arriba de todo, se calcula solo al abrir
# la página. Cacheado 1 hora para no re-simular 10M por cada visitante.
# ─────────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def _simular_partido_cached(local, visit, n, peso_elo, peso_altitud, peso_arbitro, factor_clima=1.0):
    # Nota: el sesgo por equipo (_sesgo_equipo_cached, TTL 15 min) se lee
    # aquí dentro de una función cacheada por 1 hora — si el sesgo cambia
    # a mitad de esa hora (un equipo cruza el umbral de 8 PJ evaluados),
    # este resultado sigue sirviendo la versión vieja hasta que expire el
    # caché de 1 hora. Aceptable: el sesgo por equipo cambia jornada a
    # jornada, no dentro de la misma hora.
    return simular_partido(local, visit, n=n, peso_elo=peso_elo,
                            peso_altitud=peso_altitud, peso_arbitro=peso_arbitro,
                            factor_clima=factor_clima, sesgo_por_equipo=_sesgo_equipo_cached())


# ─────────────────────────────────────────────────────────────────────────
# RETROALIMENTACIÓN AUTOMÁTICA — trae el historial de apuestas y calcula
# qué mercados (si alguno) hay que dejar de sugerir por bajo acierto
# real. Cacheado 15 min (más corto que las simulaciones: esto sí cambia
# seguido conforme se van evaluando apuestas nuevas jornada a jornada).
# ─────────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def _simular_rapido_cached(local, visit, peso_elo, peso_altitud, peso_arbitro):
    # 50k sims para el tab Historial (favorito vs resultado real de cada
    # partido jugado). Antes se re-simulaban todos los partidos jugados en
    # cada carga de la página; cacheado se hace una vez por hora.
    return simular_partido(local, visit, n=50_000, peso_elo=peso_elo,
                           peso_altitud=peso_altitud, peso_arbitro=peso_arbitro)


# Evidencia de arranque para los mercados de goles: el backtest a ciegas
# del motor actual (liga_mx_walkforward.evidencia_backtest()). Corre en
# un proceso aparte porque el backtest reemplaza temporalmente PARTIDOS,
# Elo y el motor dentro de liga_mx_algoritmo, y en la app otros usuarios
# simulan con ese mismo módulo al mismo tiempo. Cacheado 1 h: solo cambia
# cuando entran resultados nuevos.
@st.cache_data(ttl=3600, show_spinner=False)
def _evidencia_backtest_cached():
    import json
    import subprocess
    import sys
    try:
        salida = subprocess.run(
            [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "liga_mx_walkforward.py"),
             "--evidencia"],
            capture_output=True, text=True, timeout=120, check=True,
        )
        return json.loads(salida.stdout)
    except Exception:
        return []


@st.cache_data(ttl=900, show_spinner=False)
def _mercados_suspendidos_cached():
    if not SUPABASE_MODULO_DISPONIBLE or not (SUPABASE_URL and SUPABASE_KEY):
        return frozenset()
    historial = cargar_historial_apuestas(SUPABASE_URL, SUPABASE_KEY)
    return frozenset(calcular_mercados_suspendidos(historial, evidencia_backtest=_evidencia_backtest_cached()))


# ─────────────────────────────────────────────────────────────────────────
# RECALIBRACIÓN DE CONFIANZA POR MERCADO — reemplaza al antiguo castigo
# fijo de umbral (+6pts a 4 mercados). Ajusta, con el historial real de
# aciertos/fallos de Supabase, una curva isotónica por mercado que
# traduce "confianza cruda del modelo" en "probabilidad real estimada" —
# ver liga_mx_supabase.calibrar_confianza_por_mercado(). Mismo TTL que
# _mercados_suspendidos_cached() por el mismo motivo: esto cambia
# conforme se evalúan apuestas jornada a jornada, no de un minuto a otro.
# ─────────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=900, show_spinner=False)
def _tablas_calibracion_cached():
    if not SUPABASE_MODULO_DISPONIBLE or not (SUPABASE_URL and SUPABASE_KEY):
        return {}
    historial = cargar_historial_apuestas(SUPABASE_URL, SUPABASE_KEY)
    return calibrar_confianza_por_mercado(historial, evidencia_backtest=_evidencia_backtest_cached())


# ─────────────────────────────────────────────────────────────────────────
# CORRECCIÓN DE SESGO POR EQUIPO — retroalimentación real: compara,
# equipo por equipo (separado por rol local/visita), los goles esperados
# que el modelo guardó en predicciones_ligamx contra los que anotó de
# verdad, y devuelve un factor de ajuste acotado (±15%) sólo para
# equipos con 8+ partidos evaluados en ese rol. Cacheado 15 min, mismo
# TTL que _mercados_suspendidos_cached() por el mismo motivo: cambia
# conforme se evalúan apuestas jornada a jornada, no de un minuto a otro.
# ─────────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=900, show_spinner=False)
def _sesgo_equipo_cached():
    if not SUPABASE_MODULO_DISPONIBLE or not (SUPABASE_URL and SUPABASE_KEY):
        return {}
    historial_pred = cargar_historial_predicciones(SUPABASE_URL, SUPABASE_KEY)
    return calcular_sesgo_por_equipo(historial_pred)


# ─────────────────────────────────────────────────────────────────────────
# CLIMA — temperatura/humedad/lluvia del partido, vía Visual Crossing.
# Cacheado 1 hora: mismo criterio que las simulaciones (un pronóstico no
# cambia de un minuto a otro, y no queremos gastar cuota de la API en
# cada rerun de Streamlit).
# ─────────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def _factor_clima_cached(local, visit):
    if not (CLIMA_MODULO_DISPONIBLE and WEATHER_API_KEY):
        return 1.0, None
    fecha_hora = horario_partido(local, visit)
    if not fecha_hora:
        return 1.0, None
    clima = obtener_clima_partido(local, fecha_hora, WEATHER_API_KEY)
    return _calc_factor_clima(clima), clima


# ─────────────────────────────────────────────────────────────────────────
# CUOTAS REALES (Value Betting) — The Odds API solo lista partidos
# próximos/en vivo, así que se trae UNA vez toda la jornada disponible y
# se indexa por (local, visita) en un dict — más barato que pedir cuota
# partido por partido, y respeta el quota de la API (1 crédito por
# consulta a /odds sin importar cuántos partidos traiga). Cacheado 1
# hora, mismo criterio que el clima: las cuotas se mueven, pero no tanto
# como para justificar refrescar en cada rerun de Streamlit.
# ─────────────────────────────────────────────────────────────────────────
@st.cache_data(ttl=3600, show_spinner=False)
def _cuotas_jornada_cached():
    if not (CUOTAS_MODULO_DISPONIBLE and ODDS_API_KEY):
        return {}
    partidos_con_cuota = obtener_cuotas_jornada(ODDS_API_KEY)
    return {(p["home_team"], p["away_team"]): p for p in partidos_con_cuota}


def _cuota_partido(local, visit):
    """Devuelve el dict de cuotas 1X2 para (local, visit) si The Odds
    API lo tiene listado, o None si no hay cuota disponible para ese
    partido (todavía muy lejano, ya jugado, o el partido no aparece en
    ninguna casa de la región consultada) — analizar_apuestas() ya
    maneja cuotas=None sin problema (retrocompatible)."""
    partido = _cuotas_jornada_cached().get((local, visit))
    return partido["cuotas"] if partido else None


def _cuotas_totales_partido(local, visit):
    """Devuelve la lista de líneas de Total de Goles reales para
    (local, visit) (ver liga_mx_cuotas._extraer_cuotas_totales()), o
    None si no hay cuota disponible — analizar_apuestas() ya maneja
    cuotas_totales=None sin problema (retrocompatible, se comporta
    igual que antes de agregar el check de apostabilidad real)."""
    partido = _cuotas_jornada_cached().get((local, visit))
    return partido["cuotas_totales"] if partido else None


def _partidos_de_hoy():
    tz_mx = timezone(timedelta(hours=-6))
    hoy = datetime.now(tz_mx).strftime("%Y-%m-%d")
    hoy_lista = []
    for p in PARTIDOS:
        local, visit, jornada, estadio, resultado, arbitro = p
        if resultado is not None:
            continue
        horario = horario_partido(local, visit, jornada)
        if horario and horario[:10] == hoy:
            hoy_lista.append(p)
    return hoy, hoy_lista


hoy, partidos_hoy_global = _partidos_de_hoy()

_DIAS_ES = ["lun", "mar", "mié", "jue", "vie", "sáb", "dom"]
_MESES_ES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def _fecha_corta(horario: str) -> str:
    """'2026-11-01 19:00' → 'sáb 1 nov · 19:00'. Cadena vacía si no hay horario."""
    if not horario:
        return ""
    try:
        dt = datetime.strptime(horario[:16], "%Y-%m-%d %H:%M")
    except ValueError:
        return horario
    return f"{_DIAS_ES[dt.weekday()]} {dt.day} {_MESES_ES[dt.month - 1]} · {dt:%H:%M}"


def _proximo_partido():
    """Partido pendiente con horario más próximo a partir de ahora (hora del centro de México)."""
    ahora = datetime.now(timezone(timedelta(hours=-6))).strftime("%Y-%m-%d %H:%M")
    pendientes = [
        (horario_partido(p[0], p[1], p[2]), p[0], p[1]) for p in PARTIDOS
        if p[4] is None and horario_partido(p[0], p[1], p[2], "") >= ahora
    ]
    return min(pendientes) if pendientes else None


@st.cache_data(ttl=900, show_spinner=False)
def _resumen_supabase_cached():
    """Acierto de las apuestas ALTA y ROI real para la franja de resumen. None si no hay datos."""
    if not SUPABASE_DISPONIBLE:
        return None, None
    acierto, roi = None, None
    try:
        historial = cargar_historial_apuestas(SUPABASE_URL, SUPABASE_KEY)
        historial = [h for h in historial if not str(h.get("local", "")).startswith("TBD")]
        stats = calcular_stats_apuestas(historial)
        if stats["aciertos"] + stats["fallos"] > 0:
            acierto = (stats["accuracy"], stats["aciertos"] + stats["fallos"])
    except Exception:
        pass
    try:
        roi = calcular_roi_real(cargar_apuestas_reales(SUPABASE_URL, SUPABASE_KEY))["roi_pct"]
    except Exception:
        pass
    return acierto, roi


# ── Resumen rápido: lo primero que se ve al abrir la página ──────────
_jornada_resumen = detectar_jornada_actual()
_prox = _proximo_partido()
_acierto_resumen, _roi_resumen = _resumen_supabase_cached()
_metricas_resumen = [
    (nombre_jornada_corto(_jornada_resumen) if _jornada_resumen else "—", "Liguilla en curso" if es_liguilla(_jornada_resumen) else "Jornada en curso", "#e5007d"),
    (f"{_acierto_resumen[0]:.0f}%" if _acierto_resumen else "—",
     f"Acierto apuestas ALTA ({_acierto_resumen[1]})" if _acierto_resumen else "Acierto apuestas ALTA",
     "#4ade80"),
    (f"{_roi_resumen:+.1f}%" if _roi_resumen is not None else "—", "ROI apuestas reales",
     "#8fbfa0" if _roi_resumen is None else ("#4ade80" if _roi_resumen > 0 else "#f87171")),
    (f"{flag(_prox[1])} vs {flag(_prox[2])}" if _prox else "—",
     f"Próximo: {_prox[1]} vs {_prox[2]} · {_fecha_corta(_prox[0])}" if _prox else "Próximo partido",
     "#e8f0ea"),
]
# Grid HTML en vez de st.columns: en celular st.columns apila las 4
# cajas una sobre otra y llenan la pantalla; el grid pasa a 2x2.
st.markdown(
    '<div class="resumen-grid">' + "".join(
        f'<div class="metric-box"><div class="metric-val" style="color:{_color}">{_val}</div>'
        f'<div class="metric-lbl">{_lbl}</div></div>'
        for _val, _lbl, _color in _metricas_resumen
    ) + '</div>',
    unsafe_allow_html=True,
)

_mercados_susp = _mercados_suspendidos_cached()
if _mercados_susp:
    st.markdown(
        f'<div class="model-note" style="border-left-color:#c0685a">⏸️ <b>Retroalimentación automática:</b> '
        f'{", ".join(sorted(_mercados_susp))} — suspendido{"s" if len(_mercados_susp) > 1 else ""} temporalmente '
        f'de las apuestas sugeridas por bajo acierto real. Se reactiva{"n" if len(_mercados_susp) > 1 else ""} solo '
        f'en cuanto el acierto se recupere (ver detalle en 📈 Historial → 🎲 Apuestas sugeridas → Auto-calibración).</div>',
        unsafe_allow_html=True,
    )

if partidos_hoy_global:
    with st.expander(f"🎰 APUESTAS MÁS FUERTES DE HOY ({hoy}) — Click para ver", expanded=True):
        st.caption("Se calcula automáticamente al abrir la página · solo señales de confianza ALTA")
        total_apuestas_hoy = 0
        patas_parlay_dia = []
        for local, visit, jornada, estadio, resultado, arbitro in partidos_hoy_global:
            horario = horario_partido(local, visit, jornada, "")
            hora_str = horario[11:] if horario else ""
            _fc, _ = _factor_clima_cached(local, visit)
            r_hoy = _simular_partido_cached(local, visit, N_SIMS_PARTIDO, PESO_ELO, PESO_ALTITUD, PESO_ARBITRO, _fc)
            sugs_hoy = analizar_apuestas(local, visit, r_hoy, mercados_suspendidos=_mercados_suspendidos_cached(),
                                          cuotas=_cuota_partido(local, visit),
                                          cuotas_totales=_cuotas_totales_partido(local, visit),
                                          tablas_calibracion=_tablas_calibracion_cached())
            _registrar_apuestas_sesion(local, visit, jornada, sugs_hoy, r=r_hoy, resultado_real=None)
            sugs_alta_hoy = [s for s in sugs_hoy if s["nivel"] == "ALTA"]
            if not sugs_alta_hoy:
                continue
            total_apuestas_hoy += len(sugs_alta_hoy)
            # La mejor pata de este partido (mayor confianza) entra al parlay del día
            mejor = sugs_alta_hoy[0]
            patas_parlay_dia.append({
                "local": local, "visitante": visit, "jornada": jornada,
                "mercado": mejor["mercado"], "seleccion": mejor["seleccion"].replace("✅ ", ""),
                "confianza": mejor["confianza"],
            })
            st.markdown(
                f'<div style="display:flex;align-items:center;gap:0.5rem;margin:0.8rem 0 0.4rem;'
                f'padding-bottom:0.3rem;border-bottom:1px solid #1f4a2e">'
                f'<span style="font-size:0.82rem;color:#e8f0ea;font-weight:600">'
                f'{flag(local)} {local} vs {flag(visit)} {visit}</span>'
                f'<span style="font-size:0.68rem;color:#6b9b7d">⏰ {hora_str}h · {nombre_jornada(jornada)}</span></div>',
                unsafe_allow_html=True,
            )
            for fila_inicio in range(0, len(sugs_alta_hoy), 3):
                fila = sugs_alta_hoy[fila_inicio:fila_inicio + 3]
                cols_hoy = st.columns(3)
                for i_ap, ap in enumerate(fila):
                    with cols_hoy[i_ap]:
                        st.markdown(
                            f'<div class="bet-card bet-card-alta"><div style="font-size:0.55rem;color:#6b9b7d;'
                            f'letter-spacing:2px;text-transform:uppercase">{ap["mercado"]}</div>'
                            f'<div style="font-size:0.88rem;color:#e8f0ea;margin:0.2rem 0;font-weight:600">{ap["seleccion"]}</div>'
                            f'<div style="font-size:0.62rem;color:#4ade80">{ap["confianza"]:.0f}% confianza</div>'
                            f'{_badge_value_bet(ap)}{_badge_no_apostable(ap)}</div>',
                            unsafe_allow_html=True,
                        )
            parlay_hoy = armar_parlay(sugs_alta_hoy)
            if parlay_hoy:
                st.markdown(
                    f'<div class="parlay-card" style="padding:0.5rem 0.8rem"><span style="font-size:0.55rem;'
                    f'color:#e5007d;letter-spacing:2px">💛 PARLAY</span>'
                    f'<div style="font-size:0.76rem;color:#e5007d;margin:0.15rem 0">{parlay_hoy["texto"]}</div>'
                    f'<div style="font-size:0.6rem;color:#8fbfa0">Prob. combinada: '
                    f'<b style="color:#e5007d">{parlay_hoy["prob_combinada"]:.1f}%</b></div></div>',
                    unsafe_allow_html=True,
                )
                if SUPABASE_DISPONIBLE:
                    try:
                        # Guarda también el parlay individual de ESTE
                        # partido (ej. "Over 8.5 córners + Over 1.5
                        # goles" de Atlético San Luis-Guadalajara) —
                        # antes solo se guardaba el Parlay del Día
                        # combinado y el Super Parlay de Jornada. Id
                        # único por partido+fecha para no chocar con
                        # esos otros ni entre partidos distintos del
                        # mismo día.
                        selecciones_parlay_partido = [
                            {"local": local, "visitante": visit, "jornada": jornada,
                             "mercado": a["mercado"], "seleccion": a["seleccion"].replace("✅ ", ""),
                             "confianza": a["confianza"]}
                            for a in parlay_hoy["selecciones"]
                        ]
                        guardar_parlay_diario(
                            SUPABASE_URL, SUPABASE_KEY, hoy,
                            selecciones_parlay_partido, parlay_hoy["prob_combinada"],
                            id_personalizado=f"parlay_partido_{local}_{visit}_{hoy}".replace(" ", "_"),
                        )
                    except Exception as e:
                        st.session_state["ultimo_error_guardado"] = f"{type(e).__name__}: {e}"
        if total_apuestas_hoy == 0:
            st.info("Hoy no hay señales de confianza ALTA. El modelo es conservador.")
        st.caption("⚠️ Solo informativo · Apuesta responsablemente")

        # ── PARLAY DEL DÍA — combina la mejor pata de CADA partido de hoy ──
        if len(patas_parlay_dia) >= 2:
            st.markdown("---")
            prob_combinada_dia = 1.0
            for pata in patas_parlay_dia:
                prob_combinada_dia *= pata["confianza"] / 100
            prob_combinada_dia *= 100

            texto_patas = " + ".join(
                f'{flag(p["local"])}{p["local"]} vs {p["visitante"]}: {p["seleccion"]}'
                for p in patas_parlay_dia
            )
            st.markdown(
                f'<div class="parlay-card" style="border-color:#e5007d;padding:1rem">'
                f'<div style="font-family:\'Bebas Neue\',sans-serif;font-size:1.2rem;letter-spacing:2px;'
                f'color:#e5007d;margin-bottom:0.4rem">🎟️ PARLAY DEL DÍA — {len(patas_parlay_dia)} partidos</div>'
                f'<div style="font-size:0.78rem;color:#e8f0ea;line-height:1.6">{texto_patas}</div>'
                f'<div style="font-size:0.7rem;color:#8fbfa0;margin-top:0.5rem">Prob. combinada: '
                f'<b style="color:#e5007d">{prob_combinada_dia:.2f}%</b></div></div>',
                unsafe_allow_html=True,
            )
            if SUPABASE_DISPONIBLE:
                try:
                    guardar_parlay_diario(SUPABASE_URL, SUPABASE_KEY, hoy, patas_parlay_dia, prob_combinada_dia)
                except Exception:
                    pass


else:
    st.caption(f"🎰 No hay partidos programados para hoy ({hoy}). Explora otras jornadas en el tab Predictor.")


# El antiguo tab "🎰 Apuestas" repetía tal cual el panel de "Apuestas más
# fuertes de hoy" de arriba, así que se quitó. Historial, Apuestas Hist. y
# Parlays ahora son sub-pestañas de un solo tab "📈 Historial".
tab_pred, tab_res, tab_historial, tab_tabla, tab_info = st.tabs([
    "🎯 Predictor", "📊 Resultados reales", "📈 Historial",
    "🏆 Tabla / Temporada", "⚙️ Modelo",
])
with tab_historial:
    tab_hist, tab_hist_ap, tab_parlays = st.tabs([
        "📈 Predicciones", "🎲 Apuestas sugeridas", "🎟️ Parlays y apuestas reales",
    ])

# ─────────────────────────────────────────────────────────────────────────
# TAB — Predictor
# ─────────────────────────────────────────────────────────────────────────
with tab_pred:
    col_izq, col_der = st.columns([1, 2.5], gap="large")
    with col_izq:
        st.markdown("#### Elige el partido")

        filtro_estado = st.radio(
            "Estado", ["⏳ Por jugarse", "✓ Jugados"],
            horizontal=True, key="filtro_estado_pred", label_visibility="collapsed",
        )
        es_por_jugarse = filtro_estado == "⏳ Por jugarse"
        partidos_filtrados = [p for p in PARTIDOS if (p[4] is None) == es_por_jugarse]

        if not partidos_filtrados:
            # fallback: si la categoría elegida está vacía (ej. "Jugados" al
            # arrancar la temporada), no se rompe nada — se usa la otra.
            st.caption(f"No hay partidos {filtro_estado.split(' ', 1)[1].lower()} todavía — mostrando la otra categoría.")
            partidos_filtrados = [p for p in PARTIDOS if (p[4] is None) != es_por_jugarse]

        jornadas = sorted(set(p[2] for p in partidos_filtrados))
        # "Por jugarse" arranca en la jornada DETECTADA por
        # detectar_jornada_actual() (mediana de fechas más próxima a
        # hoy — ver liga_mx_algoritmo.py) en vez de siempre la más baja
        # numéricamente. Antes, con partidos reprogramados muy lejos
        # (ej. 3 de 4 pendientes de Jornada 7 movidos a noviembre), este
        # selector seguía abriendo en Jornada 7 aunque "Jornada
        # detectada" (más abajo, junto a Simular Jornada) ya mostrara
        # correctamente Jornada 8 — inconsistencia confirmada en
        # producción que confundía al usuario. Si la jornada detectada
        # no tiene partidos en esta lista (ej. ya se jugaron todos y
        # solo quedan los "Jugados"), cae al criterio anterior (0).
        # "Jugados" sigue arrancando en la más reciente, sin cambios.
        if es_por_jugarse:
            jornada_detectada = detectar_jornada_actual()
            idx_default = jornadas.index(jornada_detectada) if jornada_detectada in jornadas else 0
        else:
            idx_default = len(jornadas) - 1
        jornada_sel = st.selectbox("Jornada", jornadas, index=idx_default, key=f"jornada_pred_{filtro_estado}",
                                   format_func=nombre_jornada)
        partidos_j = [p for p in partidos_filtrados if p[2] == jornada_sel]
        # Ordenados por fecha para que el partido más próximo salga primero.
        partidos_j.sort(key=lambda p: horario_partido(p[0], p[1], p[2], "9999"))
        # Con fecha y hora para ubicar el partido sin abrirlo (ej. "sáb 1 nov · 19:00").
        opciones = {}
        for i, p in enumerate(partidos_j):
            _cuando = _fecha_corta(horario_partido(p[0], p[1], p[2], ""))
            opciones[f"{flag(p[0])} {p[0]} vs {flag(p[1])} {p[1]}" + (f"  ·  {_cuando}" if _cuando else "")] = i
        lbl_sel = st.selectbox("Partido", list(opciones.keys()), key=f"partido_pred_{filtro_estado}_{jornada_sel}")
        idx_sel = opciones[lbl_sel]
        local, visit, jornada, estadio, resultado_real, arbitro = partidos_j[idx_sel]
        # El selector es angosto y corta la fecha del final; aquí se ve completa.
        _cuando_sel = _fecha_corta(horario_partido(local, visit, jornada, ""))
        if _cuando_sel:
            st.caption(f"📅 {_cuando_sel}")

        st.markdown("---")
        st.caption(f"⚡ {N_SIMS_PARTIDO:,} simulaciones")
        btn = st.button("⚽ Simular partido", key="btn_simular")

        # ─────────────────────────────────────────────────────────────
        # SIMULAR JORNADA COMPLETA — detecta la jornada pendiente más
        # próxima (según fechas oficiales ya cargadas en PARTIDOS/
        # HORARIOS_PARTIDO) y simula sus partidos de un jalón, guardando
        # todo en el historial de Supabase con el mismo formato que ya
        # usa el flujo de "un partido a la vez".
        # ─────────────────────────────────────────────────────────────
        st.markdown("---")
        _jornada_detectada = detectar_jornada_actual()
        btn_jornada = False
        if _jornada_detectada is None:
            st.caption("No hay jornadas pendientes — temporada terminada.")
        else:
            st.caption(f"Jornada detectada: **{nombre_jornada(_jornada_detectada)}** · {N_SIMS_PARTIDO:,} sims/partido")
            btn_jornada = st.button("⚽ Simular Jornada", key="btn_simular_jornada", type="primary")

    with col_der:
        alt = ALTITUD_EQUIPO.get(local)
        estado_tag = tag("tag-played", "✓ Jugado") if resultado_real else tag("tag-pending", "⏳ Por jugarse")
        alt_txt = f"⛰️ {alt:,} m &nbsp;·&nbsp; " if alt else ""
        st.markdown(
            f'{estado_tag}<div style="font-size:0.75rem;color:#6b9b7d;margin:0.5rem 0 1rem">'
            f'📍 {estadio or "Estadio TBD"} &nbsp;·&nbsp; {alt_txt}🧑‍⚖️ {arbitro or "Por confirmar"}</div>',
            unsafe_allow_html=True,
        )

        if resultado_real:
            gh, ga = resultado_real
            st.markdown(
                f'<div class="result-box" style="margin-bottom:1rem"><div class="team-name">'
                f'{flag(local)} {local} {gh} - {ga} {visit} {flag(visit)}</div>'
                f'<div class="prob-lbl">Resultado real</div></div>',
                unsafe_allow_html=True,
            )

        if btn or resultado_real:
            with st.spinner(f"Simulando {N_SIMS_PARTIDO:,} partidos..."):
                _fc, _clima_info = _factor_clima_cached(local, visit)
                r = simular_partido(local, visit, n=N_SIMS_PARTIDO,
                                     peso_elo=PESO_ELO, peso_altitud=PESO_ALTITUD, peso_arbitro=PESO_ARBITRO,
                                     factor_clima=_fc, sesgo_por_equipo=_sesgo_equipo_cached())

            pa, pd_, pb = r["prob_home"], r["prob_draw"], r["prob_away"]
            st.markdown(
                f'<div style="font-size:0.6rem;color:#6b9b7d;letter-spacing:2px;text-transform:uppercase;'
                f'margin-bottom:0.2rem">Probabilidades — {r["n_sims"]:,} simulaciones</div>'
                f'<div class="prob-bar"><div class="bar-a" style="width:{pa:.1f}%"></div>'
                f'<div class="bar-draw" style="width:{pd_:.1f}%"></div>'
                f'<div class="bar-b" style="width:{pb:.1f}%"></div></div>',
                unsafe_allow_html=True,
            )

            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f'<div class="result-box"><div style="font-size:2.5rem">{flag(local)}</div>'
                            f'<div class="team-name">{local}</div><div class="prob-pct">{pa:.1f}%</div>'
                            f'<div class="prob-lbl">victoria</div><div class="goles-esp">{r["goles_home"]:.2f}</div>'
                            f'<div class="prob-lbl">goles esp.</div></div>', unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div class="result-box result-box-draw"><div style="font-size:2.5rem">🤝</div>'
                            f'<div class="team-name" style="color:#9ca3af">Empate</div>'
                            f'<div class="prob-pct prob-pct-draw">{pd_:.1f}%</div>'
                            f'<div class="prob-lbl">probabilidad</div></div>', unsafe_allow_html=True)
            with c3:
                st.markdown(f'<div class="result-box result-box-b"><div style="font-size:2.5rem">{flag(visit)}</div>'
                            f'<div class="team-name">{visit}</div><div class="prob-pct prob-pct-b">{pb:.1f}%</div>'
                            f'<div class="prob-lbl">victoria</div><div class="goles-esp">{r["goles_away"]:.2f}</div>'
                            f'<div class="prob-lbl">goles esp.</div></div>', unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            cm1, cm2 = st.columns(2)
            with cm1:
                st.markdown('<div style="font-size:0.6rem;color:#6b9b7d;letter-spacing:2px;'
                            'text-transform:uppercase;margin-bottom:0.5rem">Top 5 marcadores</div>', unsafe_allow_html=True)
                badges = ""
                for i, (marcador, cnt) in enumerate(r["top5"]):
                    pct = cnt / r["n_sims"] * 100
                    cls = "score-badge score-badge-top" if i == 0 else "score-badge"
                    badges += f'<div class="{cls}">{marcador[0]}–{marcador[1]}<div style="font-size:0.55rem;color:#6b9b7d">{pct:.1f}%</div></div>'
                st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:0.2rem">{badges}</div>', unsafe_allow_html=True)
            with cm2:
                st.markdown('<div style="font-size:0.6rem;color:#6b9b7d;letter-spacing:2px;'
                            'text-transform:uppercase;margin-bottom:0.5rem">Tarjetas / Córners esperados</div>', unsafe_allow_html=True)
                tc1, tc2 = st.columns(2)
                with tc1:
                    st.markdown(f'<div class="metric-box"><div class="metric-val">{r["amarillas_esp"]}</div>'
                                f'<div class="metric-lbl">Amarillas</div></div>', unsafe_allow_html=True)
                with tc2:
                    st.markdown(f'<div class="metric-box"><div class="metric-val">{r["corners_esp"]:.1f}</div>'
                                f'<div class="metric-lbl">Córners</div></div>', unsafe_allow_html=True)

            st.markdown(
                f'<div class="model-note">λ_local={r["lam_home"]} · λ_visita={r["lam_away"]} · '
                f'Árbitro: {r["arbitro"]} · Tarjetas totales esp. (roja=2pts): {r["tarjetas_totales_esp"]}</div>',
                unsafe_allow_html=True,
            )
            if _clima_info:
                st.markdown(
                    f'<div class="model-note">🌤️ Clima en {local}: {_clima_info.get("temp_c")}°C · '
                    f'humedad {_clima_info.get("humedad_pct")}% · prob. lluvia {_clima_info.get("prob_lluvia_pct")}% · '
                    f'{_clima_info.get("condiciones", "")} · factor aplicado a λ: ×{_fc:.3f}</div>',
                    unsafe_allow_html=True,
                )

            st.markdown("<br>", unsafe_allow_html=True)
            sugs = analizar_apuestas(local, visit, r, mercados_suspendidos=_mercados_suspendidos_cached(),
                                      cuotas=_cuota_partido(local, visit),
                                      cuotas_totales=_cuotas_totales_partido(local, visit),
                                      tablas_calibracion=_tablas_calibracion_cached())
            _registrar_apuestas_sesion(local, visit, jornada, sugs, r=r, resultado_real=resultado_real)
            if sugs:
                st.markdown('<div style="font-family:\'Bebas Neue\',sans-serif;font-size:1.3rem;'
                            'letter-spacing:2px;color:#e5007d;margin-bottom:0.75rem">🎰 APUESTAS SUGERIDAS</div>',
                            unsafe_allow_html=True)
                # Todas las que cumplan el umbral (dinámico) — en filas de hasta 3 columnas
                for fila_inicio in range(0, len(sugs), 3):
                    fila = sugs[fila_inicio:fila_inicio + 3]
                    cols_ap = st.columns(3)
                    for i_ap, ap in enumerate(fila):
                        with cols_ap[i_ap]:
                            st.markdown(
                                f'<div class="bet-card bet-card-alta"><div style="font-size:0.6rem;color:#6b9b7d;'
                                f'letter-spacing:2px;text-transform:uppercase">{ap["mercado"]}</div>'
                                f'<div style="font-size:0.95rem;color:#e8f0ea;margin:0.3rem 0;font-weight:600">{ap["seleccion"]}</div>'
                                f'<div style="font-size:0.65rem;color:#4ade80">{ap["confianza"]:.0f}% confianza</div>'
                                f'<div style="font-size:0.6rem;color:#6b9b7d;margin-top:0.3rem">{ap["nota"]}</div>'
                                f'{_badge_value_bet(ap)}{_badge_no_apostable(ap)}</div>',
                                unsafe_allow_html=True,
                            )
                parlay = armar_parlay(sugs)
                if parlay:
                    st.markdown(
                        f'<div class="parlay-card"><span style="font-size:0.6rem;color:#e5007d;letter-spacing:2px">'
                        f'💛 PARLAY SUGERIDO</span><div style="font-size:0.85rem;color:#e5007d;margin:0.2rem 0">{parlay["texto"]}</div>'
                        f'<div style="font-size:0.65rem;color:#8fbfa0">Prob. combinada: '
                        f'<b style="color:#e5007d">{parlay["prob_combinada"]:.1f}%</b></div></div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.info("Sin señales claras de apuesta para este partido — modelo conservador.")

    # ─────────────────────────────────────────────────────────────────
    # Resultado de "Simular Jornada" — a todo el ancho del tab, debajo
    # de las columnas del partido individual (el botón vive en col_izq,
    # pero el resultado no cabe bien en 1/3.5 del ancho de pantalla).
    # ─────────────────────────────────────────────────────────────────
    if btn_jornada:
        with st.spinner(f"Simulando {nombre_jornada(_jornada_detectada)} completa ({N_SIMS_PARTIDO:,} sims por partido, "
                        f"puede tardar un par de minutos)..."):
            sesgo_actual = _sesgo_equipo_cached()
            resultado_jornada = simular_jornada_completa(
                # Mismas sims que el partido individual y el análisis
                # automático (antes 2M, y los % salían un poco distintos).
                jornada=_jornada_detectada, n=N_SIMS_PARTIDO,
                peso_elo=PESO_ELO, peso_altitud=PESO_ALTITUD, peso_arbitro=PESO_ARBITRO,
                mercados_suspendidos=_mercados_suspendidos_cached(),
                sesgo_por_equipo=sesgo_actual,
                cuotas_por_partido=_cuotas_jornada_cached(),
                tablas_calibracion=_tablas_calibracion_cached(),
            )
            resumen_guardado = {"partidos_guardados": 0, "apuestas_guardadas": 0, "errores": []}
            if SUPABASE_DISPONIBLE:
                resumen_guardado = guardar_jornada_completa(SUPABASE_URL, SUPABASE_KEY, resultado_jornada)
        st.session_state["resultado_jornada_simulada"] = resultado_jornada
        st.session_state["resumen_guardado_jornada"] = resumen_guardado

    if "resultado_jornada_simulada" in st.session_state:
        st.markdown("---")
        resultado_jornada = st.session_state["resultado_jornada_simulada"]
        resumen_guardado = st.session_state.get("resumen_guardado_jornada", {})

        st.markdown(f'<div style="font-family:\'Bebas Neue\',sans-serif;font-size:1.3rem;'
                    f'letter-spacing:2px;color:#e5007d;margin-bottom:0.5rem">⚽ JORNADA {resultado_jornada["jornada"]} SIMULADA</div>',
                    unsafe_allow_html=True)

        if SUPABASE_DISPONIBLE:
            if resumen_guardado.get("errores"):
                st.warning(f"⚠️ Guardado parcial: {resumen_guardado['partidos_guardados']} partidos guardados, "
                           f"{len(resumen_guardado['errores'])} con error.")
            else:
                st.success(f"✅ {resumen_guardado.get('partidos_guardados', 0)} partidos guardados en el "
                           f"historial · {resumen_guardado.get('apuestas_guardadas', 0)} apuestas registradas.")
        else:
            st.info("Supabase no está conectado — la simulación se muestra abajo pero no se guarda en el historial.")

        for p in resultado_jornada["partidos"]:
            r_p = p["resultado_sim"]
            pa_p, pd_p, pb_p = r_p["prob_home"], r_p["prob_draw"], r_p["prob_away"]
            st.markdown(
                f'<div style="display:flex;align-items:center;gap:0.5rem;margin:1rem 0 0.3rem;'
                f'padding-bottom:0.3rem;border-bottom:1px solid #1f4a2e">'
                f'<span style="font-size:0.85rem;color:#e8f0ea;font-weight:600">'
                f'{flag(p["local"])} {p["local"]} vs {flag(p["visitante"])} {p["visitante"]}</span>'
                f'<span style="font-size:0.68rem;color:#6b9b7d">🧑‍⚖️ {p["arbitro"]}</span></div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<div class="prob-bar"><div class="bar-a" style="width:{pa_p:.1f}%"></div>'
                f'<div class="bar-draw" style="width:{pd_p:.1f}%"></div>'
                f'<div class="bar-b" style="width:{pb_p:.1f}%"></div></div>'
                f'<div style="font-size:0.68rem;color:#8fbfa0;margin-bottom:0.4rem">'
                f'{p["local"]} {pa_p:.1f}% · Empate {pd_p:.1f}% · {p["visitante"]} {pb_p:.1f}%</div>',
                unsafe_allow_html=True,
            )
            if p["apuestas"]:
                for fila_inicio in range(0, len(p["apuestas"]), 3):
                    fila = p["apuestas"][fila_inicio:fila_inicio + 3]
                    cols_j = st.columns(3)
                    for i_ap, ap in enumerate(fila):
                        with cols_j[i_ap]:
                            st.markdown(
                                f'<div class="bet-card bet-card-alta"><div style="font-size:0.55rem;color:#6b9b7d;'
                                f'letter-spacing:2px;text-transform:uppercase">{ap["mercado"]}</div>'
                                f'<div style="font-size:0.85rem;color:#e8f0ea;margin:0.2rem 0;font-weight:600">{ap["seleccion"]}</div>'
                                f'<div style="font-size:0.6rem;color:#4ade80">{ap["confianza"]:.0f}% confianza</div>'
                                f'{_badge_value_bet(ap)}{_badge_no_apostable(ap)}</div>',
                                unsafe_allow_html=True,
                            )
            else:
                st.caption("Sin señales de confianza para este partido.")
            if p["parlay"]:
                st.markdown(
                    f'<div class="parlay-card" style="padding:0.5rem 0.8rem"><span style="font-size:0.55rem;'
                    f'color:#e5007d;letter-spacing:2px">💛 PARLAY</span>'
                    f'<div style="font-size:0.76rem;color:#e5007d;margin:0.15rem 0">{p["parlay"]["texto"]}</div>'
                    f'<div style="font-size:0.6rem;color:#8fbfa0">Prob. combinada: '
                    f'<b style="color:#e5007d">{p["parlay"]["prob_combinada"]:.1f}%</b></div></div>',
                    unsafe_allow_html=True,
                )

        # ── SUPER PARLAY DE LA JORNADA — estilo PlayDoit: combina TODOS
        # los partidos de la jornada en un solo boleto, permitiendo que
        # un mismo partido aporte 2+ patas (ver armar_super_parlay_
        # jornada() en liga_mx_algoritmo.py). ────────────────────────
        super_parlay = armar_super_parlay_jornada(resultado_jornada["partidos"])
        if super_parlay:
            st.markdown("---")
            patas_html = "".join(
                f'<div style="font-size:0.72rem;color:#e8f0ea;margin-top:0.3rem;padding-top:0.3rem;'
                f'border-top:1px solid rgba(240,192,64,0.15)">'
                f'{flag(pata["local"])} {pata["local"]} vs {flag(pata["visitante"])} {pata["visitante"]} — '
                f'<span style="color:#f0c040">{pata["mercado"]}</span> → {pata["seleccion"].replace("✅ ", "")} '
                f'<span style="color:#4ade80">({pata["confianza"]:.0f}%)</span></div>'
                for pata in super_parlay["patas"]
            )
            st.markdown(
                f'<div class="parlay-card" style="border-color:#e5007d;padding:1.1rem">'
                f'<div style="font-family:\'Bebas Neue\',sans-serif;font-size:1.3rem;letter-spacing:2px;'
                f'color:#e5007d;margin-bottom:0.3rem">🎟️ SUPER PARLAY — JORNADA {resultado_jornada["jornada"]}</div>'
                f'<div style="font-size:0.68rem;color:#8fbfa0;margin-bottom:0.4rem">'
                f'{super_parlay["n_partidos"]} partidos · {len(super_parlay["patas"])} entradas combinadas</div>'
                f'{patas_html}'
                f'<div style="font-size:0.75rem;color:#8fbfa0;margin-top:0.6rem;padding-top:0.5rem;'
                f'border-top:1px solid rgba(240,192,64,0.25)">Prob. combinada: '
                f'<b style="color:#e5007d;font-size:0.95rem">{super_parlay["prob_combinada"]:.2f}%</b></div></div>',
                unsafe_allow_html=True,
            )
            st.caption("⚠️ Un boleto con muchas entradas es mucho más difícil de acertar completo — la probabilidad combinada baja rápido entre más entradas se agregan. Solo informativo.")

            if SUPABASE_DISPONIBLE:
                try:
                    # Reutiliza la misma tabla/función que ya usa el
                    # "Parlay del Día" (parlays_historial_ligamx), con un
                    # id propio (superparlay_jornada_N) para no chocar
                    # con ese otro registro — así el tab 🎟️ Parlays los
                    # muestra a ambos sin tocar esa pantalla.
                    selecciones_super_parlay = [
                        {"local": pata["local"], "visitante": pata["visitante"],
                         "jornada": resultado_jornada["jornada"],
                         "mercado": pata["mercado"],
                         "seleccion": pata["seleccion"].replace("✅ ", ""),
                         "confianza": pata["confianza"]}
                        for pata in super_parlay["patas"]
                    ]
                    ok_guardado = guardar_parlay_diario(
                        SUPABASE_URL, SUPABASE_KEY, hoy,
                        selecciones_super_parlay, super_parlay["prob_combinada"],
                        # Con el torneo en el id (salvo el Apertura 2026, cuyas filas ya
                        # existían) para que la J1 de un torneo no pise la del anterior.
                        id_personalizado=("superparlay_jornada_"
                                          + ("" if TORNEO_ACTUAL == TORNEO_LEGADO else f"{TORNEO_ACTUAL}_")
                                          + f"{resultado_jornada['jornada']}"),
                    )
                    st.session_state["ultimo_error_guardado"] = None if ok_guardado else \
                        f"guardar_parlay_diario() devolvió False para superparlay_jornada_{resultado_jornada['jornada']}"
                except Exception as e:
                    # No se muestra directo al usuario (una excepción
                    # técnica en medio de "Simular Jornada" se ve poco
                    # profesional) — queda registrada en session_state,
                    # visible solo en el tab ⚙️ Modelo si hace falta
                    # diagnosticar. Bug real de este tipo ya se detectó
                    # y corrigió una vez (parámetro id_personalizado
                    # faltante en una versión desfasada de
                    # liga_mx_supabase.py) gracias a exponerlo temporal.
                    st.session_state["ultimo_error_guardado"] = f"{type(e).__name__}: {e}"

# ─────────────────────────────────────────────────────────────────────────
# TAB — Resultados reales
# ─────────────────────────────────────────────────────────────────────────
with tab_res:
    st.markdown("#### Resultados registrados")
    st.caption(f"Partidos ya disputados del {NOMBRE_TORNEO}, del más reciente al más viejo · 🟨 amarillas · 🚩 córners · 🟥 rojas (totales del partido).")
    jugados = [p for p in PARTIDOS if p[4] is not None]
    if not jugados:
        st.info("Aún no hay resultados registrados.")
    else:
        # De la jornada más reciente a la más vieja, y dentro de cada una
        # del partido más reciente al más viejo.
        for jn in sorted(set(p[2] for p in jugados), reverse=True):
            st.markdown(f"**{nombre_jornada(jn)}**")
            partidos_jn = sorted(
                (p for p in jugados if p[2] == jn),
                key=lambda p: horario_partido(p[0], p[1], p[2], ""), reverse=True,
            )
            for local, visit, jornada, estadio, res, arb in partidos_jn:
                gh, ga = res
                datos = datos_reales_partido(local, visit, jornada)
                stats_txt = ""
                if datos:
                    # Algunos partidos solo traen córners (ej. Puebla_Guadalajara).
                    if "am" in datos:
                        stats_txt += f" · 🟨 {datos['am']}"
                    if "co" in datos:
                        stats_txt += f" · 🚩 {datos['co']}"
                    if datos.get("ro"):
                        stats_txt += f" · 🟥 {datos['ro']}"
                color = "#0d1f16" if gh != ga else "#0d1827"
                ganador = (f"→ Ganó <b>{local}</b>" if gh > ga else f"→ Ganó <b>{visit}</b>" if ga > gh else "→ <b>Empate</b>")
                st.markdown(
                    f'<div style="background:{color};border-radius:8px;padding:0.5rem 1rem;margin-bottom:0.35rem;font-size:0.88rem">'
                    f'{flag(local)} {local} <b style="font-size:1.1rem;color:#4ade80;margin:0 0.4rem">{gh}–{ga}</b>'
                    f'{visit} {flag(visit)}<span style="color:#6b9b7d;font-size:0.72rem;margin-left:0.8rem">'
                    f'📍 {estadio} · {ganador}{stats_txt}</span></div>', unsafe_allow_html=True,
                )

# ─────────────────────────────────────────────────────────────────────────
# TAB — Historial (predicciones vs resultados reales)
# ─────────────────────────────────────────────────────────────────────────
with tab_hist:
    st.markdown("#### 📈 Historial de predicciones vs resultados reales")
    jugados = [p for p in PARTIDOS if p[4] is not None]
    if not jugados:
        st.info("Aún no hay partidos terminados para calcular accuracy. Se irá llenando conforme avance el torneo.")
    else:
        aciertos_ganador, aciertos_over25, total = 0, 0, 0
        filas = []
        for local, visit, jornada, estadio, res, arb in jugados:
            try:
                r = _simular_rapido_cached(local, visit, PESO_ELO, PESO_ALTITUD, PESO_ARBITRO)
                favorito = local if r["prob_home"] > r["prob_away"] else visit
                gh, ga = res
                ganador_real = local if gh > ga else (visit if ga > gh else "Empate")
                correcto = favorito == ganador_real
                if correcto:
                    aciertos_ganador += 1
                if ((gh + ga) > 2) == (r["prob_over25"] > 50):
                    aciertos_over25 += 1
                total += 1
                filas.append({"partido": f"{flag(local)} {local} vs {flag(visit)} {visit}",
                               "resultado": f"{gh}-{ga}", "favorito": favorito, "real": ganador_real, "ok": correcto})
            except Exception:
                continue
        if total > 0:
            c1, c2, c3 = st.columns(3)
            acc_g = aciertos_ganador / total * 100
            acc_o = aciertos_over25 / total * 100
            with c1:
                st.markdown(f'<div class="metric-box"><div class="metric-val">{acc_g:.1f}%</div>'
                            f'<div class="metric-lbl">Accuracy ganador</div></div>', unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div class="metric-box"><div class="metric-val">{acc_o:.1f}%</div>'
                            f'<div class="metric-lbl">Accuracy Over/Under 2.5</div></div>', unsafe_allow_html=True)
            with c3:
                st.markdown(f'<div class="metric-box"><div class="metric-val">{total}</div>'
                            f'<div class="metric-lbl">Partidos analizados</div></div>', unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            for f in filas:
                icono = "✅" if f["ok"] else "❌"
                color = "#0d2818" if f["ok"] else "#1a0d0d"
                st.markdown(
                    f'<div style="background:{color};border-radius:8px;padding:0.5rem 0.9rem;margin-bottom:0.3rem;'
                    f'font-size:0.82rem">{icono} {f["partido"]} — {f["resultado"]} · Modelo: '
                    f'<b style="color:#e5007d">{f["favorito"]}</b> · Real: {f["real"]}</div>', unsafe_allow_html=True,
                )

# ─────────────────────────────────────────────────────────────────────────
# TAB — Apuestas Hist.
# ─────────────────────────────────────────────────────────────────────────
with tab_hist_ap:
    st.markdown("#### 🎲 Historial de apuestas sugeridas")

    if not SUPABASE_DISPONIBLE:
        st.warning(
            "⚠️ Supabase no está conectado — mostrando solo el historial de **esta sesión** "
            "(se borra al recargar la página). Agrega `SUPABASE_URL_LIGAMX` y `SUPABASE_KEY_LIGAMX` "
            "a los Secrets de Streamlit Cloud para que esto persista de verdad."
        )
        hist = st.session_state["historial_apuestas_sesion"]
        if not hist:
            st.info("Todavía no has simulado ningún partido en esta sesión. Ve al tab Predictor.")
        else:
            for h in reversed(hist):
                st.markdown(
                    f'<div style="background:#111827;border:1px solid #1f4a2e;border-radius:8px;padding:0.5rem 0.9rem;'
                    f'margin-bottom:0.3rem"><span style="color:#e8f0ea;font-size:0.8rem;font-weight:600">'
                    f'{flag(h["local"])} {h["local"]} vs {flag(h["visit"])} {h["visit"]}</span>'
                    f'<span style="color:#6b9b7d;font-size:0.7rem;margin-left:0.8rem">Jornada {h["jornada"]} · {h["hora_registro"]}</span>'
                    f'<div style="font-size:0.75rem;color:#f0c040;margin-top:0.2rem">📋 {h["mercado"]} → {h["seleccion"]} '
                    f'<span style="color:#4ade80">({h["confianza"]:.0f}%)</span></div></div>',
                    unsafe_allow_html=True,
                )
    else:
        historial = cargar_historial_apuestas(SUPABASE_URL, SUPABASE_KEY)
        historial = [h for h in historial if not str(h.get("local", "")).startswith("TBD")]

        if not historial:
            st.info("⏳ Aún no hay apuestas registradas. Se guardan automáticamente cada vez que simulas un partido.")
        else:
            stats = calcular_stats_apuestas(historial)

            # Cada tarjeta es un botón: al tocarla filtra la lista de abajo
            # (Accuracy abre el desglose por jornada y por mercado). Tocar la
            # tarjeta activa otra vez regresa a "todas".
            def _alternar_filtro_ap(clave):
                actual = st.session_state.get("filtro_hist_ap")
                st.session_state["filtro_hist_ap"] = None if actual == clave else clave

            filtro_ap = st.session_state.get("filtro_hist_ap")
            tarjetas_ap = [
                ("accuracy", f'{stats["accuracy"]:.1f}%', None, "Accuracy apuestas"),
                ("aciertos", stats["aciertos"], "#4ade80", "✅ Aciertos"),
                ("fallos", stats["fallos"], "#f87171", "❌ Fallos"),
                ("pendientes", stats["total_pendientes"], None, "⏳ Pendientes"),
                ("nulas", stats.get("total_nulas", 0), "#8fbfa0", "⚪ Nulas (DNB empatado)"),
            ]
            for col, (clave, valor, color_val, etiqueta) in zip(st.columns(5), tarjetas_ap):
                activa = filtro_ap == clave
                estilo_val = f' style="color:{color_val}"' if color_val else ""
                pista = "toca para ver todas" if activa else ("ver desglose" if clave == "accuracy" else "toca para filtrar")
                with col:
                    with st.container(key=f"tarj_ap_{clave}"):
                        st.markdown(
                            f'<div class="metric-box{" metric-box-activa" if activa else ""}">'
                            f'<div class="metric-val"{estilo_val}>{valor}</div>'
                            f'<div class="metric-lbl">{etiqueta}</div>'
                            f'<div class="metric-hint">{pista}</div></div>',
                            unsafe_allow_html=True,
                        )
                        st.button(etiqueta, key=f"btn_ap_{clave}", on_click=_alternar_filtro_ap,
                                  args=(clave,))

            # ── Panel de auto-calibración: ¿el 80% que dice el modelo es
            # realmente 80% de acierto? Desglosado por mercado. ──────────
            stats_mercado = calcular_stats_por_mercado(historial)
            if stats_mercado:
                with st.expander("🎯 Auto-calibración por mercado — ¿el modelo cumple lo que promete?", expanded=False):
                    st.caption(
                        "Compara la confianza promedio que dijo el modelo al sugerir cada mercado contra "
                        "el acierto real una vez que el partido ya se jugó. Solo se muestran mercados con "
                        "3+ apuestas ya evaluadas — con menos, la tasa de acierto es puro ruido."
                    )
                    for fm in stats_mercado:
                        color = ("#c0685a" if fm["brecha"] > 5 else
                                 "#4ade80" if fm["brecha"] < -5 else "#e8f0ea")
                        texto_pendientes = f" · {fm['n_pendientes']} pendientes" if fm["n_pendientes"] else ""
                        st.markdown(
                            f'<div style="background:#111827;border:1px solid #1f4a2e;border-radius:8px;'
                            f'padding:0.6rem 1rem;margin-bottom:0.4rem">'
                            f'<div style="display:flex;justify-content:space-between;align-items:center">'
                            f'<span style="color:#e8f0ea;font-size:0.85rem;font-weight:600">{fm["mercado"]}</span>'
                            f'<span style="font-size:0.7rem;color:#6b9b7d">{fm["n_evaluadas"]} evaluadas{texto_pendientes}</span></div>'
                            f'<div style="font-size:0.78rem;margin-top:0.3rem;color:#8fbfa0">'
                            f'Modelo dijo: <b>{fm["confianza_promedio"]:.1f}%</b> &nbsp;·&nbsp; '
                            f'Acertó de verdad: <b style="color:{color}">{fm["accuracy_real"]:.1f}%</b> '
                            f'({fm["aciertos"]}/{fm["n_evaluadas"]})</div>'
                            f'<div style="font-size:0.72rem;color:{color};margin-top:0.15rem">{fm["diagnostico"]}'
                            f' (brecha: {fm["brecha"]:+.1f} pts)</div></div>',
                            unsafe_allow_html=True,
                        )

            # ── Panel de Brier Score / Calibración global (1X2) ──────────
            historial_predicciones = cargar_historial_predicciones(SUPABASE_URL, SUPABASE_KEY)
            brier_data = calcular_brier_score(historial_predicciones)
            if brier_data["n_evaluadas"] > 0:
                with st.expander("📐 Calibración del modelo (Brier Score) — ¿qué tan confiables son los %?", expanded=False):
                    st.caption(
                        "Brier Score mide qué tan bien calibradas están las probabilidades del modelo, no "
                        "solo si acertó el ganador. 0 = predicciones perfectas · 0.667 = igual que tirar una "
                        "moneda entre 3 opciones · valores claramente por debajo de 0.667 indican que el "
                        "modelo aporta información real."
                    )
                    color_brier = "#4ade80" if brier_data["brier"] < 0.55 else ("#f0c040" if brier_data["brier"] < 0.667 else "#f87171")
                    st.markdown(
                        f'<div class="metric-box" style="max-width:220px"><div class="metric-val" style="color:{color_brier}">'
                        f'{brier_data["brier"]}</div><div class="metric-lbl">Brier Score global · {brier_data["n_evaluadas"]} evaluadas</div></div>',
                        unsafe_allow_html=True,
                    )
                    if brier_data["por_equipo"]:
                        st.markdown("###### Peor calibrados (más partidos primero para que el número sea confiable)")
                        df_brier = pd.DataFrame(brier_data["por_equipo"])
                        df_brier.insert(0, "", df_brier["equipo"].map(flag))
                        df_brier.columns = ["", "Equipo", "Brier promedio", "Partidos evaluados"]
                        st.dataframe(df_brier, width="stretch", hide_index=True)

                    calibracion = calcular_calibracion_por_bin(historial_predicciones)
                    if calibracion:
                        st.markdown("###### Calibración por rango de confianza")
                        st.caption("Brecha negativa = el modelo es prudente (dice menos de lo que en realidad acierta). Brecha positiva = el modelo es sobreconfiado (promete más de lo que cumple).")
                        df_calib = pd.DataFrame(calibracion)
                        df_calib.columns = ["Rango prometido", "Prometido promedio (%)", "Real (%)", "Brecha", "N observaciones"]
                        st.dataframe(df_calib, width="stretch", hide_index=True)

            # ── Desglose de accuracy (tarjeta "Accuracy apuestas") ───────
            if filtro_ap == "accuracy":
                def _desglose_ap(campo):
                    grupos = {}
                    for ap in stats["evaluadas"] + stats["pendientes"]:
                        g = grupos.setdefault(ap.get(campo, "—"), {"a": 0, "f": 0, "p": 0, "conf": []})
                        if ap.get("acierto") is None:
                            g["p"] += 1
                        else:
                            g["a" if ap["acierto"] else "f"] += 1
                            g["conf"].append(float(ap.get("confianza") or 0))
                    filas = []
                    for k, g in grupos.items():
                        n = g["a"] + g["f"]
                        filas.append({
                            "k": k, "Aciertos": g["a"], "Fallos": g["f"], "Pendientes": g["p"],
                            "Accuracy (%)": round(g["a"] / n * 100, 1) if n else None,
                            "Confianza prom. (%)": round(sum(g["conf"]) / n, 1) if n else None,
                        })
                    return filas

                st.markdown("##### 📊 Desglose del accuracy")
                st.caption("Solo cuentan apuestas ya evaluadas; las nulas (DNB empatado) no suman ni restan. "
                           "Con pocas apuestas en una fila, su porcentaje todavía es ruido.")
                d1, d2 = st.columns(2)
                with d1:
                    st.markdown("###### Por jornada")
                    filas_j = sorted(_desglose_ap("jornada"), key=lambda r: -int(r["k"]) if str(r["k"]).isdigit() else 0)
                    df_j = pd.DataFrame(filas_j).rename(columns={"k": "Jornada"})
                    st.dataframe(df_j.drop(columns=["Confianza prom. (%)"]), width="stretch", hide_index=True)
                with d2:
                    st.markdown("###### Por mercado")
                    filas_m = sorted(_desglose_ap("mercado"), key=lambda r: -(r["Aciertos"] + r["Fallos"]))
                    df_m = pd.DataFrame(filas_m).rename(columns={"k": "Mercado"})
                    st.dataframe(df_m, width="stretch", hide_index=True)
                st.markdown("---")

            def _tarjeta_apuesta(ap, estado):
                fondo, borde, icono = {
                    "acierto": ("#0d2818", "transparent", "✅ "),
                    "fallo": ("#1a0d0d", "transparent", "❌ "),
                    "nula": ("#111827", "#3a4a5a", "⚪ "),
                    "pendiente": ("#111827", "#1f4a2e", ""),
                }[estado]
                detalle = f' · {ap.get("resultado_real", "")}' if estado != "pendiente" and ap.get("resultado_real") else ""
                st.markdown(
                    f'<div style="background:{fondo};border:1px solid {borde};border-radius:8px;padding:0.5rem 0.9rem;'
                    f'margin-bottom:0.3rem;font-size:0.8rem">{icono}{flag(ap["local"])} {ap["local"]} vs {flag(ap["visitante"])} {ap["visitante"]} '
                    f'<span style="color:#6b9b7d;font-size:0.7rem;margin-left:0.5rem">J{ap["jornada"]}{detalle}</span>'
                    f'<div style="font-size:0.72rem;color:#f0c040;margin-top:0.2rem">📋 {ap["mercado"]} → {ap["seleccion"]} '
                    f'<span style="color:#4ade80">({ap["confianza"]:.0f}%)</span></div></div>',
                    unsafe_allow_html=True,
                )

            titulos_filtro = {"aciertos": "✅ Aciertos", "fallos": "❌ Fallos",
                              "pendientes": "⏳ Pendientes", "nulas": "⚪ Nulas (DNB empatado)"}
            if filtro_ap in titulos_filtro:
                st.caption(f"Mostrando solo **{titulos_filtro[filtro_ap]}** · toca la tarjeta otra vez para ver todas.")

            if filtro_ap in (None, "accuracy", "aciertos", "fallos"):
                evaluadas_vista = [ap for ap in stats["evaluadas"]
                                   if filtro_ap not in ("aciertos", "fallos")
                                   or bool(ap["acierto"]) == (filtro_ap == "aciertos")]
                if evaluadas_vista:
                    titulo = titulos_filtro.get(filtro_ap, "✅ Apuestas evaluadas")
                    st.markdown(f"##### {titulo} ({len(evaluadas_vista)})")
                    for ap in evaluadas_vista:
                        _tarjeta_apuesta(ap, "acierto" if ap["acierto"] else "fallo")
                elif filtro_ap:
                    st.info("No hay apuestas en este estado todavía.")

            if filtro_ap in (None, "accuracy", "pendientes") and stats["pendientes"]:
                if filtro_ap is None or filtro_ap == "accuracy":
                    st.markdown("---")
                st.markdown(f"##### ⏳ Apuestas pendientes ({len(stats['pendientes'])})")
                for ap in stats["pendientes"]:
                    _tarjeta_apuesta(ap, "pendiente")
            elif filtro_ap == "pendientes":
                st.info("No hay apuestas pendientes.")

            if filtro_ap == "nulas":
                if stats.get("nulas"):
                    st.markdown(f"##### ⚪ Apuestas nulas ({len(stats['nulas'])})")
                    for ap in stats["nulas"]:
                        _tarjeta_apuesta(ap, "nula")
                else:
                    st.info("No hay apuestas nulas.")
        st.markdown(
            '<div class="model-note">🎯 Solo apuestas de confianza ALTA. Tarjetas y córners quedan '
            '"pendientes" hasta que agregues manualmente el resultado real de amarillas/córners '
            '(igual que hacías con DATOS_REALES en el Mundial) — 1X2, doble oportunidad y goles se '
            'evalúan automáticamente en cuanto el partido tiene resultado.</div>',
            unsafe_allow_html=True,
        )

# ─────────────────────────────────────────────────────────────────────────
# TAB — Parlays (historial del "parlay del día" — todas las mejores
# apuestas de cada partido del día, combinadas en una sola)
# ─────────────────────────────────────────────────────────────────────────
with tab_parlays:
    st.markdown("#### 🎟️ Historial de Parlays del Día")
    st.caption(
        "Cada día se arma UN parlay combinando la mejor apuesta (mayor confianza) de "
        "cada partido de esa fecha — igual que ves en el panel de arriba de la página. "
        "Para que el parlay completo 'gane', TODAS sus entradas tienen que acertar."
    )

    if not SUPABASE_DISPONIBLE:
        st.warning(
            "⚠️ Supabase no está conectado — los parlays del día no se pueden guardar ni "
            "consultar en este modo. Conecta `SUPABASE_URL_LIGAMX` y `SUPABASE_KEY_LIGAMX` "
            "en los Secrets de Streamlit Cloud."
        )
    else:
        historial_parlays = cargar_historial_parlays(SUPABASE_URL, SUPABASE_KEY)
        if not historial_parlays:
            st.info("⏳ Aún no hay parlays guardados. Se arma uno automáticamente cada día que haya "
                    "al menos 2 partidos con apuestas de confianza ALTA.")
        else:
            ganados = [p for p in historial_parlays if p.get("resultado") == "ganado"]
            perdidos = [p for p in historial_parlays if p.get("resultado") == "perdido"]
            pendientes_p = [p for p in historial_parlays if p.get("resultado") == "pendiente"]
            evaluados = len(ganados) + len(perdidos)
            accuracy_parlay = (len(ganados) / evaluados * 100) if evaluados else 0.0

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.markdown(f'<div class="metric-box"><div class="metric-val">{accuracy_parlay:.1f}%</div>'
                            f'<div class="metric-lbl">Accuracy parlays</div></div>', unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:#4ade80">{len(ganados)}</div>'
                            f'<div class="metric-lbl">✅ Ganados</div></div>', unsafe_allow_html=True)
            with c3:
                st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:#f87171">{len(perdidos)}</div>'
                            f'<div class="metric-lbl">❌ Perdidos</div></div>', unsafe_allow_html=True)
            with c4:
                st.markdown(f'<div class="metric-box"><div class="metric-val">{len(pendientes_p)}</div>'
                            f'<div class="metric-lbl">⏳ Pendientes</div></div>', unsafe_allow_html=True)

            st.markdown("---")
            for parlay in historial_parlays:
                resultado_p = parlay.get("resultado", "pendiente")
                icono = {"ganado": "✅", "perdido": "❌", "pendiente": "⏳", "reembolsado": "⚪", "parcial": "🔵"}.get(resultado_p, "⏳")
                color = {"ganado": "#0d2818", "perdido": "#1a0d0d", "pendiente": "#111827", "reembolsado": "#1a1a1a", "parcial": "#0d1a2e"}.get(resultado_p, "#111827")
                borde = {"ganado": "#2d6b45", "perdido": "#6b2d2d", "pendiente": "#1f4a2e", "reembolsado": "#3a3a3a", "parcial": "#2d5a8a"}.get(resultado_p, "#1f4a2e")

                selecciones_p = parlay.get("selecciones", [])
                if isinstance(selecciones_p, str):
                    import json as _json
                    try:
                        selecciones_p = _json.loads(selecciones_p)
                    except Exception:
                        selecciones_p = []

                # Distingue el Super Parlay de Jornada (id
                # "superparlay_jornada_N") del Parlay del Día normal (id
                # "parlay_YYYY-MM-DD") — mismo tipo de fila en la misma
                # tabla, pero conviene que el usuario sepa cuál es cuál
                # en la lista en vez de verlos idénticos.
                id_parlay = str(parlay.get("id", ""))
                if id_parlay.startswith("superparlay_jornada_"):
                    etiqueta_tipo = "🏆 Super Parlay de Jornada"
                elif id_parlay.startswith("parlay_partido_"):
                    etiqueta_tipo = "⚽ Parlay de Partido"
                else:
                    etiqueta_tipo = "📅 Parlay del Día"

                patas_html = "".join(
                    f'<div style="font-size:0.72rem;color:#e8f0ea;margin-top:0.15rem">'
                    f'{flag(s.get("local",""))} {s.get("local","")} vs {s.get("visitante","")} — '
                    f'<span style="color:#f0c040">{s.get("mercado","")}</span> → {s.get("seleccion","")} '
                    f'<span style="color:#4ade80">({s.get("confianza",0):.0f}%)</span></div>'
                    for s in selecciones_p
                )
                st.markdown(
                    f'<div style="background:{color};border:1px solid {borde};border-radius:10px;'
                    f'padding:0.8rem 1rem;margin-bottom:0.6rem">'
                    f'<div style="font-size:0.6rem;color:#8fbfa0;letter-spacing:1px;text-transform:uppercase;'
                    f'margin-bottom:0.3rem">{etiqueta_tipo}</div>'
                    f'<div style="display:flex;justify-content:space-between;align-items:center">'
                    f'<span style="font-size:0.85rem;color:#e8f0ea;font-weight:600">{icono} {parlay.get("fecha","")} '
                    f'— {parlay.get("n_partidos", len(selecciones_p))} partidos</span>'
                    f'<span style="font-size:0.7rem;color:#e5007d">Prob. combinada: {parlay.get("prob_combinada",0):.1f}%</span>'
                    f'</div>{patas_html}</div>',
                    unsafe_allow_html=True,
                )
        st.markdown(
            '<div class="model-note">🎟️ Un parlay del día "pierde" si al menos una entrada falla, y '
            '"gana" solo si TODAS las patas aciertan. Las patas de Tarjetas/Córners quedan '
            '"pendientes" hasta que agregues el dato real a DATOS_REALES_LIGAMX.</div>',
            unsafe_allow_html=True,
        )

    # ─────────────────────────────────────────────────────────────────
    # 💵 APUESTAS REALES / ROI — a diferencia de todo lo anterior en
    # este tab (que mide si el MODELO predice bien), esta sección
    # registra apuestas colocadas con DINERO REAL en una casa externa
    # (PlayDoit, etc.) y mide si SEGUIR las recomendaciones da ganancia
    # real — la pregunta que en realidad importa al final del día.
    # Requiere la tabla apuestas_reales_ligamx (ver
    # crear_tabla_apuestas_reales.sql). ────────────────────────────────
    st.markdown("---")
    st.markdown("#### 💵 Apuestas Reales — ROI")
    st.caption(
        "Registro manual de apuestas colocadas con DINERO REAL en una casa externa, siguiendo "
        "recomendaciones del modelo — mide ganancia/pérdida real, no solo si el modelo acertó "
        "la probabilidad."
    )

    if not SUPABASE_DISPONIBLE:
        st.warning("⚠️ Conecta Supabase para registrar y trackear apuestas reales.")
    else:
        apuestas_reales = cargar_apuestas_reales(SUPABASE_URL, SUPABASE_KEY)
        roi = calcular_roi_real(apuestas_reales)

        # Capital inicial con el que se empezó a apostar (fijo, no viene
        # de Supabase — es un dato de referencia del usuario, no algo
        # que cambie por resultado de apuestas). El "saldo actual" es
        # informativo: capital inicial + ganancia/pérdida neta real. El
        # ROI en las métricas de abajo sigue siendo % sobre lo apostado
        # en cada boleto (no sobre este capital), que es la medida
        # correcta de "qué tan bueno es el criterio de apuesta" — mezclar
        # ambas cosas (ROI sobre capital total) daría un número distinto
        # y menos útil para evaluar si vale la pena seguir apostando.
        CAPITAL_INICIAL_MXN = 100.0
        saldo_actual = CAPITAL_INICIAL_MXN + roi["ganancia_neta_total"]
        color_saldo = "#4ade80" if saldo_actual >= CAPITAL_INICIAL_MXN else "#f87171"
        st.markdown(
            f'<div class="metric-box" style="max-width:280px;margin-bottom:0.8rem">'
            f'<div class="metric-val" style="color:{color_saldo}">${saldo_actual:.0f}</div>'
            f'<div class="metric-lbl">Saldo actual (inició con ${CAPITAL_INICIAL_MXN:.0f} MXN)</div></div>',
            unsafe_allow_html=True,
        )

        rc1, rc2, rc3, rc4, rc5, rc6 = st.columns(6)
        color_roi = "#4ade80" if (roi["roi_pct"] or 0) > 0 else ("#f87171" if roi["roi_pct"] is not None else "#8fbfa0")
        with rc1:
            texto_roi = f"{roi['roi_pct']:+.1f}%" if roi["roi_pct"] is not None else "—"
            st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:{color_roi}">{texto_roi}</div>'
                        f'<div class="metric-lbl">ROI real</div></div>', unsafe_allow_html=True)
        with rc2:
            st.markdown(f'<div class="metric-box"><div class="metric-val">${roi["ganancia_neta_total"]:.0f}</div>'
                        f'<div class="metric-lbl">Ganancia neta (MXN)</div></div>', unsafe_allow_html=True)
        with rc3:
            st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:#4ade80">{roi["n_ganadas"]}</div>'
                        f'<div class="metric-lbl">✅ Ganadas</div></div>', unsafe_allow_html=True)
        with rc4:
            st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:#f87171">{roi["n_perdidas"]}</div>'
                        f'<div class="metric-lbl">❌ Perdidas</div></div>', unsafe_allow_html=True)
        with rc5:
            st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:#8fbfa0">{roi.get("n_reembolsadas", 0)}</div>'
                        f'<div class="metric-lbl">⚪ Reembolsadas</div></div>', unsafe_allow_html=True)
        with rc6:
            st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:#5a9fd4">{roi.get("n_parciales", 0)}</div>'
                        f'<div class="metric-lbl">🔵 Parciales (revisar)</div></div>', unsafe_allow_html=True)

        with st.expander("➕ Registrar nueva apuesta real", expanded=False):
            opciones_modo = ["Apuesta individual", "Parlay"]
            if VISION_DISPONIBLE:
                opciones_modo.append("📸 Desde foto")
            modo_registro = st.radio(
                "¿Qué quieres registrar?", opciones_modo,
                horizontal=True, key="modo_registro_apuesta_real",
            )

            if modo_registro == "📸 Desde foto":
                st.caption(
                    "Sube la captura de pantalla de tu boleto (PlayDoit, Caliente, etc.) — Claude va a leer "
                    "la casa, el momio, el monto y las selecciones automáticamente. Revisa siempre los datos "
                    "extraídos antes de guardar, especialmente si la imagen no es muy clara."
                )
                imagen_boleto = st.file_uploader("Captura del boleto", type=["png", "jpg", "jpeg"], key="upload_boleto")
                if imagen_boleto is not None:
                    if st.button("🔍 Extraer datos de la imagen", key="btn_extraer_imagen"):
                        with st.spinner("Leyendo el boleto con Claude..."):
                            resultado_extraccion = extraer_apuesta_de_imagen(
                                ANTHROPIC_API_KEY, imagen_boleto.getvalue(),
                                media_type=imagen_boleto.type or "image/png",
                            )
                        if resultado_extraccion["exito"]:
                            st.session_state["datos_boleto_extraidos"] = resultado_extraccion["datos"]
                            st.success("✅ Datos extraídos — revísalos abajo antes de guardar.")
                        else:
                            st.error(f"No se pudo leer el boleto: {resultado_extraccion['error']}")

                if "datos_boleto_extraidos" in st.session_state:
                    datos_ext = st.session_state["datos_boleto_extraidos"]
                    with st.form("form_apuesta_real_foto"):
                        col_f1, col_f2 = st.columns(2)
                        with col_f1:
                            casa_form_foto = st.text_input("Casa de apuestas", value=datos_ext.get("casa") or "PlayDoit")
                            tipo_form_foto = st.selectbox(
                                "Tipo", ["individual", "sgp", "parlay"],
                                index=["individual", "sgp", "parlay"].index(datos_ext.get("tipo", "individual"))
                                if datos_ext.get("tipo") in ["individual", "sgp", "parlay"] else 0,
                            )
                            momio_form_foto = st.number_input(
                                "Momio (cuota decimal)", min_value=1.01,
                                value=float(datos_ext.get("momio") or 1.50), step=0.01,
                            )
                        with col_f2:
                            monto_form_foto = st.number_input(
                                "Monto apostado (MXN)", min_value=1.0,
                                value=float(datos_ext.get("monto_apostado") or 20.0), step=1.0,
                            )
                            id_boleto_form_foto = st.text_input("ID del boleto", value=datos_ext.get("id_boleto") or "")

                        st.markdown("**Selecciones detectadas** (edítalas si Claude leyó algo mal):")
                        selecciones_editables = []
                        for i, sel in enumerate(datos_ext.get("selecciones", [])):
                            st.caption(f"Selección {i + 1}")
                            col_s1, col_s2 = st.columns(2)
                            with col_s1:
                                local_ed = st.text_input(f"Local {i}", value=sel.get("local") or "", key=f"local_foto_{i}")
                                mercado_ed = st.text_input(f"Mercado {i}", value=sel.get("mercado") or "", key=f"mercado_foto_{i}")
                            with col_s2:
                                visitante_ed = st.text_input(f"Visitante {i}", value=sel.get("visitante") or "", key=f"visitante_foto_{i}")
                                seleccion_ed = st.text_input(f"Selección {i}", value=sel.get("seleccion") or "", key=f"seleccion_foto_{i}")
                            selecciones_editables.append({
                                "local": local_ed, "visitante": visitante_ed,
                                "mercado": mercado_ed, "seleccion": seleccion_ed,
                                # "confianza" no viene de la imagen — si el partido ya se
                                # simuló antes y coincide con el historial, se podría cruzar
                                # más adelante; por ahora queda sin confianza (EV no calculable
                                # para esta apuesta hasta que se complete a mano).
                                "confianza": None,
                            })

                        if st.form_submit_button("Guardar apuesta desde foto"):
                            if selecciones_editables:
                                nuevo_id_foto = guardar_apuesta_real(
                                    SUPABASE_URL, SUPABASE_KEY, casa_form_foto, hoy, tipo_form_foto,
                                    selecciones_editables, momio_form_foto, monto_form_foto,
                                    id_boleto_casa=id_boleto_form_foto or None,
                                )
                                if nuevo_id_foto:
                                    st.success(f"✅ Apuesta registrada desde foto (id: {nuevo_id_foto})")
                                    del st.session_state["datos_boleto_extraidos"]
                                else:
                                    st.error("No se pudo guardar — revisa la conexión a Supabase.")
                            else:
                                st.warning("No se detectó ninguna selección — verifica la imagen o agrégalas manualmente en otro modo.")

            elif modo_registro == "Apuesta individual":
                historial_ap_real = cargar_historial_apuestas(SUPABASE_URL, SUPABASE_KEY)
                opciones_ap = {
                    f'{a.get("local","")} vs {a.get("visitante","")} · {a.get("mercado","")} → '
                    f'{a.get("seleccion","")} (J{a.get("jornada","?")})': a
                    for a in historial_ap_real
                }
                if not opciones_ap:
                    st.caption("Aún no hay apuestas sugeridas guardadas en el historial.")
                else:
                    seleccion_texto = st.selectbox("Elige la apuesta que colocaste", list(opciones_ap.keys()),
                                                    key="select_apuesta_individual")
                    ap_elegida = opciones_ap[seleccion_texto]
                    with st.form("form_apuesta_real_individual"):
                        col_f1, col_f2 = st.columns(2)
                        with col_f1:
                            casa_form = st.text_input("Casa de apuestas", value="PlayDoit")
                            momio_form = st.number_input("Momio (cuota decimal)", min_value=1.01, value=1.50, step=0.01)
                        with col_f2:
                            monto_form = st.number_input("Monto apostado (MXN)", min_value=1.0, value=20.0, step=1.0)
                            id_boleto_form = st.text_input("ID del boleto (opcional)")
                        if st.form_submit_button("Guardar apuesta"):
                            selecciones_form = [{
                                "partido": f'{ap_elegida.get("local","")} vs {ap_elegida.get("visitante","")}',
                                "local": ap_elegida.get("local", ""),
                                "visitante": ap_elegida.get("visitante", ""),
                                "mercado": ap_elegida.get("mercado", ""),
                                "seleccion": ap_elegida.get("seleccion", ""),
                                "confianza": ap_elegida.get("confianza"),
                            }]
                            nuevo_id = guardar_apuesta_real(
                                SUPABASE_URL, SUPABASE_KEY, casa_form, hoy, "individual",
                                selecciones_form, momio_form, monto_form,
                                id_boleto_casa=id_boleto_form or None,
                            )
                            if nuevo_id:
                                st.success(f"✅ Apuesta registrada (id: {nuevo_id})")
                            else:
                                st.error("No se pudo guardar — revisa la conexión a Supabase.")

            else:  # Parlay
                historial_parlays_real = cargar_historial_parlays(SUPABASE_URL, SUPABASE_KEY)
                opciones_parlay = {}
                for p in historial_parlays_real:
                    pid = str(p.get("id", ""))
                    if pid.startswith("superparlay_jornada_"):
                        etiqueta_p = f'🏆 Super Parlay Jornada {pid.split("_")[-1]}'
                    elif pid.startswith("parlay_partido_"):
                        etiqueta_p = f'⚽ Parlay de partido · {p.get("fecha","")}'
                    else:
                        etiqueta_p = f'📅 Parlay del Día · {p.get("fecha","")}'
                    etiqueta_p += f' — {p.get("n_partidos", "?")} entradas ({p.get("prob_combinada", 0):.1f}%)'
                    opciones_parlay[etiqueta_p] = p

                if not opciones_parlay:
                    st.caption("Aún no hay parlays guardados en el historial.")
                else:
                    seleccion_parlay_texto = st.selectbox("Elige el parlay que colocaste", list(opciones_parlay.keys()),
                                                           key="select_parlay_real")
                    parlay_elegido = opciones_parlay[seleccion_parlay_texto]
                    selecciones_preview = parlay_elegido.get("selecciones", [])
                    if isinstance(selecciones_preview, str):
                        import json as _json
                        try:
                            selecciones_preview = _json.loads(selecciones_preview)
                        except Exception:
                            selecciones_preview = []
                    with st.container():
                        for s in selecciones_preview:
                            st.caption(f'• {s.get("local","")} vs {s.get("visitante","")} — {s.get("mercado","")} → {s.get("seleccion","")}')

                    with st.form("form_apuesta_real_parlay"):
                        col_f1, col_f2 = st.columns(2)
                        with col_f1:
                            casa_form_p = st.text_input("Casa de apuestas", value="PlayDoit")
                            momio_form_p = st.number_input("Momio (cuota decimal)", min_value=1.01, value=2.00, step=0.01)
                        with col_f2:
                            monto_form_p = st.number_input("Monto apostado (MXN)", min_value=1.0, value=20.0, step=1.0)
                            id_boleto_form_p = st.text_input("ID del boleto (opcional)")
                        if st.form_submit_button("Guardar parlay"):
                            tipo_p = "sgp" if str(parlay_elegido.get("id", "")).startswith("parlay_partido_") else "parlay"
                            selecciones_form_p = [
                                {"partido": f'{s.get("local","")} vs {s.get("visitante","")}',
                                 "local": s.get("local", ""), "visitante": s.get("visitante", ""),
                                 "mercado": s.get("mercado", ""), "seleccion": s.get("seleccion", ""),
                                 "confianza": s.get("confianza")}
                                for s in selecciones_preview
                            ]
                            nuevo_id_p = guardar_apuesta_real(
                                SUPABASE_URL, SUPABASE_KEY, casa_form_p, hoy, tipo_p,
                                selecciones_form_p, momio_form_p, monto_form_p,
                                id_boleto_casa=id_boleto_form_p or None,
                            )
                            if nuevo_id_p:
                                st.success(f"✅ Parlay registrado (id: {nuevo_id_p})")
                            else:
                                st.error("No se pudo guardar — revisa la conexión a Supabase.")

        if apuestas_reales:
            st.markdown("##### Historial de apuestas reales")
            ev_por_id = {e["id"]: e for e in calcular_ev_apuestas_reales(apuestas_reales)}
            for a in apuestas_reales:
                resultado_a = a.get("resultado", "pendiente")
                icono_a = {"ganado": "✅", "perdido": "❌", "pendiente": "⏳", "reembolsado": "⚪", "parcial": "🔵"}.get(resultado_a, "⏳")
                color_a = {"ganado": "#0d2818", "perdido": "#1a0d0d", "pendiente": "#111827", "reembolsado": "#1a1a1a", "parcial": "#0d1a2e"}.get(resultado_a, "#111827")
                selecciones_a = a.get("selecciones", [])
                if isinstance(selecciones_a, str):
                    import json as _json
                    try:
                        selecciones_a = _json.loads(selecciones_a)
                    except Exception:
                        selecciones_a = []
                texto_sel = " + ".join(
                    f'{s.get("partido","")}: {s.get("mercado","")} → {s.get("seleccion","")}'
                    for s in selecciones_a
                )

                # Badge de EV — compara la probabilidad implícita de TU
                # momio real contra lo que el modelo creía cuando
                # sugirió la apuesta (ver calcular_ev_apuestas_reales()).
                # Vacío si la apuesta se registró antes de que se
                # guardara "confianza" por selección, o si el momio no
                # es válido.
                ev_info = ev_por_id.get(a.get("id"), {})
                badge_ev = ""
                if ev_info.get("ev_pct") is not None:
                    color_ev = "#4ade80" if ev_info["ev_pct"] > 5 else ("#f0c040" if ev_info["ev_pct"] > -5 else "#f87171")
                    signo_ev = "+" if ev_info["ev_pct"] >= 0 else ""
                    badge_ev = (
                        f'<div style="margin-top:0.3rem;font-size:0.68rem;color:{color_ev}">'
                        f'💰 Modelo: {ev_info["prob_modelo_pct"]:.1f}% · Casa implica: {ev_info["prob_implicita_pct"]:.1f}% '
                        f'· EV {signo_ev}{ev_info["ev_pct"]:.1f}%</div>'
                    )

                st.markdown(
                    f'<div style="background:{color_a};border-radius:8px;padding:0.6rem 0.9rem;margin-bottom:0.4rem;font-size:0.8rem">'
                    f'{icono_a} <b>{a.get("casa","")}</b> · {a.get("fecha","")} · momio {a.get("momio","")} · ${a.get("monto_apostado","")} MXN'
                    f'<div style="color:#8fbfa0;font-size:0.72rem;margin-top:0.2rem">{texto_sel}</div>'
                    f'{badge_ev}</div>',
                    unsafe_allow_html=True,
                )

                if resultado_a in ("pendiente", "parcial"):
                    if resultado_a == "parcial":
                        st.caption(
                            "🔵 Resultado mixto: una selección se reembolsó (DNB empatado) y el resto ganó. "
                            "La casa anula esa pata y paga con un momio menor al original — escribe abajo la "
                            "'Ganancia Total' que muestra el boleto (incluye tu apuesta) y presiona Ganada."
                        )
                        pago_casa = st.number_input(
                            "Pago total de la casa (MXN, incluye la apuesta)",
                            min_value=0.0, value=float(a["monto_apostado"]), step=0.01,
                            key=f"pago_{a['id']}",
                        )
                    else:
                        pago_casa = None
                    col_r1, col_r2, col_r3, col_r4 = st.columns(4)
                    with col_r1:
                        if st.button("✅ Ganada", key=f"gano_{a['id']}"):
                            actualizar_resultado_apuesta_real(SUPABASE_URL, SUPABASE_KEY, a["id"], True,
                                                               float(a["momio"]), float(a["monto_apostado"]),
                                                               pago_total_casa=pago_casa)
                            st.rerun()
                    with col_r2:
                        if st.button("❌ Perdida", key=f"perdio_{a['id']}"):
                            actualizar_resultado_apuesta_real(SUPABASE_URL, SUPABASE_KEY, a["id"], False,
                                                               float(a["momio"]), float(a["monto_apostado"]))
                            st.rerun()
                    with col_r3:
                        if st.button("⚪ Reembolsada", key=f"reembolso_{a['id']}",
                                     help="Selección Empate Sin Apuesta (DNB) cuyo partido terminó en empate — el stake se devuelve, no cuenta como ganancia ni pérdida."):
                            marcar_reembolsada_apuesta_real(SUPABASE_URL, SUPABASE_KEY, a["id"])
                            st.rerun()
                    with col_r4:
                        if st.button("🗑️ Eliminar", key=f"del_{a['id']}"):
                            eliminar_apuesta_real(SUPABASE_URL, SUPABASE_KEY, a["id"])
                            st.rerun()
                else:
                    # Ya resuelta (ganada/perdida/reembolsada) — solo se
                    # ofrece eliminar, por si se dio de alta mal (casa,
                    # momio o selección equivocada) y hace falta
                    # corregirlo borrando y volviendo a registrar.
                    if st.button("🗑️ Eliminar (registrada por error)", key=f"del_{a['id']}"):
                        eliminar_apuesta_real(SUPABASE_URL, SUPABASE_KEY, a["id"])
                        st.rerun()
        else:
            st.caption("Aún no hay apuestas reales registradas.")

# ─────────────────────────────────────────────────────────────────────────
# TAB — Tabla / Temporada (posiciones actuales + simular todo el torneo)
# ─────────────────────────────────────────────────────────────────────────
def _racha_ultimos_5() -> dict:
    """
    Últimos 5 resultados de cada equipo como emojis (🟢 G · ⚪ E · 🔴 P),
    del más viejo al más reciente. Ordena por HORARIOS_PARTIDO (fecha
    real) para que los rezagados, como el Queretaro-Monterrey de la J7,
    caigan donde de verdad se jugaron y no por número de jornada.
    """
    jugados = sorted(
        (p for p in PARTIDOS if p[4] is not None),
        key=lambda p: (horario_partido(p[0], p[1], p[2], ""), p[2]),
    )
    racha = {eq: [] for eq in EQUIPOS}
    for local, visit, jornada, estadio, (gh, ga), arbitro in jugados:
        racha.setdefault(local, []).append("🟢" if gh > ga else "⚪" if gh == ga else "🔴")
        racha.setdefault(visit, []).append("🟢" if ga > gh else "⚪" if gh == ga else "🔴")
    return {eq: r[-5:] for eq, r in racha.items()}


def _colorear_liguilla(df: pd.DataFrame):
    """Fondo verde para las primeras 8 filas (zona de Liguilla). Se usa el orden de la fila, no '#', por los empates."""
    def _fila(row):
        estilo = "background-color: #12351f; color: #e8f0ea" if row.name < 8 else ""
        return [estilo] * len(row)
    return df.reset_index(drop=True).style.apply(_fila, axis=1)


with tab_tabla:
    st.markdown("### 📊 Tabla actual — solo partidos ya jugados")
    st.caption("Debe coincidir exactamente con la tabla oficial de Liga MX/ESPN en todo momento.")

    tabla_real, n_jugados = tabla_actual_real()
    if n_jugados == 0:
        st.info("Todavía no hay partidos jugados registrados.")
    else:
        df_real = pd.DataFrame(tabla_real)
        df_real = df_real[["posicion", "equipo", "PJ", "PG", "PE", "PP", "GF", "GC", "DG", "PTS"]]
        df_real.insert(1, "", df_real["equipo"].map(flag))
        df_real.columns = ["#", "", "Club", "PJ", "G", "E", "P", "GF", "GC", "DG", "Pts"]
        rachas = _racha_ultimos_5()
        df_real["Últimos 5"] = df_real["Club"].map(lambda eq: "".join(rachas.get(eq, [])))
        st.dataframe(
            _colorear_liguilla(df_real), width="stretch", hide_index=True,
            column_config={"#": st.column_config.NumberColumn(width="small")},
        )
        st.caption(f"📅 {n_jugados} partido(s) jugado(s) hasta ahora · empatados comparten posición, igual que la tabla oficial")
        st.caption("🟩 Zona de Liguilla (top 8) · Últimos 5: 🟢 ganó · ⚪ empató · 🔴 perdió (el más reciente a la derecha)")

    st.markdown("---")
    st.markdown("### 🔮 Proyección de fin de temporada (simulada)")
    st.caption(
        "Esto SÍ mezcla los resultados reales de arriba con una simulación del resto de la "
        "temporada — te da una idea de cómo podría terminar, pero no es la tabla oficial de hoy."
    )

    # Solo se simula al presionar el botón: Streamlit ejecuta todos los
    # tabs en cada carga, así que antes la temporada completa se simulaba
    # al abrir la página aunque nadie entrara a este tab.
    if st.button("🔮 Simular proyección y Liguilla", key="btn_recalcular_tabla"):
        with st.spinner("Simulando la temporada completa..."):
            st.session_state["resultado_temporada"] = simular_temporada(
                peso_elo=PESO_ELO, peso_altitud=PESO_ALTITUD, peso_arbitro=PESO_ARBITRO)

    if "resultado_temporada" not in st.session_state:
        st.info("Presiona el botón para simular cómo podría terminar la temporada y la Liguilla.")
    else:

        resultado_temp = st.session_state["resultado_temporada"]
        df_tabla = pd.DataFrame(resultado_temp["tabla_final"])
        df_tabla = df_tabla[["posicion", "equipo", "PJ", "PG", "PE", "PP", "GF", "GC", "DG", "PTS"]]
        df_tabla.insert(1, "", df_tabla["equipo"].map(flag))
        df_tabla.columns = ["#", "", "Equipo", "PJ", "PG", "PE", "PP", "GF", "GC", "DG", "Pts"]
        st.dataframe(
            _colorear_liguilla(df_tabla), width="stretch", hide_index=True,
            column_config={"#": st.column_config.NumberColumn(width="small")},
        )
        st.caption("🟩 Los primeros 8 lugares clasifican a la Liguilla (en la proyección)")

        st.markdown("### 🏆 Liguilla simulada (con la tabla de arriba)")
        st.caption(
            "Los partidos ya jugados usan el marcador real (✅); solo se simula lo pendiente (🎲). "
            "Cada serie se decide por global ida + vuelta; en cuartos y semis, con global empatado "
            "avanza el mejor de la tabla, y en la final hay tiempos extra y penales. Es UNA corrida "
            "al azar: para probabilidades usa la simulación de todo el torneo de abajo."
        )
        liguilla = resultado_temp["liguilla"]

        def _render_serie(serie):
            ganador = serie["ganador"]
            nota = {"posicion": " (avanza por posición en la tabla)",
                    "penales": " (tiempos extra / penales)"}.get(serie.get("definida_por"), "")
            definicion = serie.get("definicion_real")
            if definicion and serie.get("partidos"):
                vuelta = serie["partidos"][-1]
                te, pen = definicion.get("tiempo_extra"), definicion.get("penales")
                partes = []
                if te:
                    partes.append(f"tiempo extra {te[0]}-{te[1]}")
                if pen:
                    partes.append(f"penales {pen[0]}-{pen[1]}")
                if partes:
                    nota = f" (vuelta {vuelta['local']}-{vuelta['visita']}: {', '.join(partes)} ✅)"
            st.markdown(f"- {serie['marcador_global']} → **{flag(ganador)} {ganador}**{nota}")
            partidos = serie.get("partidos")
            if partidos:
                detalle = " · ".join(
                    f"{'Ida' if i == 0 else 'Vuelta'}: {p['texto']} {'✅' if p['real'] else '🎲'}"
                    for i, p in enumerate(partidos)
                )
                st.caption(detalle)

        col_cf, col_sf, col_f = st.columns(3)
        with col_cf:
            st.markdown("**Cuartos de Final**")
            for serie in liguilla["cuartos"]:
                _render_serie(serie)
        with col_sf:
            st.markdown("**Semifinales**")
            for serie in liguilla["semis"]:
                _render_serie(serie)
        with col_f:
            st.markdown("**Final**")
            _render_serie(liguilla["final"])
            st.success(f"🏆 Campeón: {flag(liguilla['campeon'])} {liguilla['campeon']}")

    st.markdown("---")
    st.markdown("### 🎲 Simular todo el torneo (Montecarlo)")
    st.caption(
        "Corre la temporada completa (17 jornadas + Liguilla) muchas veces y agrega "
        "probabilidades reales de clasificar y ser campeón — el equivalente de liga regular "
        "a las 10M simulaciones por partido."
    )
    n_temporadas = st.select_slider(
        "Temporadas a simular", options=[100, 500, 1000, 2000, 5000], value=1000, key="n_temporadas_mc"
    )
    if st.button("🎲 Correr simulación de todo el torneo", type="primary"):
        with st.spinner(f"Simulando {n_temporadas:,} temporadas completas..."):
            st.session_state["resultado_montecarlo"] = simular_temporada_montecarlo(
                n=n_temporadas, peso_elo=PESO_ELO, peso_altitud=PESO_ALTITUD, peso_arbitro=PESO_ARBITRO)

    if "resultado_montecarlo" in st.session_state:
        mc = st.session_state["resultado_montecarlo"]
        df_mc = pd.DataFrame([
            {"": flag(eq), "Equipo": eq, "Prob. Liguilla (%)": mc["prob_liguilla"][eq],
             "Prob. Semis (%)": mc.get("prob_semis", {}).get(eq, 0.0),
             "Prob. Final (%)": mc.get("prob_final", {}).get(eq, 0.0),
             "Prob. Campeón (%)": mc["prob_campeon"][eq],
             "Posición promedio": mc["posicion_promedio"][eq]}
            for eq in EQUIPOS
        ]).sort_values("Prob. Campeón (%)", ascending=False).reset_index(drop=True)

        st.dataframe(
            df_mc, width="stretch", hide_index=True,
            column_config={
                "Prob. Liguilla (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
                "Prob. Semis (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
                "Prob. Final (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
                "Prob. Campeón (%)": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f%%"),
            },
        )
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown("**Top 10 — Probabilidad de Liguilla**")
            st.bar_chart(df_mc.nlargest(10, "Prob. Liguilla (%)").set_index("Equipo")["Prob. Liguilla (%)"])
        with col_c2:
            st.markdown("**Top 10 — Probabilidad de Campeón**")
            st.bar_chart(df_mc.nlargest(10, "Prob. Campeón (%)").set_index("Equipo")["Prob. Campeón (%)"])
    else:
        st.info("Presiona el botón para correr la simulación completa del torneo.")

# ─────────────────────────────────────────────────────────────────────────
# TAB — Modelo (informativo, NO editable)
# ─────────────────────────────────────────────────────────────────────────
with tab_info:
    if st.session_state.get("ultimo_error_guardado"):
        with st.expander("🔧 Diagnóstico técnico (solo visible si algo falló al guardar)", expanded=False):
            st.caption(f"Último error al guardar en Supabase: `{st.session_state['ultimo_error_guardado']}`")

    # ── Panel de salud del modelo — resumen ejecutivo siempre visible,
    # no escondido en un expander. Reutiliza los mismos cálculos que ya
    # existen en el tab Apuestas Hist. (calcular_brier_score,
    # calcular_calibracion_por_bin) — un proyecto que muestra su propia
    # calibración con evidencia real, no solo predicciones sueltas,
    # comunica mucho más rigor a quien lo revise. ─────────────────────
    st.markdown("#### 📊 Salud del modelo")
    if SUPABASE_DISPONIBLE:
        historial_pred_salud = cargar_historial_predicciones(SUPABASE_URL, SUPABASE_KEY)
        brier_salud = calcular_brier_score(historial_pred_salud)
        if brier_salud["n_evaluadas"] > 0:
            ll_salud = calcular_log_loss(historial_pred_salud)
            col_s1, col_s1b, col_s2, col_s3 = st.columns(4)
            color_brier_salud = "#4ade80" if brier_salud["brier"] < 0.55 else ("#f0c040" if brier_salud["brier"] < 0.667 else "#f87171")
            with col_s1:
                st.markdown(
                    f'<div class="metric-box"><div class="metric-val" style="color:{color_brier_salud}">'
                    f'{brier_salud["brier"]}</div><div class="metric-lbl">Brier Score (1X2)</div></div>',
                    unsafe_allow_html=True,
                )
            with col_s1b:
                _ll = ll_salud["log_loss"]
                color_ll_salud = "#4ade80" if _ll is not None and _ll < 1.05 else (
                    "#f0c040" if _ll is not None and _ll < ll_salud["referencia_uniforme"] else "#f87171")
                st.markdown(
                    f'<div class="metric-box"><div class="metric-val" style="color:{color_ll_salud}">'
                    f'{_ll if _ll is not None else "—"}</div><div class="metric-lbl">Log-loss (1X2)</div></div>',
                    unsafe_allow_html=True,
                )
            with col_s2:
                st.markdown(
                    f'<div class="metric-box"><div class="metric-val">{brier_salud["n_evaluadas"]}</div>'
                    f'<div class="metric-lbl">Predicciones evaluadas</div></div>',
                    unsafe_allow_html=True,
                )
            with col_s3:
                jornada_actual_salud = detectar_jornada_actual()
                st.markdown(
                    f'<div class="metric-box"><div class="metric-val">{jornada_actual_salud or "—"}</div>'
                    f'<div class="metric-lbl">Jornada actual</div></div>',
                    unsafe_allow_html=True,
                )
            st.caption(
                "Brier Score: 0 = predicciones perfectas · 0.667 = igual que tirar una moneda entre 3 "
                "opciones. Log-loss: 1.099 = igual que la moneda; castiga más los favoritos muy seguros que "
                "fallan. Solo cuentan predicciones guardadas antes de que empezara el partido. Detalle completo (por equipo, por rango de confianza) en 📈 Historial → "
                "🎲 Apuestas sugeridas → Auto-calibración por mercado."
            )

            # ── Comparación contra un modelo baseline (Poisson puro,
            # sin Elo/forma/árbitro/clima) — la prueba más honesta de si
            # toda la calibración adicional realmente mejora las
            # predicciones. Ver liga_mx_algoritmo.simular_partido_
            # baseline() y liga_mx_supabase.comparar_modelo_vs_
            # baseline(). ────────────────────────────────────────────
            comparacion = comparar_modelo_vs_baseline(historial_pred_salud)
            if comparacion["n_evaluadas"] > 0:
                mejora = comparacion["mejora_pct"]
                color_mejora = "#4ade80" if mejora > 5 else ("#f0c040" if mejora > -5 else "#f87171")
                veredicto = (
                    "El modelo completo SÍ mejora claramente sobre el baseline simple." if mejora > 5 else
                    "El modelo y el baseline rinden parecido — la calibración adicional aún no muestra ventaja clara." if mejora > -5 else
                    "⚠️ El baseline simple está rindiendo MEJOR que el modelo completo con esta muestra."
                )
                with st.expander(f"🆚 Modelo completo vs. baseline simple (Poisson puro) — {comparacion['n_evaluadas']} partidos", expanded=False):
                    st.caption(
                        "El baseline usa el mismo promedio de goles de liga para CUALQUIER partido (sin "
                        "Elo, forma real, árbitro, altitud, clima ni sesgo por equipo) — solo la ventaja de "
                        "localía estándar. Si el modelo completo no le gana con claridad, es señal de que "
                        "la ingeniería adicional todavía no se traduce en mejores predicciones."
                    )
                    cb1, cb2, cb3 = st.columns(3)
                    with cb1:
                        st.markdown(f'<div class="metric-box"><div class="metric-val">{comparacion["brier_modelo"]}</div>'
                                    f'<div class="metric-lbl">Brier · Modelo completo</div></div>', unsafe_allow_html=True)
                    with cb2:
                        st.markdown(f'<div class="metric-box"><div class="metric-val">{comparacion["brier_baseline"]}</div>'
                                    f'<div class="metric-lbl">Brier · Baseline simple</div></div>', unsafe_allow_html=True)
                    with cb3:
                        signo = "+" if mejora >= 0 else ""
                        st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:{color_mejora}">{signo}{mejora}%</div>'
                                    f'<div class="metric-lbl">Mejora del modelo</div></div>', unsafe_allow_html=True)
                    st.markdown(f'<div style="color:{color_mejora};font-size:0.8rem;margin-top:0.5rem">{veredicto}</div>', unsafe_allow_html=True)
        else:
            st.caption("Aún no hay suficientes partidos evaluados para calcular la calibración del modelo.")
    else:
        st.caption("Conecta Supabase para ver métricas de calibración real del modelo.")

    # ── Backtesting formal contra el Clausura 2026 COMPLETO (153
    # partidos, 17 jornadas) — muestra mucho más grande y estable que
    # el historial actual del Apertura 2026. Bajo demanda (botón) en
    # vez de automático porque simular 153 partidos toma varios
    # segundos. No depende de Supabase (usa datos fijos de
    # liga_mx_backtesting.py), así que vive fuera del if/else de arriba.
    # Ver liga_mx_backtesting.py para la limitación metodológica
    # honesta (el modelo ya "vio" datos agregados de este mismo torneo
    # al calibrar FUERZA_ATAQUE/FUERZA_DEFENSA). ───────────────────────
    with st.expander("🧪 Backtesting formal — Clausura 2026 completo (153 partidos)", expanded=False):
        st.caption(
            "Corre el modelo actual contra los 153 partidos YA CONOCIDOS del Clausura 2026 completo — "
            "una muestra 30 veces más grande que el historial real del Apertura. ⚠️ Nota metodológica: el "
            "modelo ya usa datos agregados de este mismo torneo (FUERZA_ATAQUE/FUERZA_DEFENSA/tarjetas) "
            "para calibrar sus valores base, así que este resultado está inflado por diseño y sirve SOLO "
            "como sanity check (¿el modelo funciona? ¿supera al menos a un baseline tonto?) — nunca como "
            "señal para ajustar pesos del modelo. Para decisiones reales de calibración, la única fuente "
            "confiable es el historial del Apertura 2026 de arriba, donde cada predicción se hizo antes "
            "de conocer el resultado."
        )
        if st.button("🧪 Correr backtesting (153 partidos)", key="btn_backtesting"):
            with st.spinner("Simulando 153 partidos del Clausura 2026..."):
                from liga_mx_backtesting import correr_backtesting_clausura
                st.session_state["resultado_backtesting"] = correr_backtesting_clausura(n_sims=200_000)

        if "resultado_backtesting" in st.session_state:
            bt = st.session_state["resultado_backtesting"]
            color_bt = "#4ade80" if bt["mejora_pct"] > 5 else ("#f0c040" if bt["mejora_pct"] > -5 else "#f87171")
            bt1, bt2, bt3, bt4 = st.columns(4)
            with bt1:
                st.markdown(f'<div class="metric-box"><div class="metric-val">{bt["brier_modelo"]}</div>'
                            f'<div class="metric-lbl">Brier · Modelo</div></div>', unsafe_allow_html=True)
            with bt2:
                st.markdown(f'<div class="metric-box"><div class="metric-val">{bt["brier_baseline"]}</div>'
                            f'<div class="metric-lbl">Brier · Baseline</div></div>', unsafe_allow_html=True)
            with bt3:
                signo_bt = "+" if bt["mejora_pct"] >= 0 else ""
                st.markdown(f'<div class="metric-box"><div class="metric-val" style="color:{color_bt}">{signo_bt}{bt["mejora_pct"]}%</div>'
                            f'<div class="metric-lbl">Mejora del modelo</div></div>', unsafe_allow_html=True)
            with bt4:
                st.markdown(f'<div class="metric-box"><div class="metric-val">{bt["accuracy_ganador"]}%</div>'
                            f'<div class="metric-lbl">Accuracy favorito</div></div>', unsafe_allow_html=True)
            st.caption(f"Basado en los {bt['n_partidos']} partidos de fase regular del Clausura 2026 completo.")

    n_jugados_salud = n_partidos_procesados(PARTIDOS)
    st.markdown(
        f'<div class="model-note">📅 <b>Datos actualizados:</b> {n_jugados_salud} partidos del {NOMBRE_TORNEO} '
        f'cargados con resultado real · Árbitros: Sofascore + Transfermarkt (temporada 25/26, consultada '
        f'31/ago/2026) + desempeño real del Apertura en vivo · Cuotas: The Odds API '
        f'{"(conectado)" if CUOTAS_MODULO_DISPONIBLE and ODDS_API_KEY else "(no configurado)"} · '
        f'Clima: Visual Crossing {"(conectado)" if CLIMA_MODULO_DISPONIBLE and WEATHER_API_KEY else "(no configurado)"}.</div>',
        unsafe_allow_html=True,
    )

    st.markdown("---")
    st.markdown("#### ¿Cómo funciona el modelo?")
    st.markdown(f"""
El predictor usa **simulación Monte Carlo con distribución de Poisson** — {N_SIMS_PARTIDO:,} simulaciones
por partido, el mismo enfoque que casas de apuestas y modelos académicos serios.

**En cada simulación el modelo combina:**
- **Ataque/Defensa y localía ajustados con los datos** — un modelo de Poisson tipo Dixon-Coles estimado
  por máxima verosimilitud con los 153 partidos del Clausura 2026 (como punto de partida, con menos peso)
  y todos los resultados del Apertura (los más recientes pesan más). Las diferencias entre equipos se
  jalan hacia el promedio de liga hasta que hay evidencia de varios partidos. Ventaja de local estimada:
  ×{math.exp(PARAMS_MOTOR["localia"]):.2f} goles · corrección de marcadores bajos ρ={RHO_DIXON_COLES:.2f}.
  Se re-estima solo cada vez que arranca la app con los resultados de `PARTIDOS`.
- **Corrección de sesgo del propio modelo** — ajuste acotado (±15%) basado en qué tan bien (o mal) ha
  venido prediciendo el modelo a CADA equipo en particular, comparando goles esperados guardados en el
  historial contra los goles reales — separado por local/visita. Solo cuenta predicciones del motor
  actual hechas antes del partido, y se activa con 8+ partidos evaluados en ese rol.
- **Árbitro** — promedio real de tarjetas del árbitro asignado (cuando lo tenemos) vs. el promedio de
  liga ({PROMEDIO_LIGA_AMARILLAS} amarillas/partido)
- **Fatiga Leagues Cup** — reduce el λ ofensivo {(1-FACTOR_FATIGA_LEAGUES_CUP)*100:.0f}% si el equipo jugó
  Leagues Cup en los 7 días previos

Desde noviembre 2026 ya no se suman aparte el bono de altitud, el ×1.12 de localía ni el sesgo
local/visita del Clausura: contaban la ventaja de local tres veces. Re-prediciendo a ciegas los partidos
del Apertura, el motor anterior quedaba peor que poner 33/33/33 en todos los partidos (log-loss 1.23
contra 1.10); este queda en 1.08. El backtest se puede repetir con `liga_mx_walkforward.py`.

**¿Qué se recomienda como apuesta?**
Un umbral **dinámico**: entre 80% y 90% de probabilidad según qué tan avanzado está el torneo (más
partidos jugados = el modelo tiene más evidencia real y el umbral baja hasta el piso de 80%; al arranque
de temporada exige hasta 90%). Todo lo que llegue a ese umbral aparece en "Apuestas sugeridas" (por
partido) y en "Apuestas más fuertes de hoy" (todos los partidos del día) — una sola línea por rubro
(ej. solo la mejor de Total Goles), pero varios rubros distintos pueden aparecer juntos (ej. Total Goles
+ Tarjetas + Córners a la vez si los tres cumplen).

Mercados que evalúa: Resultado (1X2) · Doble Oportunidad (1X/X2) · Empate Sin Apuesta (DNB) · Hándicap
Asiático (-1.0/-2.0 del favorito) · Total de Goles (Over/Under) · Ambos Marcan · Tarjetas · Córners.
No incluye goles por mitades ni resultado al descanso — el modelo simula el partido completo con una sola
λ de Poisson por equipo, no reparte los goles entre el primer y segundo tiempo.

**Pesos actuales del modelo** (fijos, no ajustables desde la interfaz):

| Factor | Peso |
|---|---|
| Diferencias entre equipos | {PESO_ELO} |
| Árbitro | {PESO_ARBITRO} |

**Mercados de apuestas sugeridos:** Resultado (1X2), Doble Oportunidad, Total de Goles (Over/Under),
Ambos Marcan, Tarjetas totales (roja cuenta como 2 amarillas, igual que las casas de apuestas), y Córners.
""")
    st.markdown("---")
    n_jugados = n_partidos_procesados(PARTIDOS)
    st.markdown(f"#### ELO Ratings — 18 equipos (recalibrado con {n_jugados} partidos jugados)")
    sorted_elo = sorted(ELO_ACTUALIZADO.items(), key=lambda x: x[1], reverse=True)
    cols = st.columns(3)
    for i, (equipo, elo) in enumerate(sorted_elo):
        with cols[i % 3]:
            st.markdown(f"{flag(equipo)} **{equipo}** — `{round(elo, 1)}`")

    if n_jugados > 0:
        with st.expander(f"📈 Movimiento de Elo tras los últimos {n_jugados} partidos"):
            movimientos = resumen_movimiento_elo(ELO_BASE, ELO_ACTUALIZADO, top=10)
            for equipo, antes, despues, delta in movimientos:
                color = "#6b9b7d" if delta > 0 else ("#c0685a" if delta < 0 else "#888")
                signo = "+" if delta > 0 else ""
                st.markdown(
                    f"{flag(equipo)} **{equipo}** — {antes} → {despues} "
                    f"<span style='color:{color}'>({signo}{delta})</span>",
                    unsafe_allow_html=True,
                )
