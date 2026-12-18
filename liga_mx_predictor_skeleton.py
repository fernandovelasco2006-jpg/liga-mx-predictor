# ─────────────────────────────────────────────────────────────────────────
# LIGA MX · CLAUSURA 2027 · PREDICTOR — ESQUELETO (datos del torneo actual)
# Adaptado de la estructura del Mundial 2026 predictor.
# Todo lo marcado con "# ⚠️ FALTA:" necesita datos que no pude confirmar
# por búsqueda web — pídeselos a Perplexity o Google AI (Gemini), son
# mejores para agregación de estadísticas históricas puntuales.
# ─────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────
# TORNEO ACTUAL — lo que hay en PARTIDOS / HORARIOS_PARTIDO /
# DATOS_REALES_LIGAMX. Se guarda en la columna `torneo` de Supabase para
# que la J1 de un torneo no se confunda con la J1 del anterior.
# Al cambiar de torneo: copiar los datos del que terminó a
# liga_mx_historico.py, cargar el calendario nuevo aquí y cambiar estas
# dos constantes (clave "A2026" = Apertura 2026, "C2027" = Clausura 2027).
# ─────────────────────────────────────────────────────────────────────────
TORNEO_ACTUAL = "C2027"
NOMBRE_TORNEO = "Clausura 2027"

# 18 equipos confirmados para Apertura 2026 (Atlante regresa, reemplaza a Mazatlán)
EQUIPOS = [
    "America", "Atlante", "Atlas", "Atletico San Luis", "Cruz Azul",
    "Guadalajara", "FC Juarez", "Leon", "Monterrey", "Necaxa",
    "Pachuca", "Puebla", "Pumas UNAM", "Queretaro", "Santos Laguna",
    "Tijuana", "Tigres", "Toluca",
]

# ─────────────────────────────────────────────────────────────────────────
# ALTITUD — sede de cada equipo (metros sobre el nivel del mar)
# Aquí SÍ importa mucho más que en el Mundial: tienes altura real cada
# jornada (Toluca 2,680m es más alto que México/Azteca), no solo en un
# puñado de partidos.
# ─────────────────────────────────────────────────────────────────────────
ALTITUD_EQUIPO = {
    "Toluca": 2680,
    "Puebla": 2135,
    "Pachuca": 2426,
    "Queretaro": 1820,
    "Atletico San Luis": 1860,
    "Leon": 1815,
    "Necaxa": 1878,           # Estadio Victoria, Aguascalientes
    "Guadalajara": 1566,      # Estadio Akron
    "Atlas": 1566,            # Estadio Jalisco / comparte ciudad con Chivas
    "Santos Laguna": 1120,    # Torreón
    "FC Juarez": 1137,
    "Monterrey": 540,
    "Tijuana": 20,
    # América, Cruz Azul y Atlante comparten el Estadio Banorte (CDMX)
    # este semestre — confirmado.
    "America": 2240,
    "Cruz Azul": 2240,
    "Atlante": 2240,
    # ⚠️ FALTA: Pumas UNAM — Estadio Olímpico Universitario, altitud
    #   aprox. 2,240m (CDMX) — puedes confirmarlo pero es casi seguro.
    "Pumas UNAM": 2240,
    "Tigres": 540,  # comparte ciudad con Monterrey (Nuevo León)
}

