"""
liga_mx_supabase.py — Conexión con Supabase para guardar predicciones y
apuestas del predictor de Liga MX. Mismo patrón que usaste en el
Mundial-predictor, pero apuntando a tablas nuevas (*_ligamx) en un
proyecto de Supabase separado, para no mezclar datos.
"""
import requests
from datetime import datetime, timezone, timedelta
from liga_mx_predictor_skeleton import (DATOS_REALES_LIGAMX, HORARIOS_PARTIDO, buscar_partido,
                                        horario_partido, datos_reales_partido, TORNEO_ACTUAL,
                                        TORNEO_LEGADO, torneo_de_fila, horario_de_torneo)

# Import opcional — liga_mx_algoritmo.py importa cosas del skeleton pero
# no de este módulo, así que no hay dependencia circular real; se deja
# como try/except de todas formas por si algún entorno de pruebas carga
# liga_mx_supabase.py de forma aislada.
# Import diferido (dentro de la función, no al cargar el módulo): cuando
# app.py importa liga_mx_algoritmo primero, este módulo se carga a media
# importación de liga_mx_algoritmo y un import de nivel superior fallaba
# en silencio, dejando el baseline en 33/33/33 en vez del Poisson puro.
def simular_partido_baseline(home_team, away_team):
    try:
        from liga_mx_algoritmo import simular_partido_baseline as _baseline
    except ImportError:
        return {"prob_home": 33.33, "prob_draw": 33.33, "prob_away": 33.34}
    return _baseline(home_team, away_team)


def _version_modelo():
    """VERSION_MODELO de liga_mx_algoritmo (import diferido, mismo motivo)."""
    try:
        from liga_mx_algoritmo import VERSION_MODELO
    except ImportError:
        return None
    return VERSION_MODELO

TZ_MX = timezone(timedelta(hours=-6))

# Columnas agregadas en nov/2026 (ver migracion_calibracion.sql). Si la
# migración todavía no se corrió en Supabase, PostgREST rechaza la fila
# completa por traer una columna desconocida; _enviar() reintenta sin
# ellas para no perder el guardado.
COLUMNAS_NUEVAS = ("version_modelo", "confianza_cruda", "torneo")


def _enviar(metodo: str, url: str, key: str, tabla: str, payload: dict, params: dict = None):
    """POST/PATCH a una tabla; si falla por una de COLUMNAS_NUEVAS que
    aún no existe, reintenta sin esas columnas."""
    prefer = "return=minimal" if metodo == "post" else ""
    resp = getattr(requests, metodo)(f"{url}/rest/v1/{tabla}", headers=_headers(key, prefer=prefer),
                                     params=params, json=payload, timeout=5)
    if resp.status_code >= 400 and any(c in (resp.text or "") for c in COLUMNAS_NUEVAS):
        limpio = {k: v for k, v in payload.items() if k not in COLUMNAS_NUEVAS}
        resp = getattr(requests, metodo)(f"{url}/rest/v1/{tabla}", headers=_headers(key, prefer=prefer),
                                         params=params, json=limpio, timeout=5)
    return resp


def inicio_partido(local: str, visit: str, jornada=None, torneo: str = None):
    """datetime de arranque según HORARIOS_PARTIDO (hora del centro de
    México), o None si no hay horario cargado. Con jornada para no
    confundir un partido de Liguilla con el mismo cruce de la fase
    regular (ver horario_partido() en el skeleton). Con torneo de una
    fila vieja, se busca en el horario de ese torneo (liga_mx_historico),
    no en el calendario actual."""
    if torneo is not None and torneo != TORNEO_ACTUAL:
        horario = horario_de_torneo(local, visit, _a_int(jornada), torneo)
    else:
        horario = horario_partido(local, visit, _a_int(jornada))
    if not horario:
        return None
    try:
        return datetime.strptime(horario, "%Y-%m-%d %H:%M").replace(tzinfo=TZ_MX)
    except ValueError:
        return None


def _a_int(jornada):
    try:
        return int(jornada) if jornada is not None else None
    except (TypeError, ValueError):
        return None


def _mapa_resultados(partidos_jugados) -> dict:
    """{(local, visita, jornada): (gh, ga)}. Con jornada porque en la
    Liguilla cada cruce repite uno de la fase regular."""
    return {(local, visit, jornada): res for local, visit, jornada, estadio, res, arb in partidos_jugados}


def _resultado_y_datos(mapa: dict, local, visit, jornada=None, torneo: str = None):
    """(resultado, datos_reales) del partido de una fila guardada. Sin
    jornada (filas viejas) se toma el partido pendiente de ese cruce o el
    último jugado, así una apuesta de Liguilla nunca se resuelve con el
    resultado del mismo cruce en la fase regular. Una fila de otro
    torneo (torneo = torneo_de_fila(fila)) nunca se resuelve con
    resultados del torneo actual: la J1 de uno no es la J1 del otro."""
    if torneo is not None and torneo != TORNEO_ACTUAL:
        return None, {}
    jornada = _a_int(jornada)
    if jornada is None:
        p = buscar_partido(local, visit)
        jornada = p[2] if p else None
    resultado = mapa.get((local, visit, jornada))
    datos = datos_reales_partido(local, visit, jornada, default={}) if resultado is not None else {}
    return resultado, datos


def partido_ya_empezo(local: str, visit: str, ahora: datetime = None, jornada=None) -> bool:
    inicio = inicio_partido(local, visit, jornada)
    return inicio is not None and inicio <= (ahora or datetime.now(TZ_MX))


def es_fila_pre_partido(fila: dict) -> bool:
    """
    True si la fila (predicción o apuesta) se guardó ANTES de que
    arrancara el partido. Hasta nov/2026 la app simulaba y guardaba
    también los partidos ya jugados al abrirlos, con el propio resultado
    ya metido en el modelo, y eso sobrescribía la predicción a ciegas.
    Esas filas no sirven para medir ni para calibrar. Sin horario o sin
    fecha de guardado no hay forma de saberlo y la fila se conserva.
    """
    inicio = inicio_partido(fila.get("local"), fila.get("visitante"), fila.get("jornada"),
                            torneo_de_fila(fila))
    guardada = fila.get("guardada_en")
    if inicio is None or not guardada:
        return True
    try:
        guardada_dt = datetime.strptime(str(guardada)[:16], "%Y-%m-%d %H:%M").replace(tzinfo=TZ_MX)
    except ValueError:
        return True
    return guardada_dt < inicio


def de_version_actual(filas: list) -> list:
    """Solo las filas guardadas por el motor actual (VERSION_MODELO)."""
    version = _version_modelo()
    if not version:
        return filas
    return [f for f in filas if f.get("version_modelo") == version]


def _headers(key: str, prefer: str = "return=minimal") -> dict:
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": prefer,
    }


def _prefijo_torneo() -> str:
    """"" para el Apertura 2026 (sus filas ya existen con ids sin torneo)
    y "C2027_" etc. después, para que la J1 de un torneo no pise la del
    anterior."""
    return "" if TORNEO_ACTUAL == TORNEO_LEGADO else f"{TORNEO_ACTUAL}_"


def _id_prediccion(local: str, visit: str, jornada: int) -> str:
    return f"pred_{_prefijo_torneo()}{local}_{visit}_J{jornada}".replace(" ", "_")


def _id_apuesta(local: str, visit: str, jornada: int, mercado: str, seleccion: str) -> str:
    """
    Id determinístico basado en el CONTENIDO real de la apuesta
    (mercado + selección), no en su posición dentro de la lista de
    sugerencias de ese partido. Antes se usaba un índice de posición
    (_id_apuesta(local, visit, jornada, i)) — eso causaba que, si el
    mismo partido se simulaba en momentos distintos y el orden de
    mercados sugeridos cambiaba (ej. "Doble Oportunidad" en la
    posición 0 hoy, "Empate Sin Apuesta" en la posición 0 mañana), la
    fila vieja se SOBRESCRIBÍA en Supabase con la nueva — perdiendo
    apuestas reales del historial sin ningún aviso. Con el id basado en
    contenido, cada combinación única (partido, jornada, mercado,
    selección) tiene su propia fila estable; solo se actualiza a sí
    misma si se vuelve a generar exactamente igual (ej. al reabrir la
    app el mismo día), nunca pisa una fila de un mercado distinto.
    """
    import hashlib
    contenido = f"{mercado}|{seleccion}".lower().strip()
    hash_corto = hashlib.md5(contenido.encode()).hexdigest()[:8]
    return f"ap_{_prefijo_torneo()}{local}_{visit}_J{jornada}_{hash_corto}".replace(" ", "_")


def guardar_prediccion(url: str, key: str, local: str, visit: str, jornada: int,
                        r: dict, resultado_real: tuple = None) -> bool:
    """Guarda (o actualiza si ya existe y sigue sin resultado) la
    predicción de un partido. r = salida de simular_partido()."""
    if not (url and key):
        return False
    ahora = datetime.now(TZ_MX)
    if resultado_real is not None or partido_ya_empezo(local, visit, ahora, jornada):
        # Partido ya empezado o jugado: el modelo ya pudo "ver" el
        # resultado (Elo, motor y forma se recalculan con PARTIDOS), así
        # que una predicción hecha ahora no es a ciegas. Los goles reales
        # los llena actualizar_aciertos_pendientes().
        return False
    gh, ga = None, None
    favorito = local if r["prob_home"] > r["prob_away"] else visit
    prob_favorito = max(r["prob_home"], r["prob_away"])

    payload = {
        "id": _id_prediccion(local, visit, jornada),
        "local": local, "visitante": visit, "jornada": jornada, "torneo": TORNEO_ACTUAL,
        "fecha_partido": ahora.strftime("%Y-%m-%d"),
        "guardada_en": ahora.strftime("%Y-%m-%d %H:%M"),
        "prob_local": round(r["prob_home"], 1),
        "prob_empate": round(r["prob_draw"], 1),
        "prob_visitante": round(r["prob_away"], 1),
        "goles_local_esp": round(r["goles_home"], 2),
        "goles_visita_esp": round(r["goles_away"], 2),
        "favorito": favorito,
        "prob_favorito": round(prob_favorito, 1),
        "arbitro": r.get("arbitro", "Sin asignar"),
        "lam_local": r["lam_home"],
        "lam_visitante": r["lam_away"],
        "resultado_real": f"{gh}-{ga}" if gh is not None else None,
        "goles_local": gh, "goles_visitante": ga,
        "version_modelo": _version_modelo(),
    }
    try:
        chk = requests.get(
            f"{url}/rest/v1/predicciones_ligamx",
            headers=_headers(key, prefer=""),
            params={"id": f"eq.{payload['id']}", "select": "id,goles_local"},
            timeout=5,
        )
        if chk.status_code == 200 and not chk.json():
            _enviar("post", url, key, "predicciones_ligamx", payload)
        elif chk.status_code == 200 and chk.json():
            if chk.json()[0].get("goles_local") is not None:
                return False  # ya tiene resultado: nunca se reescribe
            _enviar("patch", url, key, "predicciones_ligamx", payload,
                    params={"id": f"eq.{payload['id']}"})
        return True
    except Exception:
        return False


