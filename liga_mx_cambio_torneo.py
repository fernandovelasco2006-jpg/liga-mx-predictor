"""
liga_mx_cambio_torneo.py — Bases del torneo siguiente a partir de uno
terminado en liga_mx_historico.

Imprime, listos para pegar en el skeleton al arrancar el torneo nuevo:
  - ELO: misma fórmula con la que se armó el del Apertura 2026 desde la
    tabla del Clausura 2026 (1500 + (Pts - promedio) × 10 + DG × 3), con
    la tabla de la fase regular del torneo terminado.
  - TARJETAS_EQUIPO_LIGAMX: (amarillas, rojas, partidos) reales de cada
    equipo en la fase regular, desde el desglose am_l/am_v/ro_l/ro_v de
    DATOS_REALES.

No toca ningún archivo. Uso:  python3 liga_mx_cambio_torneo.py A2026

Pasos completos del cambio de torneo (ver CLAUDE.md):
  1. Correr migracion_torneo.sql en Supabase (una sola vez).
  2. Copiar el torneo terminado a liga_mx_historico.TORNEOS (ya está el A2026).
  3. En el skeleton: TORNEO_ACTUAL / NOMBRE_TORNEO nuevos; PARTIDOS con el
     calendario nuevo (resultados y árbitros en None); HORARIOS_PARTIDO,
     DATOS_REALES_LIGAMX y DEFINICION_FINAL_REAL vacíos; ELO y
     TARJETAS_EQUIPO_LIGAMX con lo que imprime este script.
  4. python3 liga_mx_walkforward.py y la prueba de la app de CLAUDE.md.
"""
import sys

from liga_mx_historico import TORNEOS
from liga_mx_predictor_skeleton import EQUIPOS, JORNADAS_FASE_REGULAR, clave_datos_reales


def tabla_fase_regular(partidos: list) -> dict:
    """{equipo: (puntos, diferencia_de_goles, partidos_jugados)}"""
    tabla = {e: [0, 0, 0] for e in EQUIPOS}
    for local, visit, jornada, _est, res, _arb in partidos:
        if res is None or jornada > JORNADAS_FASE_REGULAR:
            continue
        gh, ga = res
        for equipo, a_favor, en_contra in ((local, gh, ga), (visit, ga, gh)):
            fila = tabla.setdefault(equipo, [0, 0, 0])
            fila[0] += 3 if a_favor > en_contra else (1 if a_favor == en_contra else 0)
            fila[1] += a_favor - en_contra
            fila[2] += 1
    return {e: tuple(v) for e, v in tabla.items()}


def elo_desde_tabla(tabla: dict) -> dict:
    promedio = sum(p for p, _dg, _pj in tabla.values()) / len(tabla)
    return {e: round(1500 + (p - promedio) * 10 + dg * 3) for e, (p, dg, _pj) in tabla.items()}


def tarjetas_por_equipo(partidos: list, datos_reales: dict) -> dict:
    """{equipo: (amarillas, rojas, partidos con desglose)}"""
    tot = {e: [0, 0, 0] for e in EQUIPOS}
    for local, visit, jornada, _est, res, _arb in partidos:
        if res is None or jornada > JORNADAS_FASE_REGULAR:
            continue
        d = datos_reales.get(clave_datos_reales(local, visit, jornada, partidos))
        if not d or "am_l" not in d or "am_v" not in d:
            continue
        for equipo, am, ro in ((local, d["am_l"], d.get("ro_l", 0)), (visit, d["am_v"], d.get("ro_v", 0))):
            fila = tot.setdefault(equipo, [0, 0, 0])
            fila[0] += am
            fila[1] += ro
            fila[2] += 1
    return {e: tuple(v) for e, v in tot.items()}


def main(clave: str):
    torneo = TORNEOS[clave]
    partidos = torneo["partidos"]
    tabla = tabla_fase_regular(partidos)
    elo = elo_desde_tabla(tabla)
    print(f"# ELO inicial desde la tabla de la fase regular del {torneo['nombre']}")
    print("ELO = {")
    for e in sorted(elo, key=elo.get, reverse=True):
        p, dg, pj = tabla[e]
        etiqueta = repr(e) + ":"
        print(f"    {etiqueta:<22}{elo[e]},  # {p} pts, DG {dg:+d}, {pj} PJ")
    print("}\n")
    tarjetas = tarjetas_por_equipo(partidos, torneo["datos_reales"])
    print(f"# TARJETAS_EQUIPO_LIGAMX desde el {torneo['nombre']} (amarillas, rojas, partidos)")
    print("TARJETAS_EQUIPO_LIGAMX = {")
    for e in sorted(tarjetas, key=lambda x: tarjetas[x][0], reverse=True):
        etiqueta = repr(e) + ":"
        print(f"    {etiqueta:<22}{tarjetas[e]},")
    print("}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "A2026")