# ─────────────────────────────────────────────────────────────────────────
# PARTIDOS — Clausura 2027, calendario OFICIAL de la Liga MX (PDF
# "Calendario de partidos Clausura 2027", pasado por fer el 2026-12-18).
# Verificado: 153 partidos, cada equipo 1 vez por jornada, cada cruce una
# sola vez y con la localía invertida respecto al Apertura 2026.
# Formato: (local, visitante, jornada, estadio, resultado, arbitro).
# Estadio = casa del local (América/Cruz Azul/Atlante comparten Estadio Banorte).
# El Apertura 2026 completo está en liga_mx_historico.py.
# ─────────────────────────────────────────────────────────────────────────
PARTIDOS = [
    # Jornada 1
    ('Atlante', 'Queretaro', 1, 'Estadio Banorte', None, None),
    ('Atlas', 'Leon', 1, 'Estadio Jalisco', None, 'Jesus Rafael Lopez Valle'),
    ('FC Juarez', 'Cruz Azul', 1, 'Estadio Olimpico Benito Juarez', None, None),
    ('Atletico San Luis', 'Pumas UNAM', 1, 'Estadio Libertad Financiera', None, None),
    ('Tigres', 'Santos Laguna', 1, 'Estadio Universitario', None, None),
    ('America', 'Necaxa', 1, 'Estadio Banorte', None, None),
    ('Tijuana', 'Guadalajara', 1, 'Estadio Caliente', None, None),
    ('Toluca', 'Puebla', 1, 'Estadio Nemesio Diez', None, None),
    ('Pachuca', 'Monterrey', 1, 'Estadio Hidalgo', None, None),
    # Jornada 2
    ('Necaxa', 'Tigres', 2, 'Estadio Victoria', None, None),
    ('Puebla', 'Queretaro', 2, 'Estadio Cuauhtemoc', None, None),
    ('Tijuana', 'America', 2, 'Estadio Caliente', None, None),
    ('Guadalajara', 'Atletico San Luis', 2, 'Estadio Akron', None, None),
    ('Monterrey', 'Atlas', 2, 'Estadio BBVA', None, None),
    ('Cruz Azul', 'Pachuca', 2, 'Estadio Banorte', None, None),
    ('Pumas UNAM', 'FC Juarez', 2, 'Estadio Olimpico Universitario', None, None),
    ('Santos Laguna', 'Toluca', 2, 'Estadio TSM Corona', None, None),
    ('Leon', 'Atlante', 2, 'Estadio Nou Camp', None, None),
    # Jornada 3
    ('Atletico San Luis', 'Monterrey', 3, 'Estadio Libertad Financiera', None, None),
    ('FC Juarez', 'Toluca', 3, 'Estadio Olimpico Benito Juarez', None, None),
    ('Atlante', 'Cruz Azul', 3, 'Estadio Banorte', None, None),
    ('Pachuca', 'Santos Laguna', 3, 'Estadio Hidalgo', None, None),
    ('Puebla', 'Tijuana', 3, 'Estadio Cuauhtemoc', None, None),
    ('America', 'Leon', 3, 'Estadio Banorte', None, None),
    ('Tigres', 'Guadalajara', 3, 'Estadio Universitario', None, None),
    ('Atlas', 'Necaxa', 3, 'Estadio Jalisco', None, None),
    ('Queretaro', 'Pumas UNAM', 3, 'Estadio Corregidora', None, None),
    # Jornada 4
    ('Leon', 'Tigres', 4, 'Estadio Nou Camp', None, None),
    ('Tijuana', 'Pachuca', 4, 'Estadio Caliente', None, None),
    ('Pumas UNAM', 'Atlas', 4, 'Estadio Olimpico Universitario', None, None),
    ('Guadalajara', 'Puebla', 4, 'Estadio Akron', None, None),
    ('Santos Laguna', 'Atletico San Luis', 4, 'Estadio TSM Corona', None, None),
    ('Toluca', 'Queretaro', 4, 'Estadio Nemesio Diez', None, None),
    ('America', 'FC Juarez', 4, 'Estadio Banorte', None, None),
    ('Monterrey', 'Atlante', 4, 'Estadio BBVA', None, None),
    ('Cruz Azul', 'Necaxa', 4, 'Estadio Banorte', None, None),
    # Jornada 5
    ('Atlante', 'Tijuana', 5, 'Estadio Banorte', None, None),
    ('Puebla', 'America', 5, 'Estadio Cuauhtemoc', None, None),
    ('Necaxa', 'Santos Laguna', 5, 'Estadio Victoria', None, None),
    ('Guadalajara', 'Pachuca', 5, 'Estadio Akron', None, None),
    ('Tigres', 'Atlas', 5, 'Estadio Universitario', None, None),
    ('Cruz Azul', 'Monterrey', 5, 'Estadio Banorte', None, None),
    ('Atletico San Luis', 'Toluca', 5, 'Estadio Libertad Financiera', None, None),
    ('Queretaro', 'FC Juarez', 5, 'Estadio Corregidora', None, None),
    ('Leon', 'Pumas UNAM', 5, 'Estadio Nou Camp', None, None),
    # Jornada 6
    ('Tijuana', 'Necaxa', 6, 'Estadio Caliente', None, None),
    ('Atlante', 'Tigres', 6, 'Estadio Banorte', None, None),
    ('Atlas', 'Atletico San Luis', 6, 'Estadio Jalisco', None, None),
    ('FC Juarez', 'Guadalajara', 6, 'Estadio Olimpico Benito Juarez', None, None),
    ('Monterrey', 'Puebla', 6, 'Estadio BBVA', None, None),
    ('Pachuca', 'Pumas UNAM', 6, 'Estadio Hidalgo', None, None),
    ('Toluca', 'Leon', 6, 'Estadio Nemesio Diez', None, None),
    ('Santos Laguna', 'Cruz Azul', 6, 'Estadio TSM Corona', None, None),
    ('America', 'Queretaro', 6, 'Estadio Banorte', None, None),
    # Jornada 7
    ('Necaxa', 'Toluca', 7, 'Estadio Victoria', None, None),
    ('Puebla', 'Atlas', 7, 'Estadio Cuauhtemoc', None, None),
    ('Queretaro', 'Tijuana', 7, 'Estadio Corregidora', None, None),
    ('Guadalajara', 'Santos Laguna', 7, 'Estadio Akron', None, None),
    ('Monterrey', 'Leon', 7, 'Estadio BBVA', None, None),
    ('Cruz Azul', 'Tigres', 7, 'Estadio Banorte', None, None),
    ('Pumas UNAM', 'Atlante', 7, 'Estadio Olimpico Universitario', None, None),
    ('Pachuca', 'FC Juarez', 7, 'Estadio Hidalgo', None, None),
    ('Atletico San Luis', 'America', 7, 'Estadio Libertad Financiera', None, None),
    # Jornada 8
    ('FC Juarez', 'Monterrey', 8, 'Estadio Olimpico Benito Juarez', None, None),
    ('Atlante', 'Puebla', 8, 'Estadio Banorte', None, None),
    ('Tigres', 'Pachuca', 8, 'Estadio Universitario', None, None),
    ('Queretaro', 'Guadalajara', 8, 'Estadio Corregidora', None, None),
    ('Atlas', 'Toluca', 8, 'Estadio Jalisco', None, None),
    ('America', 'Cruz Azul', 8, 'Estadio Banorte', None, None),
    ('Pumas UNAM', 'Santos Laguna', 8, 'Estadio Olimpico Universitario', None, None),
    ('Leon', 'Necaxa', 8, 'Estadio Nou Camp', None, None),
    ('Tijuana', 'Atletico San Luis', 8, 'Estadio Caliente', None, None),
    # Jornada 9
    ('Atletico San Luis', 'Tigres', 9, 'Estadio Libertad Financiera', None, None),
    ('Necaxa', 'Pumas UNAM', 9, 'Estadio Victoria', None, None),
    ('Puebla', 'FC Juarez', 9, 'Estadio Cuauhtemoc', None, None),
    ('Guadalajara', 'Leon', 9, 'Estadio Akron', None, None),
    ('America', 'Atlas', 9, 'Estadio Banorte', None, None),
    ('Toluca', 'Cruz Azul', 9, 'Estadio Nemesio Diez', None, None),
    ('Santos Laguna', 'Tijuana', 9, 'Estadio TSM Corona', None, None),
    ('Pachuca', 'Atlante', 9, 'Estadio Hidalgo', None, None),
    ('Monterrey', 'Queretaro', 9, 'Estadio BBVA', None, None),
    # Jornada 10
    ('Queretaro', 'Atletico San Luis', 10, 'Estadio Corregidora', None, None),
    ('Atlante', 'FC Juarez', 10, 'Estadio Banorte', None, None),
    ('Tigres', 'Pumas UNAM', 10, 'Estadio Universitario', None, None),
    ('Leon', 'Puebla', 10, 'Estadio Nou Camp', None, None),
    ('Toluca', 'America', 10, 'Estadio Nemesio Diez', None, None),
    ('Cruz Azul', 'Guadalajara', 10, 'Estadio Banorte', None, None),
    ('Atlas', 'Santos Laguna', 10, 'Estadio Jalisco', None, None),
    ('Necaxa', 'Pachuca', 10, 'Estadio Victoria', None, None),
    ('Tijuana', 'Monterrey', 10, 'Estadio Caliente', None, None),
    # Jornada 11
    ('Atletico San Luis', 'Leon', 11, 'Estadio Libertad Financiera', None, None),
    ('Tigres', 'Queretaro', 11, 'Estadio Universitario', None, None),
    ('Puebla', 'Cruz Azul', 11, 'Estadio Cuauhtemoc', None, None),
    ('Pachuca', 'America', 11, 'Estadio Hidalgo', None, None),
    ('FC Juarez', 'Necaxa', 11, 'Estadio Olimpico Benito Juarez', None, None),
    ('Monterrey', 'Toluca', 11, 'Estadio BBVA', None, None),
    ('Guadalajara', 'Atlas', 11, 'Estadio Akron', None, None),
    ('Santos Laguna', 'Atlante', 11, 'Estadio TSM Corona', None, None),
    ('Pumas UNAM', 'Tijuana', 11, 'Estadio Olimpico Universitario', None, None),
    # Jornada 12
    ('FC Juarez', 'Atletico San Luis', 12, 'Estadio Olimpico Benito Juarez', None, None),
    ('Puebla', 'Tigres', 12, 'Estadio Cuauhtemoc', None, None),
    ('Atlas', 'Tijuana', 12, 'Estadio Jalisco', None, None),
    ('Leon', 'Santos Laguna', 12, 'Estadio Nou Camp', None, None),
    ('Toluca', 'Guadalajara', 12, 'Estadio Nemesio Diez', None, None),
    ('Cruz Azul', 'Pumas UNAM', 12, 'Estadio Banorte', None, None),
    ('Queretaro', 'Pachuca', 12, 'Estadio Corregidora', None, None),
    ('Monterrey', 'Necaxa', 12, 'Estadio BBVA', None, None),
    ('America', 'Atlante', 12, 'Estadio Banorte', None, None),
    # Jornada 13
    ('Atlante', 'Atlas', 13, 'Estadio Banorte', None, None),
    ('Tijuana', 'Toluca', 13, 'Estadio Caliente', None, None),
    ('Leon', 'Cruz Azul', 13, 'Estadio Nou Camp', None, None),
    ('Tigres', 'FC Juarez', 13, 'Estadio Universitario', None, None),
    ('Santos Laguna', 'Monterrey', 13, 'Estadio TSM Corona', None, None),
    ('Guadalajara', 'America', 13, 'Estadio Akron', None, None),
    ('Pumas UNAM', 'Puebla', 13, 'Estadio Olimpico Universitario', None, None),
    ('Necaxa', 'Queretaro', 13, 'Estadio Victoria', None, None),
    ('Pachuca', 'Atletico San Luis', 13, 'Estadio Hidalgo', None, None),
    # Jornada 14
    ('Puebla', 'Necaxa', 14, 'Estadio Cuauhtemoc', None, None),
    ('Atletico San Luis', 'Atlante', 14, 'Estadio Libertad Financiera', None, None),
    ('FC Juarez', 'Santos Laguna', 14, 'Estadio Olimpico Benito Juarez', None, None),
    ('Toluca', 'Tigres', 14, 'Estadio Nemesio Diez', None, None),
    ('Pumas UNAM', 'Guadalajara', 14, 'Estadio Olimpico Universitario', None, None),
    ('Monterrey', 'America', 14, 'Estadio BBVA', None, None),
    ('Pachuca', 'Leon', 14, 'Estadio Hidalgo', None, None),
    ('Queretaro', 'Atlas', 14, 'Estadio Corregidora', None, None),
    ('Cruz Azul', 'Tijuana', 14, 'Estadio Banorte', None, None),
    # Jornada 15
    ('Toluca', 'Pachuca', 15, 'Estadio Nemesio Diez', None, None),
    ('Atlante', 'Guadalajara', 15, 'Estadio Banorte', None, None),
    ('Leon', 'Queretaro', 15, 'Estadio Nou Camp', None, None),
    ('Tigres', 'Monterrey', 15, 'Estadio Universitario', None, None),
    ('America', 'Pumas UNAM', 15, 'Estadio Banorte', None, None),
    ('Necaxa', 'Atletico San Luis', 15, 'Estadio Victoria', None, None),
    ('Santos Laguna', 'Puebla', 15, 'Estadio TSM Corona', None, None),
    ('Atlas', 'Cruz Azul', 15, 'Estadio Jalisco', None, None),
    ('Tijuana', 'FC Juarez', 15, 'Estadio Caliente', None, None),
    # Jornada 16
    ('Atletico San Luis', 'Puebla', 16, 'Estadio Libertad Financiera', None, None),
    ('Atlante', 'Necaxa', 16, 'Estadio Banorte', None, None),
    ('FC Juarez', 'Leon', 16, 'Estadio Olimpico Benito Juarez', None, None),
    ('Pachuca', 'Atlas', 16, 'Estadio Hidalgo', None, None),
    ('Tigres', 'Tijuana', 16, 'Estadio Universitario', None, None),
    ('Pumas UNAM', 'Toluca', 16, 'Estadio Olimpico Universitario', None, None),
    ('Santos Laguna', 'America', 16, 'Estadio TSM Corona', None, None),
    ('Guadalajara', 'Monterrey', 16, 'Estadio Akron', None, None),
    ('Cruz Azul', 'Queretaro', 16, 'Estadio Banorte', None, None),
    # Jornada 17
    ('Puebla', 'Pachuca', 17, 'Estadio Cuauhtemoc', None, None),
    ('Toluca', 'Atlante', 17, 'Estadio Nemesio Diez', None, None),
    ('Atlas', 'FC Juarez', 17, 'Estadio Jalisco', None, None),
    ('Queretaro', 'Santos Laguna', 17, 'Estadio Corregidora', None, None),
    ('America', 'Tigres', 17, 'Estadio Banorte', None, None),
    ('Monterrey', 'Pumas UNAM', 17, 'Estadio BBVA', None, None),
    ('Leon', 'Tijuana', 17, 'Estadio Nou Camp', None, None),
    ('Necaxa', 'Guadalajara', 17, 'Estadio Victoria', None, None),
    ('Cruz Azul', 'Atletico San Luis', 17, 'Estadio Banorte', None, None),
]