def guardar_apuestas(url: str, key: str, local: str, visit: str, jornada: int,
                      sugerencias: list, resultado_real: tuple = None) -> int:
    """Guarda las apuestas de nivel ALTA sugeridas para un partido.
    sugerencias = salida de analizar_apuestas()."""
    if not (url and key):
        return 0
    ahora = datetime.now(TZ_MX)
    if resultado_real is not None or partido_ya_empezo(local, visit, ahora, jornada):
        # Mismo criterio que guardar_prediccion(): una apuesta generada
        # con el partido ya empezado no es a ciegas y contaminaría la
        # calibración. Los aciertos de las apuestas pre-partido los
        # marca actualizar_aciertos_pendientes().
        return 0
    gh, ga = None, None
    guardadas = 0

    for i, s in enumerate(sugerencias):
        if s["nivel"] != "ALTA":
            continue
        acierto = None
        es_nulo = False
        if gh is not None:
            datos = datos_reales_partido(local, visit, jornada, default={})
            acierto = evaluar_acierto(s, local, visit, gh, ga,
                                       am_reales=datos.get("am"), co_reales=datos.get("co"))
            if acierto is None and es_apuesta_nula(s, local, visit, gh, ga):
                # Reembolso permanente (partido ya jugado: empate en DNB
                # o empuje en hándicap) — se marca "nulo" explícito para que
                # calcular_stats_apuestas() lo excluya del accuracy sin
                # dejarlo pendiente para siempre (ver misma lógica en
                # actualizar_aciertos_pendientes()).
                es_nulo = True
        payload = {
            "id": _id_apuesta(local, visit, jornada, s["mercado"], s["seleccion"]),
            "local": local, "visitante": visit, "jornada": jornada, "torneo": TORNEO_ACTUAL,
            "fecha_partido": ahora.strftime("%Y-%m-%d"),
            "guardada_en": ahora.strftime("%Y-%m-%d %H:%M"),
            "mercado": s["mercado"],
            "seleccion": s["seleccion"].replace("✅ ", ""),
            "confianza": round(s["confianza"], 1),
            "confianza_cruda": round(s.get("confianza_cruda", s["confianza"]), 1),
            "version_modelo": _version_modelo(),
            "resultado_real": f"{gh}-{ga}" if gh is not None else None,
            "goles_local": gh, "goles_visitante": ga,
            "acierto": acierto,
            "nulo": es_nulo,
        }
        try:
            chk = requests.get(
                f"{url}/rest/v1/apuestas_historial_ligamx",
                headers=_headers(key, prefer=""),
                params={"id": f"eq.{payload['id']}", "select": "id,acierto"},
                timeout=5,
            )
            if chk.status_code == 200 and not chk.json():
                _enviar("post", url, key, "apuestas_historial_ligamx", payload)
                guardadas += 1
            elif chk.status_code == 200 and chk.json():
                # La fila YA existía (ej. se corrió "Simular Jornada" antes
                # para este mismo partido) — SIEMPRE cuenta como
                # "guardada" para efectos del resumen que ve el usuario,
                # sin importar si además se actualizó el acierto. Antes
                # solo se contaba la creación (primer if), así que
                # re-simular una jornada ya guardada mostraba "0 apuestas
                # registradas" aunque los datos siguieran ahí correctos —
                # bug detectado en producción.
                guardadas += 1
                if chk.json()[0].get("acierto") is None and (acierto is not None or es_nulo):
                    requests.patch(
                        f"{url}/rest/v1/apuestas_historial_ligamx",
                        headers=_headers(key, prefer=""),
                        params={"id": f"eq.{payload['id']}"},
                        json={"resultado_real": payload["resultado_real"],
                              "goles_local": gh, "goles_visitante": ga, "acierto": acierto,
                              "nulo": es_nulo},
                        timeout=5,
                    )
        except Exception:
            continue
    return guardadas


def evaluar_acierto(apuesta: dict, local: str, visit: str, gh: int, ga: int,
                     am_reales: int = None, co_reales: int = None) -> bool:
    """
    Evalúa si una apuesta acertó, dado el resultado real (gh, ga) y,
    si están disponibles, las tarjetas/córners reales del partido
    (am_reales, co_reales — vienen de DATOS_REALES_LIGAMX).
    Soporta: Resultado (1X2), Doble Oportunidad, Total Goles, Ambos
    Marcan, Tarjetas, Córners.
    Si el mercado es Tarjetas/Córners pero no tenemos el dato real
    todavía, devuelve None (queda "pendiente" hasta que lo agregues a
    DATOS_REALES_LIGAMX).
    """
    mercado = apuesta["mercado"]
    sel = apuesta["seleccion"].replace("✅ ", "")
    goles_totales = gh + ga

    if mercado == "Resultado (1X2)":
        if f"Gana {local}" in sel:
            return gh > ga
        if f"Gana {visit}" in sel:
            return ga > gh
        return None

    if mercado == "Doble Oportunidad":
        if local in sel and "o Empate" in sel:
            return gh >= ga
        if visit in sel and "o Empate" in sel:
            return ga >= gh
        return None

    if mercado == "Total Goles":
        for linea, umbral in [("0.5", 0), ("1.5", 1), ("2.5", 2), ("3.5", 3)]:
            if linea in sel:
                if "Over" in sel:
                    return goles_totales > umbral
                if "Under" in sel:
                    return goles_totales <= umbral
        return None

    if mercado == "Empate Sin Apuesta":
        if gh == ga:
            return None  # empate → se reembolsa el stake, no cuenta como acierto ni fallo
        if local in sel:
            return gh > ga
        if visit in sel:
            return ga > gh
        return None

    if mercado == "Hándicap Asiático":
        if "-1.0" in sel:
            umbral_cubre, umbral_empuje = 2, 1
        elif "-2.0" in sel:
            umbral_cubre, umbral_empuje = 3, 2
        else:
            return None
        if local in sel:
            diferencia = gh - ga
        elif visit in sel:
            diferencia = ga - gh
        else:
            return None
        if diferencia >= umbral_cubre:
            return True
        if diferencia == umbral_empuje:
            return None  # empuje → se reembolsa el stake
        return False

    if mercado == "Ambos Marcan":
        ambos = gh > 0 and ga > 0
        if "Sí" in sel:
            return ambos
        if "No" in sel:
            return not ambos
        return None

    if mercado == "Tarjetas":
        if am_reales is None:
            return None  # sin dato real todavía → pendiente
        for linea, umbral in [("2.5", 2), ("3.5", 3), ("4.5", 4)]:
            if linea in sel:
                if "Over" in sel:
                    return am_reales > umbral
                if "Under" in sel:
                    return am_reales <= umbral
        return None

    if mercado == "Córners":
        if co_reales is None:
            return None  # sin dato real todavía → pendiente
        for linea, umbral in [("6.5", 6), ("7.5", 7), ("8.5", 8), ("9.5", 9)]:
            if linea in sel:
                if "Over" in sel:
                    return co_reales > umbral
                if "Under" in sel:
                    return co_reales <= umbral
        return None

    return None


def es_apuesta_nula(apuesta: dict, local: str, visit: str, gh: int, ga: int) -> bool:
    """
    True si la apuesta, con el partido YA jugado (gh, ga), se reembolsa:
    Empate Sin Apuesta con empate, o Hándicap Asiático -1.0/-2.0 que
    queda en empuje exacto (gana por 1 / por 2). Es un resultado
    permanente, distinto del None de evaluar_acierto() por falta de dato
    real de tarjetas/córners, que sí se resuelve más adelante.
    """
    mercado = apuesta["mercado"]
    sel = apuesta["seleccion"].replace("✅ ", "")
    if mercado == "Empate Sin Apuesta":
        return gh == ga
    if mercado == "Hándicap Asiático":
        empuje = 1 if "-1.0" in sel else 2 if "-2.0" in sel else None
        if empuje is None:
            return False
        if local in sel:
            return gh - ga == empuje
        if visit in sel:
            return ga - gh == empuje
    return False


def _cargar_tabla_completa(url: str, key: str, tabla: str, pagina: int = 1000) -> list:
    """
    Trae TODAS las filas de una tabla, más recientes primero, paginando
    de `pagina` en `pagina`. Antes se pedía un solo bloque con limit=500:
    con ~4 apuestas ALTA por partido y 9 partidos por jornada, el
    historial pasa de 500 filas a media temporada y lo más viejo dejaba
    de contar para la calibración y los mercados suspendidos sin aviso.
    Si una página falla, devuelve lo que ya se trajo.
    """
    filas = []
    while True:
        try:
            resp = requests.get(
                f"{url}/rest/v1/{tabla}",
                headers=_headers(key, prefer=""),
                params={"select": "*", "order": "guardada_en.desc,id.asc",
                        "limit": pagina, "offset": len(filas)},
                timeout=10,
            )
        except Exception:
            break
        if resp.status_code != 200:
            break
        bloque = resp.json()
        filas += bloque
        if len(bloque) < pagina:
            break
    return filas


def cargar_historial_apuestas(url: str, key: str, solo_pre_partido: bool = True) -> list:
    """Trae el historial de apuestas guardadas. Por default deja fuera
    las generadas con el partido ya empezado (ver es_fila_pre_partido())."""
    if not (url and key):
        return []
    filas = _cargar_tabla_completa(url, key, "apuestas_historial_ligamx")
    return [f for f in filas if es_fila_pre_partido(f)] if solo_pre_partido else filas


def cargar_historial_predicciones(url: str, key: str, solo_pre_partido: bool = True) -> list:
    """
    Trae todo el historial de predicciones 1X2 guardadas (tabla
    predicciones_ligamx) — mismo patrón que cargar_historial_apuestas(),
    pero para las probabilidades crudas de simular_partido() en vez de
    las selecciones de analizar_apuestas(). Es la fuente de datos para
    calcular_brier_score() y calcular_calibracion_por_bin(): ahí es
    donde viven prob_local/prob_empate/prob_visitante junto con
    goles_local/goles_visitante reales una vez jugado el partido.
    """
    if not (url and key):
        return []
    filas = _cargar_tabla_completa(url, key, "predicciones_ligamx")
    return [f for f in filas if es_fila_pre_partido(f)] if solo_pre_partido else filas