# ─────────────────────────────────────────────────────────────────────────
# HORARIOS_PARTIDO — igual estructura que usaste en el Mundial.
# Formato "YYYY-MM-DD HH:MM", tiempo del centro de México.
# ─────────────────────────────────────────────────────────────────────────
HORARIOS_PARTIDO = {
    # Clausura 2027, hora del centro de México (calendario oficial; en Tijuana
    # y Juárez el PDF da hora del centro "HC" y local "HL": aquí va la HC).
    # Jornada 1
    ('Atlante', 'Queretaro'): '2027-01-08 19:00',
    ('Atlas', 'Leon'): '2027-01-08 21:00',
    ('FC Juarez', 'Cruz Azul'): '2027-01-08 21:00',
    ('Atletico San Luis', 'Pumas UNAM'): '2027-01-09 17:00',
    ('Tigres', 'Santos Laguna'): '2027-01-09 19:00',
    ('America', 'Necaxa'): '2027-01-09 19:00',
    ('Tijuana', 'Guadalajara'): '2027-01-09 21:00',
    ('Toluca', 'Puebla'): '2027-01-10 18:00',
    ('Pachuca', 'Monterrey'): '2027-01-10 20:00',
    # Jornada 2
    ('Necaxa', 'Tigres'): '2027-01-15 19:00',
    ('Puebla', 'Queretaro'): '2027-01-15 21:00',
    ('Tijuana', 'America'): '2027-01-15 21:00',
    ('Guadalajara', 'Atletico San Luis'): '2027-01-16 17:00',
    ('Monterrey', 'Atlas'): '2027-01-16 19:00',
    ('Cruz Azul', 'Pachuca'): '2027-01-16 21:00',
    ('Pumas UNAM', 'FC Juarez'): '2027-01-17 12:00',
    ('Santos Laguna', 'Toluca'): '2027-01-17 17:00',
    ('Leon', 'Atlante'): '2027-01-17 19:00',
    # Jornada 3
    ('Atletico San Luis', 'Monterrey'): '2027-01-22 19:00',
    ('FC Juarez', 'Toluca'): '2027-01-22 19:00',
    ('Atlante', 'Cruz Azul'): '2027-01-22 21:00',
    ('Pachuca', 'Santos Laguna'): '2027-01-23 17:00',
    ('Puebla', 'Tijuana'): '2027-01-23 19:00',
    ('America', 'Leon'): '2027-01-23 19:00',
    ('Tigres', 'Guadalajara'): '2027-01-23 21:00',
    ('Atlas', 'Necaxa'): '2027-01-24 17:00',
    ('Queretaro', 'Pumas UNAM'): '2027-01-24 19:00',
    # Jornada 4
    ('Leon', 'Tigres'): '2027-01-29 19:00',
    ('Tijuana', 'Pachuca'): '2027-01-29 21:00',
    ('Pumas UNAM', 'Atlas'): '2027-01-29 21:00',
    ('Guadalajara', 'Puebla'): '2027-01-30 17:00',
    ('Santos Laguna', 'Atletico San Luis'): '2027-01-30 17:00',
    ('Toluca', 'Queretaro'): '2027-01-30 19:00',
    ('America', 'FC Juarez'): '2027-01-30 19:00',
    ('Monterrey', 'Atlante'): '2027-01-30 21:00',
    ('Cruz Azul', 'Necaxa'): '2027-01-31 17:00',
    # Jornada 5
    ('Atlante', 'Tijuana'): '2027-02-05 19:00',
    ('Puebla', 'America'): '2027-02-05 21:00',
    ('Necaxa', 'Santos Laguna'): '2027-02-06 17:00',
    ('Guadalajara', 'Pachuca'): '2027-02-06 17:00',
    ('Tigres', 'Atlas'): '2027-02-06 19:00',
    ('Cruz Azul', 'Monterrey'): '2027-02-06 21:00',
    ('Atletico San Luis', 'Toluca'): '2027-02-07 17:00',
    ('Queretaro', 'FC Juarez'): '2027-02-07 19:00',
    ('Leon', 'Pumas UNAM'): '2027-02-07 21:00',
    # Jornada 6
    ('Tijuana', 'Necaxa'): '2027-02-11 21:00',
    ('Atlante', 'Tigres'): '2027-02-12 19:00',
    ('Atlas', 'Atletico San Luis'): '2027-02-12 21:00',
    ('FC Juarez', 'Guadalajara'): '2027-02-12 21:00',
    ('Monterrey', 'Puebla'): '2027-02-13 17:00',
    ('Pachuca', 'Pumas UNAM'): '2027-02-13 17:00',
    ('Toluca', 'Leon'): '2027-02-13 19:00',
    ('Santos Laguna', 'Cruz Azul'): '2027-02-13 19:00',
    ('America', 'Queretaro'): '2027-02-13 21:00',
    # Jornada 7
    ('Necaxa', 'Toluca'): '2027-02-19 19:00',
    ('Puebla', 'Atlas'): '2027-02-19 21:00',
    ('Queretaro', 'Tijuana'): '2027-02-20 17:00',
    ('Guadalajara', 'Santos Laguna'): '2027-02-20 17:00',
    ('Monterrey', 'Leon'): '2027-02-20 19:00',
    ('Cruz Azul', 'Tigres'): '2027-02-20 21:00',
    ('Pumas UNAM', 'Atlante'): '2027-02-21 12:00',
    ('Pachuca', 'FC Juarez'): '2027-02-21 18:00',
    ('Atletico San Luis', 'America'): '2027-02-21 20:00',
    # Jornada 8
    ('FC Juarez', 'Monterrey'): '2027-02-26 19:00',
    ('Atlante', 'Puebla'): '2027-02-26 19:00',
    ('Tigres', 'Pachuca'): '2027-02-26 21:00',
    ('Queretaro', 'Guadalajara'): '2027-02-27 17:00',
    ('Atlas', 'Toluca'): '2027-02-27 19:00',
    ('America', 'Cruz Azul'): '2027-02-27 21:00',
    ('Pumas UNAM', 'Santos Laguna'): '2027-02-28 17:00',
    ('Leon', 'Necaxa'): '2027-02-28 19:00',
    ('Tijuana', 'Atletico San Luis'): '2027-02-28 21:00',
    # Jornada 9
    ('Atletico San Luis', 'Tigres'): '2027-03-05 19:00',
    ('Necaxa', 'Pumas UNAM'): '2027-03-05 21:00',
    ('Puebla', 'FC Juarez'): '2027-03-05 21:00',
    ('Guadalajara', 'Leon'): '2027-03-06 17:00',
    ('America', 'Atlas'): '2027-03-06 19:00',
    ('Toluca', 'Cruz Azul'): '2027-03-06 21:00',
    ('Santos Laguna', 'Tijuana'): '2027-03-07 17:00',
    ('Pachuca', 'Atlante'): '2027-03-07 19:00',
    ('Monterrey', 'Queretaro'): '2027-03-07 21:00',
    # Jornada 10
    ('Queretaro', 'Atletico San Luis'): '2027-03-12 19:00',
    ('Atlante', 'FC Juarez'): '2027-03-12 19:00',
    ('Tigres', 'Pumas UNAM'): '2027-03-12 21:00',
    ('Leon', 'Puebla'): '2027-03-13 17:00',
    ('Toluca', 'America'): '2027-03-13 19:00',
    ('Cruz Azul', 'Guadalajara'): '2027-03-13 21:00',
    ('Atlas', 'Santos Laguna'): '2027-03-14 17:00',
    ('Necaxa', 'Pachuca'): '2027-03-14 19:00',
    ('Tijuana', 'Monterrey'): '2027-03-14 21:00',
    # Jornada 11
    ('Atletico San Luis', 'Leon'): '2027-03-19 19:00',
    ('Tigres', 'Queretaro'): '2027-03-19 19:00',
    ('Puebla', 'Cruz Azul'): '2027-03-19 21:00',
    ('Pachuca', 'America'): '2027-03-20 17:00',
    ('FC Juarez', 'Necaxa'): '2027-03-20 19:00',
    ('Monterrey', 'Toluca'): '2027-03-20 19:00',
    ('Guadalajara', 'Atlas'): '2027-03-20 21:00',
    ('Santos Laguna', 'Atlante'): '2027-03-21 17:00',
    ('Pumas UNAM', 'Tijuana'): '2027-03-21 19:00',
    # Jornada 12
    ('FC Juarez', 'Atletico San Luis'): '2027-04-02 19:00',
    ('Puebla', 'Tigres'): '2027-04-02 21:00',
    ('Atlas', 'Tijuana'): '2027-04-03 17:00',
    ('Leon', 'Santos Laguna'): '2027-04-03 17:00',
    ('Toluca', 'Guadalajara'): '2027-04-03 19:00',
    ('Cruz Azul', 'Pumas UNAM'): '2027-04-03 21:00',
    ('Queretaro', 'Pachuca'): '2027-04-04 16:00',
    ('Monterrey', 'Necaxa'): '2027-04-04 18:00',
    ('America', 'Atlante'): '2027-04-04 20:00',
    # Jornada 13
    ('Atlante', 'Atlas'): '2027-04-09 19:00',
    ('Tijuana', 'Toluca'): '2027-04-09 21:00',
    ('Leon', 'Cruz Azul'): '2027-04-10 17:00',
    ('Tigres', 'FC Juarez'): '2027-04-10 19:00',
    ('Santos Laguna', 'Monterrey'): '2027-04-10 19:00',
    ('Guadalajara', 'America'): '2027-04-10 21:00',
    ('Pumas UNAM', 'Puebla'): '2027-04-11 12:00',
    ('Necaxa', 'Queretaro'): '2027-04-11 17:00',
    ('Pachuca', 'Atletico San Luis'): '2027-04-11 19:00',
    # Jornada 14
    ('Puebla', 'Necaxa'): '2027-04-16 19:00',
    ('Atletico San Luis', 'Atlante'): '2027-04-16 21:00',
    ('FC Juarez', 'Santos Laguna'): '2027-04-16 21:00',
    ('Toluca', 'Tigres'): '2027-04-17 17:00',
    ('Pumas UNAM', 'Guadalajara'): '2027-04-17 19:00',
    ('Monterrey', 'America'): '2027-04-17 21:00',
    ('Pachuca', 'Leon'): '2027-04-18 17:00',
    ('Queretaro', 'Atlas'): '2027-04-18 19:00',
    ('Cruz Azul', 'Tijuana'): '2027-04-18 21:00',
    # Jornada 15
    ('Toluca', 'Pachuca'): '2027-04-23 19:00',
    ('Atlante', 'Guadalajara'): '2027-04-23 21:00',
    ('Leon', 'Queretaro'): '2027-04-24 17:00',
    ('Tigres', 'Monterrey'): '2027-04-24 19:00',
    ('America', 'Pumas UNAM'): '2027-04-24 21:00',
    ('Necaxa', 'Atletico San Luis'): '2027-04-25 17:00',
    ('Santos Laguna', 'Puebla'): '2027-04-25 17:00',
    ('Atlas', 'Cruz Azul'): '2027-04-25 19:00',
    ('Tijuana', 'FC Juarez'): '2027-04-25 21:00',
    # Jornada 16
    ('Atletico San Luis', 'Puebla'): '2027-04-30 19:00',
    ('Atlante', 'Necaxa'): '2027-04-30 21:00',
    ('FC Juarez', 'Leon'): '2027-05-01 17:00',
    ('Pachuca', 'Atlas'): '2027-05-01 17:00',
    ('Tigres', 'Tijuana'): '2027-05-01 19:00',
    ('Pumas UNAM', 'Toluca'): '2027-05-01 19:00',
    ('Santos Laguna', 'America'): '2027-05-01 21:00',
    ('Guadalajara', 'Monterrey'): '2027-05-02 17:00',
    ('Cruz Azul', 'Queretaro'): '2027-05-02 19:00',
    # Jornada 17
    ('Puebla', 'Pachuca'): '2027-05-07 19:00',
    ('Toluca', 'Atlante'): '2027-05-07 21:00',
    ('Atlas', 'FC Juarez'): '2027-05-08 17:00',
    ('Queretaro', 'Santos Laguna'): '2027-05-08 17:00',
    ('America', 'Tigres'): '2027-05-08 19:00',
    ('Monterrey', 'Pumas UNAM'): '2027-05-08 21:00',
    ('Leon', 'Tijuana'): '2027-05-09 17:00',
    ('Necaxa', 'Guadalajara'): '2027-05-09 19:00',
    ('Cruz Azul', 'Atletico San Luis'): '2027-05-09 21:00',
}

# ─────────────────────────────────────────────────────────────────────────
# ⚠️ FALTA POR COMPLETO — ELO / RATING DE FUERZA POR EQUIPO
# El Mundial usaba ranking FIFA de selecciones (fácil de encontrar ya
# calculado). Para clubes de Liga MX no hay un ELO "oficial" tan a la
# mano. Pídele a Perplexity o Gemini:
#   "Dame un ranking aproximado de fuerza (tipo ELO) de los 18 equipos
#   de Liga MX de cara al Apertura 2026, basado en su desempeño en el
#   Clausura 2026 (tabla general, diferencia de goles, resultados en
#   liguilla) y fichajes relevantes del mercado de verano 2026."
# Alternativa: usa ClubElo.com si tiene cobertura de Liga MX, o calcula
# tu propio ELO con resultados de los últimos 2-3 torneos (puedo
# ayudarte a programar esa lógica una vez tengas los resultados en un
# CSV/JSON).
# ─────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────
# ELO — rating aproximado de arranque para Apertura 2026, basado en el
# desempeño del Clausura 2026 (posición, diferencia de goles, forma
# reciente) + ajuste específico para Atlante como recién ascendido.
# Conseguido vía Perplexity.
# ─────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────
# ELO — YA NO es la aproximación de Perplexity. Recalculado a partir de
# la tabla REAL y verificable del Clausura 2026 (fuente: Wikipedia,
# "2025–26 Liga MX season" — puntos y diferencia de gol reales de los
# 17 partidos que jugó cada equipo). Fórmula: 1500 + (Pts - promedio)*10
# + GD*3. Atlante se mantiene en 1435 (recién ascendido, sin historial
# en Primera División — no hay tabla real de la que partir).
# ─────────────────────────────────────────────────────────────────────────
# Clausura 2027: recalculado con la tabla REAL de la fase regular del
# Apertura 2026 (liga_mx_cambio_torneo.py, misma fórmula de arriba).
ELO = {
    'Guadalajara':        1634,  # 33 pts, DG +12, 17 PJ
    'Cruz Azul':          1618,  # 32 pts, DG +10, 17 PJ
    'America':            1610,  # 30 pts, DG +14, 17 PJ
    'Toluca':             1574,  # 27 pts, DG +12, 17 PJ
    'Pachuca':            1551,  # 25 pts, DG +11, 17 PJ
    'Monterrey':          1550,  # 27 pts, DG +4, 17 PJ
    'Atlas':              1539,  # 28 pts, DG -3, 17 PJ
    'Leon':               1537,  # 26 pts, DG +3, 17 PJ
    'Tijuana':            1530,  # 25 pts, DG +4, 17 PJ
    'Santos Laguna':      1524,  # 25 pts, DG +2, 17 PJ
    'Pumas UNAM':         1466,  # 21 pts, DG -4, 17 PJ
    'Queretaro':          1460,  # 21 pts, DG -6, 17 PJ
    'Puebla':             1456,  # 20 pts, DG -4, 17 PJ
    'Atletico San Luis':  1453,  # 20 pts, DG -5, 17 PJ
    'Tigres':             1427,  # 18 pts, DG -7, 17 PJ
    'Atlante':            1375,  # 14 pts, DG -11, 17 PJ
    'Necaxa':             1375,  # 14 pts, DG -11, 17 PJ
    'FC Juarez':          1325,  # 12 pts, DG -21, 17 PJ
}