def calcular_brier_score(historial_predicciones: list) -> dict:
    """
    Brier score multi-clase (1X2) sobre todas las predicciones ya
    evaluadas (con resultado_real != None) en predicciones_ligamx.

    Fórmula estándar para 3 categorías (local/empate/visitante):
        Brier = promedio( (p_local - y_local)² + (p_empate - y_empate)²
                           + (p_visita - y_visita)² )
    donde y_x vale 1 si esa categoría ocurrió y 0 si no. Rango: 0
    (predicciones perfectas) a 2 (el peor caso posible en 3 clases) —
    para referencia, "tirar una moneda pareja entre las 3" (33/33/33
    siempre) da Brier ≈ 0.667, así que cualquier valor claramente por
    debajo de eso indica que el modelo aporta información real y no
    solo ruido con forma de porcentaje.

    Nota de tipos: Supabase/PostgREST devuelve las columnas numeric
    (prob_local, prob_empate, prob_visitante) como STRING en el JSON
    ("34.5", no 34.5) — cada valor se convierte con float() antes de
    operar; una fila con un valor no convertible se descarta en vez de
    tronar toda la función.

    Devuelve también el desglose de Brier POR EQUIPO (como local y como
    visitante por separado) para detectar si el modelo está mal
    calibrado específicamente para algunos equipos — insumo directo
    para la futura corrección de sesgo por equipo (ver
    calcular_sesgo_por_equipo(), pendiente de construir cuando haya más
    historial evaluado).
    """
    evaluadas = [
        p for p in historial_predicciones
        if p.get("goles_local") is not None and p.get("goles_visitante") is not None
        and p.get("prob_local") is not None
    ]
    if not evaluadas:
        return {"brier": None, "n_evaluadas": 0, "por_equipo": []}

    suma_brier = 0.0
    n_validas = 0
    brier_por_equipo = {}  # equipo -> [suma_brier, n]

    for p in evaluadas:
        try:
            gh, ga = int(p["goles_local"]), int(p["goles_visitante"])
            p_local = float(p["prob_local"]) / 100.0
            p_empate = float(p["prob_empate"]) / 100.0
            p_visita = float(p["prob_visitante"]) / 100.0
        except (TypeError, ValueError):
            continue  # fila con dato faltante/corrupto — se omite, no tumba el cálculo

        y_local = 1.0 if gh > ga else 0.0
        y_empate = 1.0 if gh == ga else 0.0
        y_visita = 1.0 if gh < ga else 0.0

        brier_partido = (p_local - y_local) ** 2 + (p_empate - y_empate) ** 2 + (p_visita - y_visita) ** 2
        suma_brier += brier_partido
        n_validas += 1

        for equipo in (p["local"], p["visitante"]):
            if equipo not in brier_por_equipo:
                brier_por_equipo[equipo] = [0.0, 0]
            brier_por_equipo[equipo][0] += brier_partido
            brier_por_equipo[equipo][1] += 1

    if n_validas == 0:
        return {"brier": None, "n_evaluadas": 0, "por_equipo": []}

    por_equipo = [
        {"equipo": eq, "brier_promedio": round(suma / n, 3), "n_partidos": n}
        for eq, (suma, n) in brier_por_equipo.items()
    ]
    por_equipo.sort(key=lambda f: f["brier_promedio"], reverse=True)

    return {
        "brier": round(suma_brier / n_validas, 3),
        "n_evaluadas": n_validas,
        "por_equipo": por_equipo,
    }


def calcular_log_loss(historial_predicciones: list) -> dict:
    """
    Log-loss 1X2 (promedio de -ln de la probabilidad que el modelo le dio
    al resultado que sí pasó) sobre las predicciones ya evaluadas. Castiga
    mucho más que el Brier las predicciones muy seguras que fallan.
    Referencia: 33/33/33 siempre da ln(3) ≈ 1.099; arriba de eso, el
    modelo está peor que no saber nada.

    Devuelve {"log_loss": float|None, "n_evaluadas": int,
    "referencia_uniforme": 1.099}.
    """
    import math
    suma, n = 0.0, 0
    for p in historial_predicciones:
        if p.get("goles_local") is None or p.get("goles_visitante") is None:
            continue
        try:
            gh, ga = int(p["goles_local"]), int(p["goles_visitante"])
            probs = (float(p["prob_local"]), float(p["prob_empate"]), float(p["prob_visitante"]))
        except (TypeError, ValueError, KeyError):
            continue
        total = sum(probs)
        if total <= 0:
            continue
        ocurrio = 0 if gh > ga else (1 if gh == ga else 2)
        suma += -math.log(max(probs[ocurrio] / total, 1e-6))
        n += 1
    return {"log_loss": round(suma / n, 3) if n else None, "n_evaluadas": n,
            "referencia_uniforme": round(math.log(3), 3)}


def comparar_modelo_vs_baseline(historial_predicciones: list) -> dict:
    """
    Calcula qué Brier Score HUBIERA tenido un modelo "tonto" de
    referencia (ver liga_mx_algoritmo.simular_partido_baseline(): Poisson
    puro con el promedio de liga para ambos equipos, sin Elo, forma
    real, árbitro, altitud, clima ni sesgo por equipo) sobre los MISMOS
    partidos ya evaluados, y lo compara contra el Brier Score real del
    modelo completo.

    Es la prueba más honesta de si toda la ingeniería adicional (Elo,
    forma real, árbitro dinámico, clima, sesgo por equipo...) realmente
    mejora las predicciones, o si un modelo mucho más simple rendiría
    igual o mejor — si "mejora_pct" sale negativo o cercano a 0, es una
    señal seria de que algo en la calibración no está aportando.

    Devuelve:
        {"brier_modelo": float, "brier_baseline": float,
         "mejora_pct": float, "n_evaluadas": int}
    mejora_pct > 0 significa que el modelo real es MEJOR (Brier más
    bajo) que el baseline, en el porcentaje indicado. None si no hay
    partidos evaluados.
    """
    evaluadas = [
        p for p in historial_predicciones
        if p.get("goles_local") is not None and p.get("goles_visitante") is not None
    ]
    if not evaluadas:
        return {"brier_modelo": None, "brier_baseline": None, "mejora_pct": None, "n_evaluadas": 0}

    suma_brier_modelo = 0.0
    suma_brier_baseline = 0.0
    n_validas = 0

    for p in evaluadas:
        try:
            gh, ga = int(p["goles_local"]), int(p["goles_visitante"])
            p_local_modelo = float(p["prob_local"]) / 100.0
            p_empate_modelo = float(p["prob_empate"]) / 100.0
            p_visita_modelo = float(p["prob_visitante"]) / 100.0
        except (TypeError, ValueError, KeyError):
            continue

        y_local = 1.0 if gh > ga else 0.0
        y_empate = 1.0 if gh == ga else 0.0
        y_visita = 1.0 if gh < ga else 0.0

        brier_modelo = (p_local_modelo - y_local) ** 2 + (p_empate_modelo - y_empate) ** 2 + (p_visita_modelo - y_visita) ** 2
        suma_brier_modelo += brier_modelo

        base = simular_partido_baseline(p["local"], p["visitante"])
        p_local_base = base["prob_home"] / 100.0
        p_empate_base = base["prob_draw"] / 100.0
        p_visita_base = base["prob_away"] / 100.0
        brier_baseline = (p_local_base - y_local) ** 2 + (p_empate_base - y_empate) ** 2 + (p_visita_base - y_visita) ** 2
        suma_brier_baseline += brier_baseline

        n_validas += 1

    if n_validas == 0:
        return {"brier_modelo": None, "brier_baseline": None, "mejora_pct": None, "n_evaluadas": 0}

    brier_modelo_prom = suma_brier_modelo / n_validas
    brier_baseline_prom = suma_brier_baseline / n_validas
    mejora_pct = ((brier_baseline_prom - brier_modelo_prom) / brier_baseline_prom * 100) if brier_baseline_prom > 0 else 0.0

    return {
        "brier_modelo": round(brier_modelo_prom, 3),
        "brier_baseline": round(brier_baseline_prom, 3),
        "mejora_pct": round(mejora_pct, 1),
        "n_evaluadas": n_validas,
    }