# ─────────────────────────────────────────────────────────────────────────
# ⚠️ FALTA POR COMPLETO — ÁRBITROS DE LIGA MX Y SU PROMEDIO DE TARJETAS
# Aquí tienes ventaja sobre el Mundial: son los mismos árbitros torneo
# tras torneo. Pídele a Perplexity o Gemini:
#   "Dame la lista de árbitros centrales activos en Liga MX para el
#   Apertura 2026, con su promedio de tarjetas amarillas y rojas por
#   partido en las últimas 2-3 temporadas, si hay datos disponibles."
# ─────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────
# ⚠️ FALTA COMPLETAR — ÁRBITROS DE LIGA MX Y SU PROMEDIO DE TARJETAS
# Los 4 más activos del Clausura 2026, según Perplexity (Comisión de
# Árbitros FMF). Faltan los demás árbitros del padrón — pídele a
# Perplexity la lista completa cuando la necesites, o ve completándola
# jornada a jornada según quién pite cada partido (igual que hiciste
# manualmente en el Mundial).
# ─────────────────────────────────────────────────────────────────────────
ARBITROS_LIGA_MX = {
    # "Nombre": (promedio_amarillas, partidos_dirigidos_Clausura2026)
    "Daniel Quintero Huitron":         (4.8, 15),
    # Actualizado con el promedio histórico Sofascore mostrado en su
    # ficha tras dirigir Atlas-Tigres (J4): Avg. cards 4.37 — reemplaza
    # el valor anterior (4.1), que era nuestra propia media Clausura
    # 2026 partido a partido; se prioriza el dato de Sofascore por venir
    # de una muestra más amplia (histórico, no solo un torneo).
    "Cesar Arturo Ramos Palazuelos":   (4.37, 15),
    "Adonai Escobedo Gonzalez":        (5.2, 11),
    "Ismael Rosario Lopez Peñuelas":   (4.5, 11),  # pitó la Final de Ida del Clausura 2026
    # Actualizado con Sofascore tras Pumas-Querétaro (J4): Avg. cards 3.60.
    "Karen Hernandez Andrade":         (3.60, 11),  # rojas prom. 0.20/partido
    # Actualizado con Sofascore tras Tijuana-Cruz Azul (J4): Avg. cards 3.85.
    "Victor Alfonso Caceres Hernandez":(3.85, 11),  # rojas prom. 0.23/partido
    # Los siguientes vienen del promedio histórico que muestra la ficha
    # del árbitro en Sofascore (no de nuestro propio conteo Clausura
    # 2026 partido a partido como los de arriba) — por eso el "partidos
    # dirigidos" se deja bajo: solo estoy seguro de que ese promedio
    # aplica desde el partido donde lo confirmé a mano.
    # Actualizado con Sofascore tras Santos Laguna-Guadalajara (J4): Avg. cards 3.61.
    "Vicente Jassiel Reynoso Arce":    (3.61, 2),
    "Mario Terrazas Chavez":           (4.74, 1),
    "Katia Itzel Garcia Mendoza":      (3.85, 1),
    "Jorge Abraham Camacho Peregrina": (4.52, 1),
    "Fernando Hernandez Gomez":        (4.82, 1),
    "Jesus Rafael Lopez Valle":        (4.71, 1),
    "Abraham De Jesus Quirarte Contreras": (5.41, 1),
    "Ivan Antonio Lopez Sanchez":      (5.61, 16),
    "Luis Enrique Santander Aguirre":  (3.87, 18),
    "Marco Antonio Ortiz Nava":        (4.92, 14),
    # Actualizado con Sofascore tras Monterrey-FC Juárez (J4): Avg. cards 3.73.
    "Luis Alfredo Garcia Rodriguez":   (3.73, 1),
    # Actualizado con Sofascore tras América-Atlético San Luis (J4): Avg. cards 4.47.
    "Maximiliano Quintero Hernandez":  (4.47, 9),
    # NUEVO — debutó en Liga MX (para efectos de este modelo) dirigiendo
    # Atlante-Toluca (J4). Avg. cards histórico Sofascore: 5.00.
    "Salvador Perez Villalobos":       (5.00, 1),
    # NUEVO — debutó en Liga MX (para efectos de este modelo) dirigiendo
    # Cruz Azul-Atlas (J5). Avg. cards histórico Sofascore: 4.44.
    "Guillermo Pacheco Larios":        (4.44, 1),
    # Faltaba en el diccionario aunque ya pitaba desde J1 (Necaxa-Atlante)
    # y J5 (Querétaro-Toluca). Avg. cards histórico Sofascore: 5.47.
    "Yonatan Peinado Aguirre":         (5.47, 1),
    # NUEVO — debutó en Liga MX (para efectos de este modelo) dirigiendo
    # Pachuca-Puebla (J4). Sofascore mostró "Avg. cards 0.00" en su
    # ficha, que claramente es un placeholder sin muestra (no un
    # promedio real de 0 tarjetas/partido) — se usa el fallback general
    # en su lugar hasta tener un dato histórico confiable.
    "Aldo Ballesteros Barba":          (4.5, 1),
    # NUEVO — debuta en Liga MX (para efectos de este modelo) dirigiendo
    # Atlante-León (J6, 28/ago/2026). No se encontró ficha con promedio
    # histórico confiable al momento de agregarlo — usa el fallback
    # general hasta tener un dato real que reemplace este placeholder.
    "Martin Molina Astorga":           (4.5, 0.15),
    # FALTABA — dirigió Tijuana-León (J2) desde el inicio de la
    # temporada, pero nunca se dio de alta en este diccionario (usaba
    # ARBITRO_DEFAULT en silencio). Encontrado al cruzar contra
    # Transfermarkt. Valor de _rojas_reales_por_arbitro()/_promedio_
    # arbitro_dinamico() se completa solo con ARBITROS_LIGA_MX_
    # TRANSFERMARKT (4.60, 5 PJ) — este valor aquí es solo el prior de
    # esta fuente específica (Sofascore), sin ficha propia consultada.
    "Joaquin Alberto Vizcarra Armenta": (4.5, 0.15),
    # FALTABA — dirige Atlas-Pumas (J9), primera vez que aparece en
    # PARTIDOS. Mismo caso que Joaquin Vizcarra: ya tenía ficha en
    # ARBITROS_LIGA_MX_TRANSFERMARKT (4.71, 7 PJ) pero nunca en esta
    # tabla — se agrega con prior neutro por consistencia, el dato real
    # se completa vía _promedio_arbitro_dinamico().
    "Oscar Mejia Garcia":              (4.5, 0.15),
}
ARBITRO_DEFAULT = (4.5, 0.15)  # promedio de los conocidos, como fallback razonable

# ─────────────────────────────────────────────────────────────────────────
# ARBITROS_LIGA_MX_TRANSFERMARKT — segunda fuente independiente, temporada
# 25/26 completa (Apertura 2025 + Clausura 2026), consultada directo en
# Transfermarkt (columnas: PJ, amarillas totales, segunda amarilla,
# roja directa — confirmado con capturas reales, no inventado).
#
# Formato: (promedio_amarillas_por_partido, partidos_dirigidos,
#           promedio_rojas_por_partido).
# "rojas" aquí = (segunda_amarilla + roja_directa) / PJ — ambas terminan
# en expulsión, así que cuentan igual para el conteo de tarjetas totales
# del modelo (decisión explícita del usuario). Es la PRIMERA vez que el
# modelo tiene un promedio de ROJAS por árbitro con muestra real — antes
# solo existía el placeholder proporcional en _tarjetas_esperadas().
#
# _promedio_arbitro_dinamico() en liga_mx_algoritmo.py mezcla esta tabla
# con ARBITROS_LIGA_MX (fuente original, Sofascore) promediando ambas
# como prior histórico, y luego aplica shrinkage hacia el desempeño real
# del Apertura 2026 EN VIVO conforme se acumulan partidos.
# ─────────────────────────────────────────────────────────────────────────
ARBITROS_LIGA_MX_TRANSFERMARKT = {
    "Daniel Quintero Huitron":              (5.50, 10, 0.300),
    "Marco Antonio Ortiz Nava":             (4.33, 9,  0.778),
    "Victor Alfonso Caceres Hernandez":     (3.44, 9,  0.111),
    "Ismael Rosario Lopez Peñuelas":        (3.89, 9,  0.333),
    "Cesar Arturo Ramos Palazuelos":        (4.62, 8,  0.000),
    "Luis Enrique Santander Aguirre":       (3.88, 8,  0.000),
    "Adonai Escobedo Gonzalez":             (5.50, 8,  0.750),
    "Maximiliano Quintero Hernandez":       (5.88, 8,  0.250),
    "Vicente Jassiel Reynoso Arce":         (3.88, 8,  0.375),
    "Oscar Mejia Garcia":                   (4.71, 7,  0.286),  # sin partidos en PARTIDOS todavía
    "Jorge Abraham Camacho Peregrina":      (4.43, 7,  0.571),
    "Katia Itzel Garcia Mendoza":           (4.00, 7,  0.000),
    "Yonatan Peinado Aguirre":              (5.14, 7,  0.429),
    "Fernando Hernandez Gomez":             (3.00, 6,  0.833),
    "Guillermo Pacheco Larios":             (2.80, 5,  0.400),
    "Jesus Rafael Lopez Valle":             (6.00, 5,  0.600),
    "Karen Hernandez Andrade":              (3.20, 5,  0.000),
    "Joaquin Alberto Vizcarra Armenta":     (4.60, 5,  0.200),
    "Ivan Antonio Lopez Sanchez":           (4.00, 4,  0.500),
    "Martin Molina Astorga":                (4.50, 4,  0.250),
    "Luis Alfredo Garcia Rodriguez":        (2.75, 4,  0.250),
    "Salvador Perez Villalobos":            (3.50, 4,  0.500),
    "Abraham De Jesus Quirarte Contreras":  (8.33, 3,  1.000),
    "Mario Terrazas Chavez":                (3.67, 3,  1.000),
}

# ─────────────────────────────────────────────────────────────────────────
# CÓRNERS Y REMATES — proyección basada en plantillas actuales y estilo
# de juego de cada DT (Perplexity). Nota: son promedios proyectados, no
# datos duros de un torneo ya jugado (a diferencia del Mundial, donde
# tenías corners reales partido por partido).
# ─────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────
# CÓRNERS — YA NO es proyección estática. Reemplazado con el promedio
# real por partido de las 17 jornadas del Clausura 2026 (dato que
# conseguiste). Atlante no tiene historial propio (recién ascendido) —
# le puse el valor real de Mazatlán, cuyo lugar en la liga ocupó, como
# mejor proxy disponible; reemplázalo en cuanto tengas 4-5 jornadas
# reales de Atlante en Primera División.
# ─────────────────────────────────────────────────────────────────────────
CORNERS_EQUIPO = {
    "Cruz Azul":          7.59,
    "Guadalajara":        7.12,
    "Toluca":             6.59,
    "Tigres":             6.00,
    "America":            5.76,
    "Pachuca":            5.71,
    "Queretaro":          5.47,
    "Leon":               5.29,
    "Monterrey":          5.29,
    "FC Juarez":          4.76,
    "Pumas UNAM":         4.47,
    "Necaxa":             4.47,
    "Santos Laguna":      4.47,
    "Atletico San Luis":  4.35,
    "Puebla":             4.35,
    "Atlas":              4.00,
    "Atlante":            3.82,  # ⚠️ heredado de Mazatlán, verificar con datos reales de Atlante
    "Tijuana":            3.71,
}
CORNERS_DEFAULT = 5.26  # promedio real de liga (antes 4.5, estimado)