def calcular_calibracion_por_bin(historial_predicciones: list, ancho_bin: int = 10) -> list:
    """
    Panel de calibración: agrupa TODAS las probabilidades emitidas por
    el modelo (una entrada por cada una de las 3 categorías —
    local/empate/visitante— de cada predicción evaluada) en bins de
    ancho `ancho_bin` (10 puntos por defecto: 50-60%, 60-70%, etc.) y
    compara, dentro de cada bin, el promedio de probabilidad prometida
    contra la frecuencia real con la que esa categoría ocurrió.

    Esto responde la pregunta de fondo de calibración: "de todas las
    veces que el modelo dijo, por ejemplo, 70-80% de confianza en algo,
    ¿de verdad ocurrió ~70-80% de las veces?" — si un bin muestra
    prometido=75% pero real=50%, el modelo está siendo overconfident
    justo en ese rango, y es evidencia dura y accionable (más que solo
    un Brier score global) para decidir, por ejemplo, subir
    UMBRAL_MIN_RECOMENDACION en liga_mx_algoritmo.py.

    Solo incluye bins con al menos 3 observaciones — con menos, el
    porcentaje "real" es demasiado ruidoso para decir algo.
    """
    evaluadas = [
        p for p in historial_predicciones
        if p.get("goles_local") is not None and p.get("goles_visitante") is not None
        and p.get("prob_local") is not None
    ]

    observaciones = []  # (prob_prometida, ocurrio: bool)
    for p in evaluadas:
        try:
            gh, ga = int(p["goles_local"]), int(p["goles_visitante"])
            p_local = float(p["prob_local"])
            p_empate = float(p["prob_empate"])
            p_visita = float(p["prob_visitante"])
        except (TypeError, ValueError):
            continue  # fila con dato faltante/corrupto — se omite
        observaciones.append((p_local, gh > ga))
        observaciones.append((p_empate, gh == ga))
        observaciones.append((p_visita, gh < ga))

    bins = {}
    for prob, ocurrio in observaciones:
        techo_bin = min(int(prob // ancho_bin) * ancho_bin + ancho_bin, 100)
        piso_bin = techo_bin - ancho_bin
        clave = (piso_bin, techo_bin)
        if clave not in bins:
            bins[clave] = {"suma_prometida": 0.0, "n_ocurrio": 0, "n_total": 0}
        bins[clave]["suma_prometida"] += prob
        bins[clave]["n_total"] += 1
        if ocurrio:
            bins[clave]["n_ocurrio"] += 1

    filas = []
    for (piso, techo), datos in sorted(bins.items()):
        if datos["n_total"] < 3:
            continue
        prometido = datos["suma_prometida"] / datos["n_total"]
        real = datos["n_ocurrio"] / datos["n_total"] * 100
        filas.append({
            "rango": f"{piso}-{techo}%",
            "prometido_promedio": round(prometido, 1),
            "real_pct": round(real, 1),
            "brecha": round(prometido - real, 1),
            "n_observaciones": datos["n_total"],
        })

    return filas


PJ_MINIMO_SESGO_EQUIPO = 8  # partidos evaluados mínimo por equipo/rol antes de corregir sesgo
TOPE_CORRECCION_SESGO = 0.15  # ±15% máx — mismo espíritu de tope que el resto del modelo


def calcular_sesgo_por_equipo(historial_predicciones: list,
                               pj_minimo: int = PJ_MINIMO_SESGO_EQUIPO,
                               tope: float = TOPE_CORRECCION_SESGO) -> dict:
    """
    Compara, para cada equipo, cuánto esperaba el modelo que anotara
    (goles_local_esp / goles_visita_esp, guardados en
    predicciones_ligamx por guardar_prediccion()) contra cuánto anotó
    de verdad (goles_local / goles_visitante) — SEPARADO por rol (local
    vs. visitante), porque un equipo puede estar sobreestimado jugando
    en casa y subestimado de visita al mismo tiempo, son sesgos
    independientes.

    Solo devuelve corrección para equipos/rol con pj_minimo (8 por
    defecto) partidos evaluados o más — con menos muestra, la
    diferencia observada es ruido, no señal, y aplicarla metería más
    error del que corrige (el mismo criterio de minimo_evaluadas que ya
    usa calcular_stats_por_mercado(), aquí más estricto porque el
    número que se ajusta —FUERZA_ATAQUE/DEFENSA— alimenta directamente
    a calcular_lambdas() de TODOS los partidos futuros de ese equipo).

    Nota de tipos: igual que calcular_brier_score(), convierte con
    float() cada valor (Supabase/PostgREST los entrega como string) y
    descarta filas con datos faltantes/corruptos en vez de tronar.

    Devuelve:
        {
          "America": {
              "factor_ataque_local": 1.08,   # >1 = anotó más de lo esperado de local
              "factor_ataque_visita": 0.94,  # <1 = anotó menos de lo esperado de visita
              "pj_local": 9, "pj_visita": 8,
          },
          ...
        }
    Solo incluye equipos con al menos un rol (local o visita) que
    alcanzó pj_minimo — los que no, simplemente no aparecen en el
    diccionario, y el llamador (calcular_lambdas()) debe tratar la
    ausencia como "sin corrección" (factor 1.0), nunca como error.
    """
    # acumuladores separados por rol: equipo -> [suma_esp, suma_real, n]
    local_stats = {}
    visita_stats = {}

    # Solo predicciones del motor actual: el sesgo de otro motor no dice
    # nada de este (y con el motor heredado, la localía triple hacía que
    # todos los locales salieran "sobreestimados").
    for p in de_version_actual(historial_predicciones):
        if p.get("goles_local") is None or p.get("goles_visitante") is None:
            continue
        try:
            gh, ga = int(p["goles_local"]), int(p["goles_visitante"])
            esp_local = float(p["goles_local_esp"])
            esp_visita = float(p["goles_visita_esp"])
        except (TypeError, ValueError, KeyError):
            continue

        local = p.get("local")
        visit = p.get("visitante")
        if not local or not visit:
            continue

        if local not in local_stats:
            local_stats[local] = [0.0, 0, 0]
        local_stats[local][0] += esp_local
        local_stats[local][1] += gh
        local_stats[local][2] += 1

        if visit not in visita_stats:
            visita_stats[visit] = [0.0, 0, 0]
        visita_stats[visit][0] += esp_visita
        visita_stats[visit][1] += ga
        visita_stats[visit][2] += 1

    resultado = {}
    equipos = set(local_stats) | set(visita_stats)
    for equipo in equipos:
        entrada = {}
        if equipo in local_stats:
            suma_esp, suma_real, n = local_stats[equipo]
            if n >= pj_minimo and suma_esp > 0:
                razon = suma_real / suma_esp
                entrada["factor_ataque_local"] = max(1 - tope, min(1 + tope, razon))
                entrada["pj_local"] = n
        if equipo in visita_stats:
            suma_esp, suma_real, n = visita_stats[equipo]
            if n >= pj_minimo and suma_esp > 0:
                razon = suma_real / suma_esp
                entrada["factor_ataque_visita"] = max(1 - tope, min(1 + tope, razon))
                entrada["pj_visita"] = n
        if entrada:
            resultado[equipo] = entrada

    return resultado


def calcular_stats_apuestas(historial: list) -> dict:
    """
    accuracy se calcula SOLO sobre apuestas con acierto True/False —
    las marcadas "nulo": True (ver actualizar_aciertos_pendientes():
    selección Empate Sin Apuesta cuyo partido terminó en empate, se
    reembolsa el stake) se excluyen tanto del cálculo de accuracy como
    del conteo de "pendientes" — no afectan el número ni para bien ni
    para mal, y tampoco se quedan pendientes para siempre (antes de
    este campo, se confundían con "falta de dato real" y nunca se
    resolvían).
    """
    nulas = [a for a in historial if a.get("nulo") is True]
    resto = [a for a in historial if not a.get("nulo")]
    evaluadas = [a for a in resto if a.get("acierto") is not None]
    pendientes = [a for a in resto if a.get("acierto") is None]
    aciertos = [a for a in evaluadas if a["acierto"]]
    fallos = [a for a in evaluadas if not a["acierto"]]
    accuracy = (len(aciertos) / len(evaluadas) * 100) if evaluadas else 0.0
    return {
        "accuracy": accuracy,
        "aciertos": len(aciertos),
        "fallos": len(fallos),
        "total_evaluadas": len(evaluadas),
        "total_pendientes": len(pendientes),
        "total_nulas": len(nulas),
        "evaluadas": evaluadas,
        "pendientes": pendientes,
        "nulas": nulas,
    }


def calcular_stats_por_mercado(historial: list, minimo_evaluadas: int = 3) -> list:
    """
    Panel de auto-calibración: compara, mercado por mercado, la confianza
    que dijo el modelo (promedio de "confianza" al momento de sugerir la
    apuesta) contra el acierto REAL una vez que el partido ya se jugó.

    Si el modelo está bien calibrado, "confianza promedio" y "acierto
    real" deberían andar parecidos (ej. dice 85% y acierta ~85% de las
    veces). Si un mercado acierta bastante MENOS de lo que dice, es señal
    de que ese mercado específico está sobre-confiado y su umbral (o su
    fórmula) debería revisarse; si acierta MÁS de lo que dice, el modelo
    se está quedando corto ahí y hay margen para bajar el umbral con
    confianza.

    minimo_evaluadas: no se reporta un mercado hasta que tenga al menos
    este número de apuestas YA evaluadas (con resultado real) — con
    1-2 casos la tasa de acierto no dice nada todavía, es puro ruido.

    Devuelve una lista de dicts, uno por mercado, ordenada de mayor a
    menor "brecha" (|confianza_promedio - accuracy_real|) — así lo
    primero que se ve es el mercado que más se aleja de lo prometido.
    """
    por_mercado = {}
    for a in historial:
        merc = a.get("mercado", "Desconocido")
        por_mercado.setdefault(merc, []).append(a)

    filas = []
    for merc, apuestas_merc in por_mercado.items():
        evaluadas = [a for a in apuestas_merc if a.get("acierto") is not None]
        pendientes = [a for a in apuestas_merc if a.get("acierto") is None and not a.get("nulo")]
        if len(evaluadas) < minimo_evaluadas:
            continue
        aciertos = [a for a in evaluadas if a["acierto"]]
        accuracy_real = len(aciertos) / len(evaluadas) * 100
        confianza_promedio = sum(a.get("confianza", 0) for a in evaluadas) / len(evaluadas)
        brecha = confianza_promedio - accuracy_real
        if brecha > 5:
            diagnostico = "⚠️ Sobre-confiado — acierta menos de lo que dice"
        elif brecha < -5:
            diagnostico = "📈 Conservador — acierta más de lo que dice"
        else:
            diagnostico = "✅ Bien calibrado"
        filas.append({
            "mercado": merc,
            "n_evaluadas": len(evaluadas),
            "n_pendientes": len(pendientes),
            "aciertos": len(aciertos),
            "fallos": len(evaluadas) - len(aciertos),
            "accuracy_real": round(accuracy_real, 1),
            "confianza_promedio": round(confianza_promedio, 1),
            "brecha": round(brecha, 1),
            "diagnostico": diagnostico,
        })

    filas.sort(key=lambda f: abs(f["brecha"]), reverse=True)
    return filas


def _isotonic_fit(pares: list, pesos: list = None) -> list:
    """
    PAVA (Pool Adjacent Violators Algorithm) — ajusta una regresión
    isotónica simple y sin dependencias externas (no requiere scikit-
    learn, que puede no estar en requirements.txt del repo de Streamlit
    Cloud). Implementación directa del algoritmo clásico: produce la
    función monótona no-decreciente que mejor aproxima (mínimos
    cuadrados) los puntos dados, respetando que confianza más alta
    nunca puede mapear a probabilidad calibrada más baja.

    pares: lista de (x, y) YA ordenada por x ascendente, donde x es la
    confianza cruda promedio de un bin e y es el acierto real (0-100)
    de ese mismo bin.

    Devuelve una lista de (x, y_calibrada) del mismo largo que `pares`,
    con y_calibrada ya monótona no-decreciente en x.

    pesos (opcional): cuántas apuestas tiene cada bin. Sin pesos, un bin
    con 1 sola apuesta fallada pesaba lo mismo que uno con 70 y podía
    aplanar toda la curva al fusionarse.
    """
    if not pares:
        return []
    pesos = pesos or [1] * len(pares)
    # Cada "bloque" acumula (suma_y, peso, x_min, x_max) de los puntos
    # que ya se fusionaron por violar la monotonía.
    bloques = [[y * w, w, x, x] for (x, y), w in zip(pares, pesos)]
    i = 0
    while i < len(bloques) - 1:
        if bloques[i][0] / bloques[i][1] > bloques[i + 1][0] / bloques[i + 1][1]:
            suma_y = bloques[i][0] + bloques[i + 1][0]
            peso = bloques[i][1] + bloques[i + 1][1]
            x_min = bloques[i][2]
            x_max = bloques[i + 1][3]
            bloques[i:i + 2] = [[suma_y, peso, x_min, x_max]]
            if i > 0:
                i -= 1  # puede haber creado una nueva violación hacia atrás
        else:
            i += 1

    salida = []
    idx_par = 0
    for suma_y, peso, x_min, x_max in bloques:
        y_bloque = suma_y / peso
        while idx_par < len(pares) and pares[idx_par][0] <= x_max:
            salida.append((pares[idx_par][0], y_bloque))
            idx_par += 1
    return salida


# Mercados que salen solo del motor de goles: cuando cambia el motor
# (VERSION_MODELO), sus apuestas viejas ya no dicen nada del motor nuevo.
# Tarjetas y Córners no dependen del motor de goles y conservan todo su
# historial.
MERCADOS_MOTOR_GOLES = frozenset({"Resultado (1X2)", "Doble Oportunidad", "Empate Sin Apuesta",
                                  "Hándicap Asiático", "Total Goles", "Ambos Marcan"})


def _jornada_int(fila):
    try:
        return int(fila.get("jornada"))
    except (TypeError, ValueError):
        return None


def evidencia_de_arranque(historial: list, evidencia_backtest: list, confianza_minima: float = None) -> list:
    """
    Filas del backtest a ciegas (liga_mx_walkforward.evidencia_backtest())
    que se suman al historial real del motor actual. Solo entran las de
    jornadas ANTERIORES a la primera con apuestas reales del motor actual:
    de ahí en adelante manda lo real y no se cuenta dos veces el mismo
    partido. confianza_minima filtra a lo que sí se habría recomendado.
    """
    if not evidencia_backtest:
        return []
    # Solo filas del torneo actual: la evidencia del backtest es de este
    # torneo, y una J14 del torneo pasado no dice nada de la J1 de este.
    jornadas_reales = [j for j in (_jornada_int(a) for a in de_version_actual(historial)
                                   if torneo_de_fila(a) == TORNEO_ACTUAL) if j is not None]
    corte = min(jornadas_reales) if jornadas_reales else float("inf")
    return [e for e in evidencia_backtest
            if (_jornada_int(e) or 0) < corte
            and (confianza_minima is None or float(e.get("confianza_cruda", 0)) >= confianza_minima)]


def calibrar_confianza_por_mercado(historial: list, minimo_evaluadas: int = 15,
                                    ancho_bin: int = 10, evidencia_backtest: list = None) -> dict:
    """
    RECALIBRACIÓN REAL (no un parche de umbral): para cada mercado con
    evidencia suficiente, ajusta una curva isotónica que convierte
    "confianza cruda del modelo" en "probabilidad real estimada", usando
    el historial real de aciertos/fallos guardado en Supabase — el mismo
    dato que ya alimenta calcular_stats_por_mercado().

    Por qué isotónica y no una curva fija: el castigo de umbral fijo que
    se usaba antes (CASTIGO_MERCADOS_SOBRECONFIADOS en
    liga_mx_algoritmo.py) solo decide SI se muestra una apuesta — no
    corrige el número que el usuario ve en pantalla, y aplica el mismo
    castigo a todos los mercados sin importar qué tan grave sea su
    brecha real (DNB con +24pts de brecha recibía el mismo ajuste que
    Tarjetas con +6pts). La isotónica corrige el NÚMERO mismo, con
    fuerza proporcional a la brecha observada en cada tramo de
    confianza de cada mercado — y es monótona por construcción: nunca
    puede pasar que una confianza cruda más alta termine dando una
    probabilidad calibrada más baja que una confianza cruda menor.

    minimo_evaluadas=15: un poco más estricto que el 8 que usa
    calcular_mercados_suspendidos() — ahí con poca evidencia el peor
    caso es que un mercado bueno se suspenda de más (se corrige solo en
    cuanto hay más datos); aquí con poca evidencia el riesgo es
    AJUSTAR mal el número que ve el usuario con un sesgo que en
    realidad era ruido de muestra chica, así que pide más evidencia
    antes de actuar.

    Devuelve:
        {
          "Empate Sin Apuesta": {
              "bins": [(piso, techo, prometido_prom, calibrado), ...],
              "n_evaluadas": 23,
          },
          ...
        }
    Solo incluye mercados que alcanzaron minimo_evaluadas. El llamador
    (ver aplicar_calibracion()) debe tratar la ausencia de un mercado
    en este dict como "sin calibración disponible todavía" — se usa la
    confianza cruda tal cual, nunca un error.
    """
    # Solo filas del motor actual y con confianza CRUDA guardada: la
    # curva traduce "cruda -> real", así que ajustarla sobre números ya
    # calibrados (como se hacía hasta nov/2026) la deformaba cada ciclo.
    # evidencia_backtest (opcional): apuestas a ciegas del motor actual
    # (ver evidencia_de_arranque()) para no esperar 15 apuestas reales
    # por mercado después de cambiar de motor.
    por_mercado = {}
    for a in de_version_actual(historial) + evidencia_de_arranque(historial, evidencia_backtest):
        if a.get("acierto") is None:
            continue  # solo evidencia YA evaluada, igual que calcular_stats_por_mercado()
        merc = a.get("mercado", "Desconocido")
        try:
            conf = float(a["confianza_cruda"])
        except (TypeError, ValueError, KeyError):
            continue
        por_mercado.setdefault(merc, []).append((conf, 100.0 if a["acierto"] else 0.0))

    resultado = {}
    for merc, obs in por_mercado.items():
        if len(obs) < minimo_evaluadas:
            continue

        # Agrupa en bins de confianza (mismo ancho que calcular_
        # calibracion_por_bin) para suavizar el ruido punto-a-punto
        # antes de ajustar la isotónica — igual que se haría con los
        # puntos de calibración de cualquier modelo de probabilidad.
        bins = {}
        for conf, acierto in obs:
            techo = min(int(conf // ancho_bin) * ancho_bin + ancho_bin, 100)
            piso = techo - ancho_bin
            clave = (piso, techo)
            if clave not in bins:
                bins[clave] = [0.0, 0.0, 0]  # suma_conf, suma_acierto, n
            bins[clave][0] += conf
            bins[clave][1] += acierto
            bins[clave][2] += 1

        if len(bins) < 2:
            continue  # con un solo bin no hay nada que "ordenar" isotónicamente

        puntos, pesos = [], []
        for (piso, techo), (suma_conf, suma_acierto, n) in sorted(bins.items()):
            puntos.append((suma_conf / n, suma_acierto / n))  # (x=confianza prom, y=accuracy real)
            pesos.append(n)

        calibrados = _isotonic_fit(puntos, pesos)
        resultado[merc] = {
            "bins": [(round(x, 1), round(y, 1)) for x, y in calibrados],
            "n_evaluadas": len(obs),
        }

    return resultado


def aplicar_calibracion(mercado: str, confianza_cruda: float, tablas_calibracion: dict) -> float:
    """
    Traduce una confianza cruda de analizar_apuestas() a su probabilidad
    calibrada, usando la tabla isotónica de calibrar_confianza_por_
    mercado() para ese mercado específico.

    Si el mercado no tiene tabla todavía (sin evidencia suficiente), se
    devuelve la cruda. Por debajo del primer bin observado se devuelve
    la menor entre la cruda y el nivel de ese bin; por arriba del último,
    se extrapola con el valor del extremo (constante más allá de los
    datos — una isotónica nunca extrapola con pendiente, solo mantiene
    el último nivel conocido). Si no hay NINGÚN bin para ese mercado,
    devuelve la confianza cruda sin tocar — nunca falla ni inventa un
    número.
    """
    tabla = tablas_calibracion.get(mercado)
    if not tabla or not tabla.get("bins"):
        return confianza_cruda

    bins = tabla["bins"]
    if confianza_cruda <= bins[0][0]:
        # Por debajo del tramo observado no hay evidencia: nunca se SUBE
        # la confianza (antes, una cruda de 18% caía al nivel del primer
        # bin, p. ej. 82%, y se recomendaba). Solo se baja si el primer
        # tramo ya acierta menos que la cruda.
        return min(confianza_cruda, bins[0][1])
    if confianza_cruda >= bins[-1][0]:
        return bins[-1][1]

    # Interpolación lineal entre los dos puntos isotónicos más cercanos
    # — la isotónica ya garantiza monotonía entre ellos, interpolar
    # linealmente dentro de un tramo monótono preserva esa propiedad.
    for (x0, y0), (x1, y1) in zip(bins, bins[1:]):
        if x0 <= confianza_cruda <= x1:
            if x1 == x0:
                return y0
            frac = (confianza_cruda - x0) / (x1 - x0)
            return y0 + frac * (y1 - y0)

    return confianza_cruda  # no debería llegar aquí, pero nunca fallar


def calcular_mercados_suspendidos(historial: list, minimo_evaluadas: int = 8,
                                   piso_accuracy: float = 65.0, brecha_maxima: float = 15.0,
                                   evidencia_backtest: list = None) -> set:
    """
    RETROALIMENTACIÓN AUTOMÁTICA: decide qué mercados debe DEJAR de
    sugerir el modelo por el momento, usando el mismo panel de
    auto-calibración (calcular_stats_por_mercado) pero convertido en una
    regla accionable en vez de solo un reporte para leer.

    Un mercado se suspende si, con al menos `minimo_evaluadas` apuestas
    YA evaluadas (resultado real conocido):
      - su acierto real cae por debajo de `piso_accuracy` (65% por
        defecto — un mercado que decía 80%+ pero acierta menos de 65%
        de las veces está claramente mal calibrado, no es solo mala
        suerte), O
      - la brecha entre lo que prometió y lo que cumplió supera
        `brecha_maxima` puntos (15 por defecto).

    minimo_evaluadas=8 (antes 5) — subido tras observar en producción
    que con 5 evaluadas, fallar solo 2 partidos ya dispara la
    suspensión de un mercado entero (60% de accuracy con 3/5 aciertos es
    la variancia esperable de una muestra tan chica, no necesariamente
    mala calibración real). 8 es el mismo mínimo que ya usa
    calcular_sesgo_por_equipo() para el mismo tipo de decisión — pedir
    más evidencia antes de actuar, ya que suspender es una decisión con
    consecuencia real (deja de aparecer en apuestas sugeridas).

    CLAVE: esto se recalcula desde cero cada vez que se llama, nunca
    queda un mercado "marcado" de forma permanente. En cuanto entren más
    resultados y el acierto real se recupere por encima del piso, el
    mercado se vuelve a sugerir automáticamente solo, sin tocar código.

    MOTOR DE GOLES: los mercados de MERCADOS_MOTOR_GOLES se juzgan solo
    con apuestas del motor actual (VERSION_MODELO) — antes se suspendían
    1X2/Doble Oportunidad/DNB por los fallos del motor heredado, que ya
    no se usa. Mientras el motor actual junta apuestas reales, se suma
    como evidencia su backtest a ciegas (evidencia_backtest, opcional;
    solo las selecciones que habrían pasado el umbral mínimo de 80%).
    Tarjetas y Córners no dependen del motor y usan todo su historial.
    """
    try:
        from liga_mx_algoritmo import UMBRAL_MIN_RECOMENDACION  # diferido: import circular
    except Exception:
        UMBRAL_MIN_RECOMENDACION = 80.0
    juzgables = [a for a in historial if a.get("mercado") not in MERCADOS_MOTOR_GOLES]
    juzgables += [a for a in de_version_actual(historial) if a.get("mercado") in MERCADOS_MOTOR_GOLES]
    juzgables += evidencia_de_arranque(historial, evidencia_backtest, confianza_minima=UMBRAL_MIN_RECOMENDACION)
    stats = calcular_stats_por_mercado(juzgables, minimo_evaluadas=minimo_evaluadas)
    suspendidos = set()
    for fm in stats:
        if fm["accuracy_real"] < piso_accuracy or fm["brecha"] > brecha_maxima:
            suspendidos.add(fm["mercado"])
    return suspendidos


def guardar_parlay_diario(url: str, key: str, fecha: str, selecciones: list, prob_combinada: float,
                           id_personalizado: str = None) -> bool:
    """
    Guarda EL parlay del día (una sola fila por fecha) combinando la
    mejor apuesta de cada partido del día. selecciones = lista de dicts
    con local, visitante, jornada, mercado, seleccion, confianza.

    id_personalizado: opcional — si se pasa, se usa como "id" de la fila
    en vez del default f"parlay_{fecha}". Permite reutilizar esta misma
    función/tabla para variantes que no son "el parlay del día" (ej. el
    Super Parlay de una jornada completa, guardado como
    f"superparlay_jornada_{jornada}" desde app.py) sin duplicar la
    lógica de guardado ni crear una tabla nueva — ambos tipos conviven
    en parlays_historial_ligamx, distinguibles por su prefijo de id.
    """
    if not (url and key) or len(selecciones) < 2:
        return False
    ahora = datetime.now(TZ_MX)
    parlay_id = id_personalizado or f"parlay_{fecha}"
    payload = {
        "id": parlay_id,
        "fecha": fecha,
        "creado_en": ahora.strftime("%Y-%m-%d %H:%M"),
        "selecciones": selecciones,
        "prob_combinada": round(prob_combinada, 1),
        "n_partidos": len(selecciones),
        "resultado": "pendiente",
        "torneo": TORNEO_ACTUAL,
    }
    try:
        chk = requests.get(
            f"{url}/rest/v1/parlays_historial_ligamx",
            headers=_headers(key, prefer=""),
            params={"id": f"eq.{parlay_id}", "select": "id"},
            timeout=5,
        )
        if chk.status_code == 200 and not chk.json():
            _enviar("post", url, key, "parlays_historial_ligamx", payload)
            return True
        if chk.status_code == 200 and chk.json():
            # La fila ya existe (ej. se re-simuló la misma jornada) —
            # actualiza en vez de dejarla congelada con datos viejos.
            # Mismo criterio que se corrigió en guardar_apuestas(): una
            # actualización real cuenta como guardado exitoso.
            requests.patch(
                f"{url}/rest/v1/parlays_historial_ligamx",
                headers=_headers(key, prefer=""),
                params={"id": f"eq.{parlay_id}"},
                json={"selecciones": selecciones, "prob_combinada": round(prob_combinada, 1),
                      "n_partidos": len(selecciones)},
                timeout=5,
            )
            return True
    except Exception:
        pass
    return False


# ─────────────────────────────────────────────────────────────────────────
# APUESTAS REALES — a diferencia de apuestas_historial_ligamx (que
# registra TODAS las sugerencias del modelo, se hayan apostado o no),
# esta tabla es un registro MANUAL de las apuestas que de verdad se
# colocaron con dinero real en una casa externa (PlayDoit, Caliente,
# etc.), siguiendo una recomendación del modelo. Es la única fuente
# capaz de responder la pregunta que realmente importa al final:
# "¿seguir las recomendaciones del modelo da ganancia real en dinero?"
# — el Brier Score y accuracy miden calibración estadística, no ROI.
#
# Requiere la tabla apuestas_reales_ligamx (ver
# crear_tabla_apuestas_reales.sql, correr una vez en el SQL Editor de
# Supabase antes de usar estas funciones).
# ─────────────────────────────────────────────────────────────────────────
def guardar_apuesta_real(url: str, key: str, casa: str, fecha: str, tipo: str,
                          selecciones: list, momio: float, monto_apostado: float,
                          id_boleto_casa: str = None) -> str:
    """
    Registra una apuesta real colocada con dinero real. Genera su
    propio id interno (no depende del id_boleto_casa, que puede no
    estar disponible o repetirse entre casas distintas).

    tipo: "individual" (una sola selección), "sgp" (Same Game Parlay —
    2+ mercados del MISMO partido combinados en una cuota), o "parlay"
    (selecciones de partidos distintos combinadas).

    selecciones: lista de dicts {"local":..., "visitante":...,
    "mercado":..., "seleccion":...} — una entrada por cada pata real
    del boleto (para "individual" es una lista de un solo elemento).

    Devuelve el id generado (string) si se guardó bien, o None si falló
    — a diferencia de otras funciones de este módulo que devuelven
    bool, aquí se necesita el id de vuelta para poder marcar el
    resultado después con actualizar_resultado_apuesta_real().
    """
    if not (url and key) or not selecciones:
        return None
    ahora = datetime.now(TZ_MX)
    apuesta_id = f"real_{casa}_{fecha}_{ahora.strftime('%H%M%S')}".replace(" ", "_")
    payload = {
        "id": apuesta_id,
        "id_boleto_casa": id_boleto_casa,
        "casa": casa,
        "fecha": fecha,
        "tipo": tipo,
        "selecciones": selecciones,
        "momio": momio,
        "monto_apostado": monto_apostado,
        "resultado": "pendiente",
        "creado_en": ahora.strftime("%Y-%m-%d %H:%M"),
        "torneo": TORNEO_ACTUAL,
    }
    try:
        resp = _enviar("post", url, key, "apuestas_reales_ligamx", payload)
        return apuesta_id if resp.status_code in (200, 201) else None
    except Exception:
        return None


def actualizar_resultado_apuesta_real(url: str, key: str, apuesta_id: str, gano: bool,
                                       momio: float, monto_apostado: float,
                                       pago_total_casa: float = None) -> bool:
    """
    Marca una apuesta real como ganada o perdida, y calcula la ganancia
    neta: (monto*momio - monto) si ganó, -monto si perdió. Se llama
    manualmente (no hay forma automática de saber si un boleto de una
    casa externa ganó — a diferencia de apuestas_historial_ligamx, que
    sí se resuelve solo contra PARTIDOS).
    """
    if not (url and key):
        return False
    if gano and pago_total_casa is not None:
        # Boletos con una pata reembolsada (DNB empatado): la casa recalcula
        # el momio sin esa pata, así que el pago real NO es monto*momio.
        # pago_total_casa = lo que la casa muestra como "Ganancia Total"
        # (incluye el stake), p. ej. $50.69 sobre $10 => ganancia neta 40.69.
        ganancia_neta = round(pago_total_casa - monto_apostado, 2)
    else:
        ganancia_neta = round(monto_apostado * (momio - 1), 2) if gano else round(-monto_apostado, 2)
    try:
        resp = requests.patch(
            f"{url}/rest/v1/apuestas_reales_ligamx",
            headers=_headers(key, prefer=""),
            params={"id": f"eq.{apuesta_id}"},
            json={"resultado": "ganado" if gano else "perdido", "ganancia_neta": ganancia_neta},
            timeout=5,
        )
        return resp.status_code == 200
    except Exception:
        return False


def marcar_reembolsada_apuesta_real(url: str, key: str, apuesta_id: str) -> bool:
    """
    Marca una apuesta real como "reembolsada" — el caso de una
    selección Empate Sin Apuesta (DNB) cuyo partido terminó en empate:
    la casa reembolsa el stake, no cuenta como ganancia ni pérdida
    (ganancia_neta = 0.0, no afecta calcular_roi_real()). Botón manual
    de respaldo para los casos que actualizar_apuestas_reales_
    pendientes() no resuelve solo (ver limitación documentada ahí:
    parlays con reembolso mezclado con otras patas).
    """
    if not (url and key):
        return False
    try:
        resp = requests.patch(
            f"{url}/rest/v1/apuestas_reales_ligamx",
            headers=_headers(key, prefer=""),
            params={"id": f"eq.{apuesta_id}"},
            json={"resultado": "reembolsado", "ganancia_neta": 0.0},
            timeout=5,
        )
        return resp.status_code == 200
    except Exception:
        return False


def eliminar_apuesta_real(url: str, key: str, apuesta_id: str) -> bool:
    """
    Borra por completo una apuesta real registrada por error (casa
    equivocada, momio mal tecleado, selección incorrecta, etc.) —
    a diferencia del resto de este módulo, aquí SÍ tiene sentido un
    delete real: es un registro manual del usuario, no una predicción
    del modelo que deba conservarse para auditoría.
    """
    if not (url and key):
        return False
    try:
        resp = requests.delete(
            f"{url}/rest/v1/apuestas_reales_ligamx",
            headers=_headers(key, prefer=""),
            params={"id": f"eq.{apuesta_id}"},
            timeout=5,
        )
        return resp.status_code in (200, 204)
    except Exception:
        return False


def cargar_apuestas_reales(url: str, key: str) -> list:
    """Trae todas las apuestas reales registradas, más recientes primero."""
    if not (url and key):
        return []
    try:
        resp = requests.get(
            f"{url}/rest/v1/apuestas_reales_ligamx",
            headers=_headers(key, prefer=""),
            params={"select": "*", "order": "creado_en.desc", "limit": 500},
            timeout=10,
        )
        return resp.json() if resp.status_code == 200 else []
    except Exception:
        return []


def calcular_roi_real(apuestas_reales: list) -> dict:
    """
    Calcula el ROI real (retorno sobre inversión) de las apuestas
    colocadas con dinero real — la métrica que de verdad importa: no
    "¿el modelo predice bien?" sino "¿seguir sus recomendaciones da
    ganancia?". Solo cuenta apuestas ya resueltas con resultado
    "ganado" o "perdido" — las "reembolsadas" (ver actualizar_apuestas_
    reales_pendientes(): boletos donde una selección Empate Sin Apuesta
    quedó en empate) NO afectan el ROI, ya que ni ganan ni pierden
    dinero real, y se reportan aparte en "n_reembolsadas".

    Devuelve:
        {"total_apostado": float, "ganancia_neta_total": float,
         "roi_pct": float, "n_ganadas": int, "n_perdidas": int,
         "n_reembolsadas": int, "n_pendientes": int}
    roi_pct = ganancia_neta_total / total_apostado * 100 — positivo
    significa ganancia real, negativo significa pérdida real.
    """
    resueltas = [a for a in apuestas_reales if a.get("resultado") in ("ganado", "perdido")]
    pendientes = [a for a in apuestas_reales if a.get("resultado") == "pendiente"]
    reembolsadas = [a for a in apuestas_reales if a.get("resultado") == "reembolsado"]
    parciales = [a for a in apuestas_reales if a.get("resultado") == "parcial"]

    if not resueltas:
        return {"total_apostado": 0.0, "ganancia_neta_total": 0.0, "roi_pct": None,
                "n_ganadas": 0, "n_perdidas": 0, "n_reembolsadas": len(reembolsadas),
                "n_parciales": len(parciales), "n_pendientes": len(pendientes)}

    total_apostado = 0.0
    ganancia_neta_total = 0.0
    n_ganadas = 0
    n_perdidas = 0

    for a in resueltas:
        try:
            monto = float(a["monto_apostado"])
            ganancia = float(a.get("ganancia_neta", 0) or 0)
        except (TypeError, ValueError, KeyError):
            continue
        total_apostado += monto
        ganancia_neta_total += ganancia
        if a["resultado"] == "ganado":
            n_ganadas += 1
        else:
            n_perdidas += 1

    roi_pct = (ganancia_neta_total / total_apostado * 100) if total_apostado > 0 else 0.0

    return {
        "total_apostado": round(total_apostado, 2),
        "ganancia_neta_total": round(ganancia_neta_total, 2),
        "roi_pct": round(roi_pct, 1),
        "n_ganadas": n_ganadas,
        "n_perdidas": n_perdidas,
        "n_reembolsadas": len(reembolsadas),
        "n_parciales": len(parciales),
        "n_pendientes": len(pendientes),
    }


def calcular_ev_apuestas_reales(apuestas_reales: list) -> list:
    """
    Para cada apuesta real registrada, compara la probabilidad IMPLÍCITA
    del momio real de la casa (1/momio) contra la confianza que el
    modelo le había asignado cuando generó la sugerencia (guardada en
    cada selección al momento de registrar la apuesta, ver
    guardar_apuesta_real() / app.py) — mismo cálculo de Expected Value
    que liga_mx_cuotas.calcular_value_bet(), pero con tus momios reales
    de la casa donde de verdad apostaste, en vez de los que trae The
    Odds API.

    Para boletos de una sola pata (individual), el EV es directo. Para
    parlays/SGP (2+ patas), se calcula:
      - prob_modelo_combinada = producto de las confianzas individuales
        de cada pata (asumiendo independencia, mismo criterio que
        armar_parlay()/armar_super_parlay_jornada())
      - EV = (prob_modelo_combinada × momio_del_boleto) - 1
    Esto responde: "¿el momio que me dio la casa por TODO el parlay es
    mejor o peor de lo que el modelo cree que debería pagar?"

    Solo procesa apuestas donde CADA pata tiene su "confianza" guardada
    (ver nota en guardar_apuesta_real) — apuestas registradas antes de
    este cambio, sin ese dato, se omiten con "ev_pct": None en vez de
    inventar un valor.

    Devuelve una lista (mismo orden que la entrada) de dicts:
        {"id": str, "prob_modelo_pct": float | None, "prob_implicita_pct": float,
         "ev_pct": float | None, "tiene_valor": bool}
    """
    resultado = []
    for a in apuestas_reales:
        selecciones = a.get("selecciones", [])
        if isinstance(selecciones, str):
            import json as _json
            try:
                selecciones = _json.loads(selecciones)
            except Exception:
                selecciones = []

        try:
            momio = float(a.get("momio"))
        except (TypeError, ValueError):
            resultado.append({"id": a.get("id"), "prob_modelo_pct": None, "prob_implicita_pct": None,
                               "ev_pct": None, "tiene_valor": False})
            continue

        prob_implicita_pct = round(1.0 / momio * 100, 1) if momio > 0 else None

        confianzas = []
        for s in selecciones:
            c = s.get("confianza")
            if c is None:
                confianzas = None
                break
            try:
                confianzas.append(float(c))
            except (TypeError, ValueError):
                confianzas = None
                break

        if not confianzas:
            resultado.append({"id": a.get("id"), "prob_modelo_pct": None,
                               "prob_implicita_pct": prob_implicita_pct, "ev_pct": None, "tiene_valor": False})
            continue

        prob_modelo_combinada = 1.0
        for c in confianzas:
            prob_modelo_combinada *= c / 100.0
        prob_modelo_pct = round(prob_modelo_combinada * 100, 1)

        ev_pct = round((prob_modelo_combinada * momio - 1.0) * 100, 1)
        resultado.append({
            "id": a.get("id"),
            "prob_modelo_pct": prob_modelo_pct,
            "prob_implicita_pct": prob_implicita_pct,
            "ev_pct": ev_pct,
            "tiene_valor": ev_pct > 5.0,  # mismo umbral que liga_mx_cuotas.UMBRAL_VALUE_EV
        })

    return resultado


def cargar_historial_parlays(url: str, key: str) -> list:
    """Trae todos los parlays diarios guardados, más recientes primero."""
    if not (url and key):
        return []
    try:
        resp = requests.get(
            f"{url}/rest/v1/parlays_historial_ligamx",
            headers=_headers(key, prefer=""),
            params={"select": "*", "order": "fecha.desc", "limit": 200},
            timeout=10,
        )
        return resp.json() if resp.status_code == 200 else []
    except Exception:
        return []


def actualizar_aciertos_pendientes(url: str, key: str, partidos_jugados: list) -> int:
    """
    Barrido masivo al arrancar la sesión (mismo rol que
    actualizar_parlays_pendientes(), pero para predicciones_ligamx y
    apuestas_historial_ligamx): recorre TODAS las predicciones y
    apuestas que todavía no tienen resultado_real cargado en Supabase,
    y si el partido correspondiente ya aparece con resultado en
    partidos_jugados (viene de PARTIDOS, filtrado por p[4] is not None
    en app.py), les llena goles_local/goles_visitante/resultado_real —
    y en el caso de las apuestas, también el campo acierto vía
    evaluar_acierto() (igual que ya hace guardar_apuestas() cuando se
    le pasa resultado_real al momento de simular).

    Esto cubre el caso de partidos que se jugaron mientras el usuario
    no tenía la app abierta — sin este barrido, esas filas se quedarían
    con goles_local=None para siempre, ya que guardar_prediccion()/
    guardar_apuestas() solo actualizan el partido que está en pantalla
    en ese momento.

    Devuelve el número total de filas actualizadas (predicciones +
    apuestas).
    """
    if not (url and key):
        return 0
    mapa_resultados = _mapa_resultados(partidos_jugados)
    if not mapa_resultados:
        return 0

    actualizadas = 0

    # ── 1. predicciones_ligamx pendientes ──────────────────────────────
    try:
        resp = requests.get(
            f"{url}/rest/v1/predicciones_ligamx",
            headers=_headers(key, prefer=""),
            params={"select": "*", "goles_local": "is.null", "limit": 200},
            timeout=10,
        )
        pendientes_pred = resp.json() if resp.status_code == 200 else []
    except Exception:
        pendientes_pred = []

    for pred in pendientes_pred:
        resultado, _ = _resultado_y_datos(mapa_resultados, pred.get("local"), pred.get("visitante"),
                                          pred.get("jornada"), torneo_de_fila(pred))
        if resultado is None:
            continue
        gh, ga = resultado
        try:
            requests.patch(
                f"{url}/rest/v1/predicciones_ligamx",
                headers=_headers(key, prefer=""),
                params={"id": f"eq.{pred['id']}"},
                json={"resultado_real": f"{gh}-{ga}", "goles_local": gh, "goles_visitante": ga},
                timeout=5,
            )
            actualizadas += 1
        except Exception:
            continue

    # ── 2. apuestas_historial_ligamx pendientes ────────────────────────
    try:
        resp = requests.get(
            f"{url}/rest/v1/apuestas_historial_ligamx",
            headers=_headers(key, prefer=""),
            params={"select": "*", "acierto": "is.null", "or": "(nulo.is.null,nulo.is.false)",
                    "limit": 500},
            timeout=10,
        )
        pendientes_ap = resp.json() if resp.status_code == 200 else []
    except Exception:
        pendientes_ap = []

    for ap in pendientes_ap:
        resultado, datos = _resultado_y_datos(mapa_resultados, ap.get("local"), ap.get("visitante"),
                                              ap.get("jornada"), torneo_de_fila(ap))
        if resultado is None:
            continue  # el partido AÚN no se ha jugado — sigue pendiente de verdad
        gh, ga = resultado
        acierto = evaluar_acierto(ap, ap.get("local"), ap.get("visitante"), gh, ga,
                                   am_reales=datos.get("am"), co_reales=datos.get("co"))
        if acierto is None:
            if es_apuesta_nula(ap, ap.get("local"), ap.get("visitante"), gh, ga):
                # El partido YA se jugó y terminó en empate (DNB) o en
                # empuje exacto (hándicap asiático) — esto es un
                # reembolso PERMANENTE (nunca va a "desbloquearse" como
                # sí pasaría con Tarjetas/Córners sin dato todavía). Se
                # marca explícitamente como "nulo" en vez de dejarlo con
                # acierto=None para siempre — antes este caso se
                # confundía con "falta dato real" y quedaba pendiente
                # eternamente, contaminando el conteo de pendientes sin
                # nunca resolverse. calcular_stats_apuestas() debe
                # excluir "nulo" del cálculo de accuracy, igual que ya
                # excluye None, pero sin contarlo como pendiente.
                try:
                    requests.patch(
                        f"{url}/rest/v1/apuestas_historial_ligamx",
                        headers=_headers(key, prefer=""),
                        params={"id": f"eq.{ap['id']}"},
                        json={"resultado_real": f"{gh}-{ga}", "goles_local": gh, "goles_visitante": ga,
                              "acierto": None, "nulo": True},
                        timeout=5,
                    )
                    actualizadas += 1
                except Exception:
                    continue
            continue  # otros None (ej. falta dato real de tarjetas/córners) — sigue pendiente de verdad
        try:
            requests.patch(
                f"{url}/rest/v1/apuestas_historial_ligamx",
                headers=_headers(key, prefer=""),
                params={"id": f"eq.{ap['id']}"},
                json={"resultado_real": f"{gh}-{ga}", "goles_local": gh, "goles_visitante": ga, "acierto": acierto},
                timeout=5,
            )
            actualizadas += 1
        except Exception:
            continue

    return actualizadas


def actualizar_parlays_pendientes(url: str, key: str, partidos_jugados: list) -> int:
    """
    Revisa cada parlay pendiente: si TODAS sus patas ya tienen
    resultado real, evalúa cada una y marca el parlay completo como:
      - 'perdido' si al menos una pata falló (sin importar las demás),
      - 'ganado' si TODAS las patas evaluadas acertaron (True) — ninguna
        reembolsada,
      - 'reembolsado' si TODAS las patas evaluadas son reembolso (ver
        evaluar_acierto(): Empate Sin Apuesta con ese partido
        terminando en empate) — ninguna ganó ni perdió,
      - 'ganado' también si hay una MEZCLA: al menos una pata
        reembolsada y el resto ganadas, ninguna perdida — es lo que hace
        una casa real (PlayDoit anula la pata reembolsada y paga el
        parlay como ganado, verificado con un boleto real). Antes se
        marcaba 'parcial'; ahora ya no, porque aquí no hay dinero de por
        medio (el pago real se ajusta en apuestas_reales_ligamx).

    Si falta el resultado de algún partido de la pata, o falta el dato
    real de tarjetas/córners para evaluar esa pata, se queda pendiente.
    """
    if not (url and key):
        return 0
    mapa_resultados = _mapa_resultados(partidos_jugados)

    try:
        resp = requests.get(
            f"{url}/rest/v1/parlays_historial_ligamx",
            headers=_headers(key, prefer=""),
            params={"select": "*", "resultado": "eq.pendiente", "limit": 100},
            timeout=10,
        )
        pendientes = resp.json() if resp.status_code == 200 else []
    except Exception:
        return 0

    actualizados = 0
    for parlay in pendientes:
        selecciones = parlay.get("selecciones", [])
        if isinstance(selecciones, str):
            import json as _json
            try:
                selecciones = _json.loads(selecciones)
            except Exception:
                continue

        estados = []
        for sel in selecciones:
            resultado, datos = _resultado_y_datos(mapa_resultados, sel.get("local"), sel.get("visitante"),
                                                  sel.get("jornada"), torneo_de_fila(parlay))
            if resultado is None:
                estados.append(None)  # el partido aún no se ha jugado — sigue pendiente de verdad
                continue
            gh, ga = resultado
            acierto = evaluar_acierto(sel, sel.get("local"), sel.get("visitante"), gh, ga,
                                       am_reales=datos.get("am"), co_reales=datos.get("co"))
            estados.append(acierto)

        todos_los_partidos_jugados = all(
            _resultado_y_datos(mapa_resultados, s.get("local"), s.get("visitante"), s.get("jornada"),
                               torneo_de_fila(parlay))[0] is not None
            for s in selecciones
        )

        # estados_evaluados excluye los None que son "partido aún no
        # jugado" — sólo tiene sentido distinguir reembolso/ganado/
        # parcial una vez que TODOS los partidos ya se jugaron.
        if any(e is False for e in estados):
            nuevo_resultado = "perdido"
        elif not todos_los_partidos_jugados:
            continue  # algún partido de la pata sigue sin jugarse — pendiente de verdad
        elif all(e is True for e in estados):
            nuevo_resultado = "ganado"
        elif all(e is None for e in estados):
            nuevo_resultado = "reembolsado"
        elif any(e is True for e in estados) and any(e is None for e in estados):
            # Mezcla ganado + reembolso, ninguna perdida. Confirmado con un
            # boleto real de PlayDoit (Super Parlay Jornada 11): la casa
            # anula la pata reembolsada (cuota 1.00) y marca el parlay
            # como GANADO. Este historial solo mide aciertos del modelo
            # (no dinero), así que se marca igual: "ganado". El estado
            # "parcial" ya no se genera aquí (filas viejas lo conservan).
            nuevo_resultado = "ganado"
        else:
            continue  # caso no cubierto (no debería ocurrir) — se queda pendiente en vez de adivinar

        try:
            requests.patch(
                f"{url}/rest/v1/parlays_historial_ligamx",
                headers=_headers(key, prefer=""),
                params={"id": f"eq.{parlay['id']}"},
                json={"resultado": nuevo_resultado},
                timeout=8,
            )
            actualizados += 1
        except Exception:
            continue
    return actualizados


def actualizar_apuestas_reales_pendientes(url: str, key: str, partidos_jugados: list) -> int:
    """
    Resuelve automáticamente las apuestas reales pendientes (dinero
    real, ver guardar_apuesta_real()) en cuanto TODOS los partidos que
    involucran quedan con resultado real cargado — mismo patrón que
    actualizar_parlays_pendientes(), pero además calcula ganancia_neta
    al resolver (positiva si ganó: monto*(momio-1); negativa si perdió:
    -monto), que parlays_historial_ligamx no necesita porque no trackea
    dinero real.

    Para que una apuesta real "gane", TODAS sus selecciones deben
    acertar (individual = 1 selección, SGP/parlay = 2+) — mismo
    criterio que cualquier boleto de casa de apuestas real. Si falta el
    resultado de algún partido involucrado, o falta el dato real de
    tarjetas/córners para evaluar alguna selección, la apuesta se queda
    pendiente (no se resuelve a medias).

    LIMITACIÓN CONOCIDA — reembolsos dentro de un parlay: si una
    selección es "Empate Sin Apuesta (DNB)" y ESE partido específico
    terminó en empate, evaluar_acierto() devuelve None (se reembolsa esa
    pata, no cuenta como acierto ni fallo) — correcto para un boleto de
    una sola pata. Pero dentro de un parlay/SGP de varias patas, una
    casa real recalcularía el momio del boleto completo quitando esa
    pata reembolsada (ej. un parlay de 3 patas con 1 reembolsada se
    resuelve como parlay de 2). Esta función NO simula ese recálculo:
    si CUALQUIER pata queda en None (ninguna en False), el boleto
    completo se queda "pendiente" indefinidamente en vez de resolverse
    con el momio ajustado — hay que resolverlo a mano en ese caso
    específico (poco frecuente: solo aplica a mercados DNB/Draw No Bet
    dentro de un parlay cuando ese partido termina en empate).

    Requiere que cada selección tenga "local"/"visitante" guardados por
    separado (no solo el texto combinado "partido") — ver app.py,
    guardar_apuesta_real(). Apuestas registradas ANTES de ese cambio no
    tienen ese campo y se omiten silenciosamente (quedan pendientes
    hasta que se borren y se vuelvan a registrar).
    """
    if not (url and key):
        return 0
    mapa_resultados = _mapa_resultados(partidos_jugados)

    try:
        resp = requests.get(
            f"{url}/rest/v1/apuestas_reales_ligamx",
            headers=_headers(key, prefer=""),
            params={"select": "*", "resultado": "eq.pendiente", "limit": 200},
            timeout=10,
        )
        pendientes = resp.json() if resp.status_code == 200 else []
    except Exception:
        return 0

    actualizadas = 0
    for apuesta in pendientes:
        selecciones = apuesta.get("selecciones", [])
        if isinstance(selecciones, str):
            import json as _json
            try:
                selecciones = _json.loads(selecciones)
            except Exception:
                continue

        estados = []          # True (acertó) / False (falló) / None (sin dato — sigue pendiente)
        hay_reembolso = False  # True si alguna pata YA JUGADA quedó en None por empate en DNB (no por falta de datos)
        for sel in selecciones:
            local_sel, visit_sel = sel.get("local"), sel.get("visitante")
            if not local_sel or not visit_sel:
                estados.append(None)  # selección vieja sin local/visitante separados — no se puede evaluar
                continue
            resultado_partido, datos = _resultado_y_datos(mapa_resultados, local_sel, visit_sel,
                                                          sel.get("jornada"), torneo_de_fila(apuesta))
            if resultado_partido is None:
                estados.append(None)  # el partido AÚN no se ha jugado — sigue pendiente de verdad
                continue
            gh, ga = resultado_partido
            acierto = evaluar_acierto(sel, local_sel, visit_sel, gh, ga,
                                       am_reales=datos.get("am"), co_reales=datos.get("co"))
            estados.append(acierto)
            if acierto is None:
                # El partido YA tiene resultado, pero evaluar_acierto()
                # dio None de todas formas — esto pasa específicamente
                # en Empate Sin Apuesta (DNB) cuando ese partido terminó
                # en empate: la pata se reembolsa, no es "falta de dato".
                hay_reembolso = True

        todos_los_partidos_jugados = all(
            _resultado_y_datos(mapa_resultados, s.get("local"), s.get("visitante"), s.get("jornada"),
                               torneo_de_fila(apuesta))[0] is not None
            for s in selecciones if s.get("local") and s.get("visitante")
        )

        if any(e is False for e in estados):
            gano, reembolsado, parcial = False, False, False
        elif estados and all(e is True for e in estados):
            gano, reembolsado, parcial = True, False, False
        elif hay_reembolso and todos_los_partidos_jugados:
            if any(e is True for e in estados):
                # Mezcla real: al menos una pata ganó Y al menos una se
                # reembolsó (ninguna perdió) — decisión explícita del
                # usuario: en vez de forzarlo a "reembolsado" (que
                # escondía la pata ganadora) o inventar un momio
                # recalculado (no verificable con certeza), se marca
                # "parcial" y se deja ganancia_neta en None — el usuario
                # decide manualmente el monto real con los botones de
                # Ganada/Perdida/Reembolsada ya existentes en la interfaz,
                # usando el momio real que la casa haya aplicado a las
                # patas restantes.
                gano, reembolsado, parcial = None, False, True
            else:
                # Todas las selecciones evaluadas son reembolso (ninguna
                # ganó, ninguna perdió) — reembolso total, ganancia $0.
                gano, reembolsado, parcial = None, True, False
        else:
            continue  # sigue pendiente (falta resultado real de algún partido)

        try:
            momio = float(apuesta["momio"])
            monto = float(apuesta["monto_apostado"])
        except (TypeError, ValueError, KeyError):
            continue

        if parcial:
            resultado_final, ganancia_neta = "parcial", None
        elif reembolsado:
            resultado_final, ganancia_neta = "reembolsado", 0.0
        else:
            resultado_final = "ganado" if gano else "perdido"
            ganancia_neta = round(monto * (momio - 1), 2) if gano else round(-monto, 2)

        try:
            requests.patch(
                f"{url}/rest/v1/apuestas_reales_ligamx",
                headers=_headers(key, prefer=""),
                params={"id": f"eq.{apuesta['id']}"},
                json={"resultado": resultado_final, "ganancia_neta": ganancia_neta},
                timeout=8,
            )
            actualizadas += 1
        except Exception:
            continue
    return actualizadas


def guardar_jornada_completa(url: str, key: str, resultado_simulacion: dict) -> dict:
    """
    Guarda en el historial TODOS los partidos que vienen en el paquete
    devuelto por liga_mx_algoritmo.simular_jornada_completa() — un
    guardar_prediccion() + guardar_apuestas() por partido, reutilizando
    exactamente las mismas funciones (y por lo tanto el mismo formato de
    fila) que ya usa el flujo de "un partido a la vez".

    No introduce ninguna tabla ni columna nueva: es un for-loop sobre
    partidos que llama a lo que ya existe, así que
    calcular_mercados_suspendidos() y el resto del panel de
    auto-calibración funcionan sin cambios sobre estas filas.

    resultado_simulacion = salida de simular_jornada_completa().

    Devuelve un resumen para mostrar en la interfaz:
        {
          "jornada": int,
          "partidos_guardados": int,
          "apuestas_guardadas": int,
          "errores": [str, ...],   # local-visitante que fallaron al guardar
        }
    """
    jornada = resultado_simulacion.get("jornada")
    partidos = resultado_simulacion.get("partidos", [])

    resumen = {"jornada": jornada, "partidos_guardados": 0, "apuestas_guardadas": 0, "errores": []}
    if jornada is None or not (url and key):
        return resumen

    for p in partidos:
        local, visit = p["local"], p["visitante"]
        r = p["resultado_sim"]
        apuestas = p["apuestas"]
        try:
            ok_pred = guardar_prediccion(url, key, local, visit, jornada, r)
            n_ap = guardar_apuestas(url, key, local, visit, jornada, apuestas)
            if ok_pred:
                resumen["partidos_guardados"] += 1
            resumen["apuestas_guardadas"] += n_ap
        except Exception as e:
            resumen["errores"].append(f"{local}-{visit}: {e}")

    return resumen

    """
    Recorre PARTIDOS ya jugados y actualiza el campo 'acierto' de
    cualquier apuesta guardada que siga pendiente (acierto=null).
    partidos_jugados = [(local, visit, jornada, estadio, (gh,ga), arbitro), ...]
    """
    if not (url and key):
        return 0
    mapa_resultados = _mapa_resultados(partidos_jugados)

    try:
        resp = requests.get(
            f"{url}/rest/v1/apuestas_historial_ligamx",
            headers=_headers(key, prefer=""),
            params={"select": "*", "acierto": "is.null", "limit": 500},
            timeout=10,
        )
        pendientes = resp.json() if resp.status_code == 200 else []
    except Exception:
        return 0

    actualizadas = 0
    for ap in pendientes:
        resultado, datos = _resultado_y_datos(mapa_resultados, ap["local"], ap["visitante"], ap.get("jornada"),
                                              torneo_de_fila(ap))
        if resultado is None:
            continue
        gh, ga = resultado
        acierto = evaluar_acierto(ap, ap["local"], ap["visitante"], gh, ga,
                                   am_reales=datos.get("am"), co_reales=datos.get("co"))
        if acierto is None:
            continue
        try:
            requests.patch(
                f"{url}/rest/v1/apuestas_historial_ligamx",
                headers=_headers(key, prefer=""),
                params={"id": f"eq.{ap['id']}"},
                json={"resultado_real": f"{gh}-{ga}", "goles_local": gh,
                      "goles_visitante": ga, "acierto": acierto},
                timeout=8,
            )
            actualizadas += 1
        except Exception:
            continue
    return actualizadas