# ─────────────────────────────────────────────────────────────────────────
# CORNERS_EQUIPO_CONTRA — córners que CONCEDE cada equipo (al rival), no
# los que genera. Estos datos NO son oficiales — el proveedor de Perplexity
# no tiene esta métrica desglosada públicamente para Clausura 2026, así
# que se construyó por ingeniería inversa del calendario cruzado: los
# córners que un equipo generó de visitante se le contaron como
# "concedidos" al local de ese partido, y viceversa. Es una aproximación
# razonable, no un dato duro — reemplázalo si alguna vez consigues la
# métrica real (FotMob/WhoScored suelen tenerla).
# Convertido a promedio por partido (÷17). Atlante hereda de Mazatlán,
# mismo criterio que el resto de las estadísticas del Clausura 2026.
# ─────────────────────────────────────────────────────────────────────────
CORNERS_EQUIPO_CONTRA = {
    "Toluca":             3.59,
    "Tigres":             3.88,
    "Cruz Azul":          3.76,
    "Guadalajara":        4.06,
    "Pachuca":            4.18,
    "America":            4.24,
    "Pumas UNAM":         4.29,
    "Monterrey":          4.47,
    "Tijuana":            4.59,
    "FC Juarez":          4.76,
    "Atlante":            4.94,   # ⚠️ heredado de Mazatlán
    "Santos Laguna":      4.88,
    "Necaxa":             5.00,
    "Leon":               5.12,
    "Queretaro":          5.18,
    "Atletico San Luis":  5.24,
    "Atlas":              5.35,
    "Puebla":             5.82,
}
CORNERS_DEFAULT_CONTRA = 4.63  # promedio real de liga (concedidos)

# ─────────────────────────────────────────────────────────────────────────
# FUERZA_ATAQUE/DEFENSA separado por LOCAL y VISITA — Clausura 2026, 18
# equipos, verificado dígito por dígito contra los totales oficiales de
# temporada (GF/GC ya cargados en FUERZA_ATAQUE_BASE/FUERZA_DEFENSA_BASE):
# para cada equipo, gf_local+gf_visita y gc_local+gc_visita cuadran exacto
# con el total real, así que se confía en el desglose. Fuente: consulta a
# IA con verificación cruzada obligatoria contra los totales oficiales —
# no es una fuente primaria (tipo FotMob), así que si alguna vez consigues
# el dato de una fuente oficial (Liga MX, ESPN, Transfermarkt), reemplázalo.
# Valores YA convertidos a promedio por partido (goles / partidos jugados
# en esa categoría, local o visita).
# ─────────────────────────────────────────────────────────────────────────
FUERZA_ATAQUE_LOCAL = {
    "America": 10/9, "Atlante": 14/8, "Atlas": 10/9, "Atletico San Luis": 14/9,
    "Cruz Azul": 16/8, "Guadalajara": 20/8, "FC Juarez": 14/8, "Leon": 14/8,
    "Monterrey": 13/9, "Necaxa": 10/9, "Pachuca": 16/9, "Puebla": 9/9,
    "Pumas UNAM": 20/9, "Queretaro": 12/9, "Santos Laguna": 11/8, "Tijuana": 8/8,
    "Tigres": 16/8, "Toluca": 16/8,
}
FUERZA_ATAQUE_VISITA = {
    "America": 10/8, "Atlante": 8/9, "Atlas": 6/8, "Atletico San Luis": 10/8,
    "Cruz Azul": 15/9, "Guadalajara": 13/9, "FC Juarez": 12/9, "Leon": 8/9,
    "Monterrey": 9/8, "Necaxa": 9/8, "Pachuca": 9/8, "Puebla": 4/8,
    "Pumas UNAM": 14/8, "Queretaro": 5/8, "Santos Laguna": 9/9, "Tijuana": 11/9,
    "Tigres": 12/9, "Toluca": 12/9,
}
FUERZA_DEFENSA_LOCAL = {
    "America": 11/9, "Atlante": 16/8, "Atlas": 7/9, "Atletico San Luis": 12/9,
    "Cruz Azul": 6/8, "Guadalajara": 3/8, "FC Juarez": 14/8, "Leon": 12/8,
    "Monterrey": 14/9, "Necaxa": 10/9, "Pachuca": 9/9, "Puebla": 13/9,
    "Pumas UNAM": 10/9, "Queretaro": 9/9, "Santos Laguna": 12/8, "Tijuana": 6/8,
    "Tigres": 6/8, "Toluca": 6/8,
}
FUERZA_DEFENSA_VISITA = {
    "America": 6/8, "Atlante": 21/9, "Atlas": 11/8, "Atletico San Luis": 15/8,
    "Cruz Azul": 12/9, "Guadalajara": 14/9, "FC Juarez": 18/9, "Leon": 20/9,
    "Monterrey": 10/8, "Necaxa": 15/8, "Pachuca": 10/8, "Puebla": 13/8,
    "Pumas UNAM": 7/8, "Queretaro": 12/8, "Santos Laguna": 26/9, "Tijuana": 11/9,
    "Tigres": 12/9, "Toluca": 10/9,
}

# Remates totales y remates a puerta por equipo (mismo origen)
REMATES_TOTALES_EQUIPO = {
    "America": 14.5, "Tigres": 13.8, "Cruz Azul": 15.2, "Guadalajara": 13.1,
    "Monterrey": 14.0, "Pumas UNAM": 12.8, "Toluca": 13.5, "Pachuca": 13.2,
    "Atlas": 11.5, "Leon": 12.0, "Tijuana": 11.2, "Santos Laguna": 11.8,
    "Atletico San Luis": 10.9, "Necaxa": 10.5, "Atlante": 11.0,
    "Puebla": 9.8, "FC Juarez": 10.1, "Queretaro": 9.4,
}
REMATES_PUERTA_EQUIPO = {
    "America": 5.3, "Tigres": 4.9, "Cruz Azul": 5.5, "Guadalajara": 4.5,
    "Monterrey": 5.1, "Pumas UNAM": 4.4, "Toluca": 4.8, "Pachuca": 4.6,
    "Atlas": 3.9, "Leon": 4.1, "Tijuana": 3.8, "Santos Laguna": 4.0,
    "Atletico San Luis": 3.7, "Necaxa": 3.5, "Atlante": 3.6,
    "Puebla": 3.2, "FC Juarez": 3.3, "Queretaro": 3.0,
}
REMATES_PUERTA_DEFAULT = 3.5

# ─────────────────────────────────────────────────────────────────────────
# ⚠️ FALTA — BAJAS / LESIONES POR EQUIPO
# Esto se actualiza jornada a jornada, igual que hiciste en el Mundial.
# Pídele a Perplexity: "¿qué jugadores clave están lesionados o
# suspendidos de cara a la Jornada X del Apertura 2026 de Liga MX,
# equipo por equipo?" — mejor pedirlo semana a semana que de una vez.
# ─────────────────────────────────────────────────────────────────────────
BAJAS = {}

# ─────────────────────────────────────────────────────────────────────────
# DATOS_REALES_LIGAMX — resultados reales de tarjetas/córners por partido,
# igual patrón que DATOS_REALES en tu Mundial-predictor. Se llena a mano
# conforme me pasas los datos de cada jornada jugada. Formato:
#   "Local_Visitante": {"am": total_amarillas, "co": total_corners, "ro": total_rojas}
#   más el desglose por equipo (opcional): "am_l"/"am_v" = amarillas del
#   local/visitante y "ro_l"/"ro_v" = rojas del local/visitante. Con eso
#   liga_mx_algoritmo calcula solo el promedio de tarjetas POR EQUIPO del
#   Apertura (antes era una tabla fija copiada de ligamx.net a la J8).
# Con esto, evaluar_acierto() en liga_mx_supabase.py puede calificar
# apuestas de Tarjetas y Córners (ahora mismo quedan "pendientes" sin
# este dato). También sirve a futuro para recalibrar CORNERS_EQUIPO y
# ARBITROS_LIGA_MX con números reales en vez de proyecciones.
# ─────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────
# TARJETAS_EQUIPO_LIGAMX — total de amarillas/rojas reales por equipo en
# el Clausura 2026 (17 partidos cada uno). Esto es DISTINTO del promedio
# por árbitro que ya teníamos (ARBITROS_LIGA_MX) — aquí es "qué tan
# tarjetero es el ESTILO del equipo", independiente de quién pite.
# Atlante no tiene historial propio (recién ascendido) — usa el valor
# real de Mazatlán como mejor proxy disponible, igual criterio que con
# CORNERS_EQUIPO.
# ─────────────────────────────────────────────────────────────────────────
# Clausura 2027: amarillas/rojas reales de la fase regular del Apertura 2026
# (desglose am_l/am_v de DATOS_REALES, liga_mx_cambio_torneo.py). El nombre
# de la variable se conserva: es la base "del torneo anterior".
TARJETAS_EQUIPO_LIGAMX = {
    'Queretaro':          (49, 1, 17),
    'Pachuca':            (47, 2, 17),
    'FC Juarez':          (44, 1, 17),
    'Cruz Azul':          (40, 0, 17),
    'Leon':               (36, 4, 17),
    'America':            (35, 3, 17),
    'Monterrey':          (35, 6, 17),
    'Necaxa':             (34, 3, 17),
    'Atlas':              (32, 6, 17),
    'Tijuana':            (32, 1, 17),
    'Atlante':            (31, 2, 17),
    'Pumas UNAM':         (30, 5, 17),
    'Santos Laguna':      (30, 2, 17),
    'Tigres':             (29, 6, 17),
    'Toluca':             (25, 4, 17),
    'Puebla':             (20, 2, 17),
    'Atletico San Luis':  (19, 1, 17),
    'Guadalajara':        (19, 3, 17),
}

DATOS_REALES_LIGAMX = {
    # Clausura 2027 (el Apertura 2026 está en liga_mx_historico.py)
}

# ─────────────────────────────────────────────────────────────────────────
# NOTAS DE FORMATO — diferencias clave vs. el Mundial que ya tenías
# ─────────────────────────────────────────────────────────────────────────
# 1. NO hay grupos: son 17 jornadas de todos-contra-todos a un solo
#    partido. Tu función calcular_lambdas() se puede reusar casi igual,
#    pero la "tabla general" ahora se calcula acumulando puntos de las
#    17 jornadas (3 pts victoria, 1 empate, 0 derrota).
# 2. Liguilla: cuartos, semis y FINAL se juegan a IDA Y VUELTA (no
#    partido único con penales directo como en el Mundial). Tu lógica
#    de "probabilidad de clasificación" necesita sumar el marcador
#    global de ambos partidos, y solo ir a penales si hay empate en
#    el marcador agregado.
# 3. Sin Play-In: los 8 primeros de la tabla general avanzan directo a
#    cuartos — no hay ronda eliminatoria extra para el 7°-10° lugar
#    como en torneos anteriores.
# 4. Fixture congestion: pausa del 4-13 agosto por fase de grupos de
#    Leagues Cup 2026 — considera un factor de fatiga/rotación para
#    equipos que jueguen ambos torneos en semanas cercanas.


# ─────────────────────────────────────────────────────────────────────────
# LIGUILLA — identificar un partido por (local, visita, jornada)
# ─────────────────────────────────────────────────────────────────────────
# En la fase regular cada cruce local-visita ocurre una sola vez, así que
# (local, visita) bastaba como clave. En la Liguilla cada serie repite un
# cruce (ej. Toluca-Atlas fue J8 y es la ida de cuartos, J18), así que:
#   - HORARIOS_PARTIDO usa la clave (local, visita, jornada) para la Liguilla.
#   - DATOS_REALES_LIGAMX usa "Local_Visita_J18" para la Liguilla.
# Usar SIEMPRE estas funciones en vez de leer los diccionarios directo.
# Si no se pasa jornada, se toma el partido pendiente de ese cruce (el
# que se va a predecir) o, si ya se jugaron todos, el más reciente.
JORNADAS_FASE_REGULAR = 17

# Definición real de una final empatada en el global (tiempo extra y penales).
# Clave: (local, visita, jornada) del partido de VUELTA, igual que en PARTIDOS;
# goles como (local, visita). PARTIDOS guarda solo el marcador a 90 minutos.
DEFINICION_FINAL_REAL = {
    # Clausura 2027: se llena si la final se define en tiempo extra o penales.
}

RONDAS_LIGUILLA = {
    18: "Cuartos de final · ida",
    19: "Cuartos de final · vuelta",
    20: "Semifinal · ida",
    21: "Semifinal · vuelta",
    22: "Final · ida",
    23: "Final · vuelta",
}


def es_liguilla(jornada) -> bool:
    return jornada is not None and jornada > JORNADAS_FASE_REGULAR


def nombre_jornada(jornada) -> str:
    """"Jornada 5" o "Cuartos de final · ida"."""
    return RONDAS_LIGUILLA.get(jornada, f"Jornada {jornada}")


def nombre_jornada_corto(jornada) -> str:
    """"J5" o "Cuartos ida" (para chips, selectores y tarjetas)."""
    if not es_liguilla(jornada):
        return f"J{jornada}"
    return RONDAS_LIGUILLA.get(jornada, f"J{jornada}").replace(" de final", "").replace(" · ", " ")


def buscar_partido(local, visit, jornada=None, partidos=None):
    """Tupla de PARTIDOS de ese cruce: la de esa jornada si se pasa; si
    no, la pendiente (la que se va a predecir) o la última jugada."""
    partidos = PARTIDOS if partidos is None else partidos
    candidatos = [p for p in partidos if p[0] == local and p[1] == visit]
    if jornada is not None:
        candidatos = [p for p in candidatos if p[2] == jornada]
    if not candidatos:
        return None
    pendientes = [p for p in candidatos if p[4] is None]
    return pendientes[0] if pendientes else candidatos[-1]


def _jornada_resuelta(local, visit, jornada, partidos):
    if jornada is not None:
        return jornada
    p = buscar_partido(local, visit, partidos=partidos)
    return p[2] if p else None


def clave_horario(local, visit, jornada=None, partidos=None):
    j = _jornada_resuelta(local, visit, jornada, partidos)
    return (local, visit, j) if es_liguilla(j) else (local, visit)


def horario_partido(local, visit, jornada=None, default=None, partidos=None):
    """Fecha/hora "YYYY-MM-DD HH:MM" (centro de México) del partido."""
    return HORARIOS_PARTIDO.get(clave_horario(local, visit, jornada, partidos), default)


def clave_datos_reales(local, visit, jornada=None, partidos=None):
    j = _jornada_resuelta(local, visit, jornada, partidos)
    return f"{local}_{visit}_J{j}" if es_liguilla(j) else f"{local}_{visit}"


def datos_reales_partido(local, visit, jornada=None, default=None, partidos=None):
    """Entrada de DATOS_REALES_LIGAMX (tarjetas/córners reales) del partido."""
    return DATOS_REALES_LIGAMX.get(clave_datos_reales(local, visit, jornada, partidos), default)


# ─────────────────────────────────────────────────────────────────────────
# FILAS DE OTROS TORNEOS (Supabase)
# ─────────────────────────────────────────────────────────────────────────
# Filas guardadas antes de la columna `torneo` son todas del Apertura 2026.
TORNEO_LEGADO = "A2026"


def torneo_de_fila(fila: dict) -> str:
    """Clave de torneo de una fila de Supabase (las viejas no la traen)."""
    return (fila or {}).get("torneo") or TORNEO_LEGADO


def es_del_torneo_actual(fila: dict) -> bool:
    return torneo_de_fila(fila) == TORNEO_ACTUAL


def datos_de_torneo(torneo: str = None) -> dict:
    """{"partidos", "horarios", "datos_reales"} del torneo pedido: el
    actual sale de este archivo; uno terminado, de liga_mx_historico.
    None si el torneo no se conoce."""
    if torneo is None or torneo == TORNEO_ACTUAL:
        return {"partidos": PARTIDOS, "horarios": HORARIOS_PARTIDO, "datos_reales": DATOS_REALES_LIGAMX}
    from liga_mx_historico import TORNEOS
    return TORNEOS.get(torneo)


def horario_de_torneo(local, visit, jornada=None, torneo=None, default=None):
    """horario_partido() para un partido de cualquier torneo."""
    datos = datos_de_torneo(torneo)
    if datos is None:
        return default
    return datos["horarios"].get(clave_horario(local, visit, jornada, datos["partidos"]), default)
