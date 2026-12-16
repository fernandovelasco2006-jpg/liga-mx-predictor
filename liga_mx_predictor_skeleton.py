# ─────────────────────────────────────────────────────────────────────────
# LIGA MX · APERTURA 2026 · PREDICTOR — ESQUELETO INICIAL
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
TORNEO_ACTUAL = "A2026"
NOMBRE_TORNEO = "Apertura 2026"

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
# JORNADA 1 — confirmada (16-18 julio 2026)
# Formato: (local, visitante, jornada, estadio, resultado, arbitro)
# ⚠️ FALTA: árbitros asignados a estos partidos — pídele a Perplexity:
#   "¿quiénes son los árbitros centrales asignados a cada partido de la
#   Jornada 1 del Apertura 2026 de Liga MX?"
# ─────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────
# PARTIDOS — calendario OFICIAL completo (153 partidos, 17 jornadas),
# verificado automáticamente: cada equipo juega exactamente 1 vez por
# jornada, sin duplicados ni huecos. Estadio = casa del equipo local
# (América/Cruz Azul/Atlante comparten Estadio Banorte).
# ─────────────────────────────────────────────────────────────────────────
PARTIDOS = [
    ('Necaxa', 'Atlante', 1, 'Estadio Victoria', (2, 1), 'Yonatan Peinado Aguirre'),
    ('Tijuana', 'Tigres', 1, 'Estadio Caliente', (3, 1), 'Ismael Rosario Lopez Peñuelas'),
    ('Atletico San Luis', 'Cruz Azul', 1, 'Estadio Libertad Financiera', (2, 3), 'Adonai Escobedo Gonzalez'),
    ('Leon', 'Atlas', 1, 'Estadio Nou Camp', (2, 3), 'Jesus Rafael Lopez Valle'),
    ('FC Juarez', 'Puebla', 1, 'Estadio Olimpico Benito Juarez', (0, 1), 'Fernando Hernandez Gomez'),
    ('Pumas UNAM', 'Pachuca', 1, 'Estadio Olimpico Universitario', (0, 3), 'Vicente Jassiel Reynoso Arce'),
    ('Guadalajara', 'Toluca', 1, 'Estadio Akron', (0, 2), 'Daniel Quintero Huitron'),
    ('Monterrey', 'Santos Laguna', 1, 'Estadio BBVA', (3, 2), 'Marco Antonio Ortiz Nava'),
    ('Queretaro', 'America', 1, 'Estadio Corregidora', (0, 1), 'Luis Enrique Santander Aguirre'),
    ('Cruz Azul', 'Puebla', 2, 'Estadio Banorte', (2, 1), 'Karen Hernandez Andrade'),
    ('Toluca', 'Pumas UNAM', 2, 'Estadio Nemesio Diez', (1, 2), 'Victor Alfonso Caceres Hernandez'),
    ('Tigres', 'Atletico San Luis', 2, 'Estadio Universitario', (2, 2), 'Luis Alfredo Garcia Rodriguez'),
    ('Tijuana', 'Leon', 2, 'Estadio Caliente', (1, 0), 'Joaquin Alberto Vizcarra Armenta'),
    ('Atlante', 'America', 2, 'Estadio Banorte', (1, 1), 'Katia Itzel Garcia Mendoza'),
    ('Guadalajara', 'FC Juarez', 2, 'Estadio Akron', (1, 0), 'Cesar Arturo Ramos Palazuelos'),
    ('Santos Laguna', 'Atlas', 2, 'Estadio TSM Corona', (0, 1), 'Martin Molina Astorga'),
    ('Necaxa', 'Monterrey', 2, 'Estadio Victoria', (2, 1), 'Ivan Antonio Lopez Sanchez'),
    ('Pachuca', 'Queretaro', 2, 'Estadio Hidalgo', (1, 2), 'Maximiliano Quintero Hernandez'),
    ('Puebla', 'Guadalajara', 3, 'Estadio Cuauhtemoc', (1, 1), 'Adonai Escobedo Gonzalez'),
    ('FC Juarez', 'Pumas UNAM', 3, 'Estadio Olimpico Benito Juarez', (1, 5), 'Mario Terrazas Chavez'),
    ('Atletico San Luis', 'Tijuana', 3, 'Estadio Libertad Financiera', (0, 0), 'Vicente Jassiel Reynoso Arce'),
    ('Queretaro', 'Tigres', 3, 'Estadio Corregidora', (3, 2), 'Katia Itzel Garcia Mendoza'),
    ('Atlas', 'Monterrey', 3, 'Estadio Jalisco', (0, 2), 'Jorge Abraham Camacho Peregrina'),
    ('Leon', 'Pachuca', 3, 'Estadio Nou Camp', (1, 0), 'Fernando Hernandez Gomez'),
    ('Cruz Azul', 'Atlante', 3, 'Estadio Ciudad de los Deportes', (2, 3), 'Abraham De Jesus Quirarte Contreras'),
    ('America', 'Santos Laguna', 3, 'Estadio Azteca', (3, 0), 'Victor Alfonso Caceres Hernandez'),
    ('Toluca', 'Necaxa', 3, 'Estadio Nemesio Diez', (3, 1), 'Jesus Rafael Lopez Valle'),
    ('Atlante', 'Toluca', 4, 'Estadio Banorte', (0, 0), 'Salvador Perez Villalobos'),
    ('Monterrey', 'FC Juarez', 4, 'Estadio BBVA', (6, 1), 'Luis Alfredo Garcia Rodriguez'),
    ('Atlas', 'Tigres', 4, 'Estadio Jalisco', (2, 1), 'Cesar Arturo Ramos Palazuelos'),
    ('Pumas UNAM', 'Queretaro', 4, 'Estadio Olimpico Universitario', (0, 0), 'Karen Hernandez Andrade'),
    ('America', 'Atletico San Luis', 4, 'Estadio Banorte', (3, 0), 'Maximiliano Quintero Hernandez'),
    ('Santos Laguna', 'Guadalajara', 4, 'Estadio TSM Corona', (0, 1), 'Vicente Jassiel Reynoso Arce'),
    ('Tijuana', 'Cruz Azul', 4, 'Estadio Caliente', (2, 1), 'Victor Alfonso Caceres Hernandez'),
    ('Necaxa', 'Leon', 4, 'Estadio Victoria', (1, 2), 'Luis Enrique Santander Aguirre'),
    ('Pachuca', 'Puebla', 4, 'Estadio Hidalgo', (2, 3), 'Aldo Ballesteros Barba'),
    ('Puebla', 'Santos Laguna', 5, 'Estadio Cuauhtemoc', (3, 2), 'Daniel Quintero Huitron'),
    ('FC Juarez', 'America', 5, 'Estadio Olimpico Benito Juarez', (1, 2), 'Ismael Rosario Lopez Peñuelas'),
    ('Guadalajara', 'Tijuana', 5, 'Estadio Akron', (5, 2), 'Mario Terrazas Chavez'),
    ('Queretaro', 'Toluca', 5, 'Estadio Corregidora', (1, 2), 'Yonatan Peinado Aguirre'),
    ('Leon', 'Monterrey', 5, 'Estadio Leon', (2, 0), 'Cesar Arturo Ramos Palazuelos'),
    ('Tigres', 'Atlante', 5, 'Estadio Universitario', (2, 0), 'Fernando Hernandez Gomez'),
    ('Cruz Azul', 'Atlas', 5, 'Estadio Ciudad de los Deportes', (0, 2), 'Guillermo Pacheco Larios'),
    ('Atletico San Luis', 'Pachuca', 5, 'Alfonso Lastras Ramirez', (1, 1), 'Adonai Escobedo Gonzalez'),
    ('Pumas UNAM', 'Necaxa', 5, 'Estadio Olimpico Universitario', (1, 1), 'Marco Antonio Ortiz Nava'),
    ('Atlante', 'Leon', 6, 'Estadio Banorte', (1, 1), 'Martin Molina Astorga'),
    ('Necaxa', 'Cruz Azul', 6, 'Estadio Victoria', (1, 3), 'Ismael Rosario Lopez Peñuelas'),
    ('Tijuana', 'Pumas UNAM', 6, 'Estadio Caliente', (2, 0), 'Cesar Arturo Ramos Palazuelos'),
    ('Pachuca', 'Guadalajara', 6, 'Estadio Hidalgo', (1, 1), 'Victor Alfonso Caceres Hernandez'),
    ('Atlas', 'Queretaro', 6, 'Estadio Jalisco', (1, 3), 'Marco Antonio Ortiz Nava'),
    ('America', 'Puebla', 6, 'Estadio Banorte', (2, 0), 'Salvador Perez Villalobos'),
    ('Santos Laguna', 'Tigres', 6, 'Estadio TSM Corona', (0, 0), 'Jesus Rafael Lopez Valle'),
    ('Toluca', 'FC Juarez', 6, 'Estadio Nemesio Diez', (4, 0), 'Abraham De Jesus Quirarte Contreras'),
    ('Monterrey', 'Atletico San Luis', 6, 'Estadio BBVA', (1, 3), 'Luis Enrique Santander Aguirre'),
    ('Puebla', 'Toluca', 7, 'Estadio Cuauhtemoc', (0, 1), 'Maximiliano Quintero Hernandez'),
    ('FC Juarez', 'Pachuca', 7, 'Estadio Olimpico Benito Juarez', (0, 2), 'Katia Itzel Garcia Mendoza'),
    ('Atletico San Luis', 'Guadalajara', 7, 'Estadio Libertad Financiera', (0, 3), 'Jorge Abraham Camacho Peregrina'),
    ('Queretaro', 'Monterrey', 7, 'Estadio Corregidora', (0, 1), 'Luis Enrique Santander Aguirre'),
    ('Tigres', 'Necaxa', 7, 'Estadio Universitario', (1, 1), 'Karen Hernandez Andrade'),
    ('America', 'Tijuana', 7, 'Estadio Banorte', (1, 1), 'Fernando Hernandez Gomez'),  # designación FMF (antes Quintero Hernandez); jugado el 28/oct
    ('Atlas', 'Atlante', 7, 'Estadio Jalisco', (1, 1), 'Ivan Antonio Lopez Sanchez'),
    ('Pumas UNAM', 'Leon', 7, 'Estadio Olimpico Universitario', (3, 1), None),
    ('Cruz Azul', 'Santos Laguna', 7, 'Estadio Banorte', (1, 0), None),
    ('Necaxa', 'Puebla', 8, 'Estadio Victoria', (0, 1), 'Joaquin Alberto Vizcarra Armenta'),
    ('Atlante', 'Pachuca', 8, 'Estadio Banorte', (0, 3), 'Marco Antonio Ortiz Nava'),
    ('Tijuana', 'Queretaro', 8, 'Estadio Caliente', (0, 1), 'Fernando Hernandez Gomez'),
    ('Cruz Azul', 'America', 8, 'Estadio Banorte', (4, 3), 'Luis Enrique Santander Aguirre'),
    ('Toluca', 'Atlas', 8, 'Estadio Nemesio Diez', (5, 2), 'Mario Terrazas Chavez'),
    ('Leon', 'Atletico San Luis', 8, 'Estadio Nou Camp', (2, 0), 'Daniel Quintero Huitron'),
    ('Santos Laguna', 'FC Juarez', 8, 'Estadio TSM Corona', (2, 1), 'Guillermo Pacheco Larios'),
    ('Guadalajara', 'Pumas UNAM', 8, 'Estadio Akron', (3, 0), 'Maximiliano Quintero Hernandez'),
    ('Monterrey', 'Tigres', 8, 'Estadio BBVA', (0, 0), 'Ismael Rosario Lopez Peñuelas'),
    ('Puebla', 'Atlante', 9, 'Estadio Cuauhtemoc', (1, 1), 'Aldo Ballesteros Barba'),
    ('FC Juarez', 'Tigres', 9, 'Estadio Olimpico Benito Juarez', (2, 0), 'Marco Antonio Ortiz Nava'),
    ('Atletico San Luis', 'Necaxa', 9, 'Estadio Libertad Financiera', (3, 1), 'Katia Itzel Garcia Mendoza'),
    ('Atlas', 'Pumas UNAM', 9, 'Estadio Jalisco', (1, 1), 'Oscar Mejia Garcia'),
    ('Monterrey', 'Cruz Azul', 9, 'Estadio BBVA', (1, 0), 'Jesus Rafael Lopez Valle'),
    ('America', 'Guadalajara', 9, 'Estadio Banorte', (2, 2), 'Victor Alfonso Caceres Hernandez'),
    ('Toluca', 'Santos Laguna', 9, 'Estadio Nemesio Diez', (2, 3), 'Luis Alfredo Garcia Rodriguez'),
    ('Pachuca', 'Tijuana', 9, 'Estadio Hidalgo', (2, 2), 'Jorge Abraham Camacho Peregrina'),
    ('Queretaro', 'Leon', 9, 'Estadio Corregidora', (1, 1), 'Ismael Rosario Lopez Peñuelas'),
    ('Atlante', 'Monterrey', 10, 'Estadio Banorte', (4, 2), 'Mario Terrazas Chavez'),
    ('Tijuana', 'Atlas', 10, 'Estadio Caliente', (2, 3), 'Luis Enrique Santander Aguirre'),
    ('Guadalajara', 'Queretaro', 10, 'Estadio Akron', (0, 2), 'Salvador Perez Villalobos'),
    ('Santos Laguna', 'Pachuca', 10, 'Estadio TSM Corona', (1, 0), 'Adonai Escobedo Gonzalez'),
    ('Tigres', 'Puebla', 10, 'Estadio Universitario', (1, 0), 'Vicente Jassiel Reynoso Arce'),
    ('Cruz Azul', 'Toluca', 10, 'Estadio Banorte', (3, 3), 'Katia Itzel Garcia Mendoza'),
    ('Pumas UNAM', 'Atletico San Luis', 10, 'Estadio Olimpico Universitario', (2, 3), 'Victor Alfonso Caceres Hernandez'),
    ('Leon', 'FC Juarez', 10, 'Estadio Nou Camp', (2, 1), 'Yonatan Peinado Aguirre'),
    ('Necaxa', 'America', 10, 'Estadio Victoria', (2, 4), 'Guillermo Pacheco Larios'),
    ('Queretaro', 'Atlante', 11, 'Estadio Corregidora', (2, 0), 'Joaquin Alberto Vizcarra Armenta'),
    ('Puebla', 'Leon', 11, 'Estadio Cuauhtemoc', (1, 1), 'Jorge Abraham Camacho Peregrina'),
    ('Tigres', 'Toluca', 11, 'Estadio Universitario', (3, 2), 'Daniel Quintero Huitron'),
    ('FC Juarez', 'Tijuana', 11, 'Estadio Olimpico Benito Juarez', (1, 1), 'Jesus Rafael Lopez Valle'),
    ('Atlas', 'Guadalajara', 11, 'Estadio Jalisco', (1, 1), 'Marco Antonio Ortiz Nava'),
    ('America', 'Monterrey', 11, 'Estadio Banorte', (1, 1), 'Oscar Mejia Garcia'),
    ('Pachuca', 'Necaxa', 11, 'Estadio Hidalgo', (3, 3), 'Maximiliano Quintero Hernandez'),
    ('Atletico San Luis', 'Santos Laguna', 11, 'Estadio Libertad Financiera', (1, 2), 'Fernando Hernandez Gomez'),
    ('Pumas UNAM', 'Cruz Azul', 11, 'Estadio Olimpico Universitario', (3, 3), 'Ismael Rosario Lopez Peñuelas'),
    ('Necaxa', 'Atlas', 12, 'Estadio Victoria', (0, 2), 'Victor Alfonso Caceres Hernandez'),
    ('Tijuana', 'Puebla', 12, 'Estadio Caliente', (0, 0), 'Daniel Quintero Huitron'),
    ('Atlante', 'Pumas UNAM', 12, 'Estadio Banorte', (1, 2), 'Luis Enrique Santander Aguirre'),
    ('Guadalajara', 'Tigres', 12, 'Estadio Akron', (1, 1), 'Fernando Hernandez Gomez'),
    ('Santos Laguna', 'Queretaro', 12, 'Estadio TSM Corona', (5, 0), 'Mario Terrazas Chavez'),
    ('Leon', 'America', 12, 'Estadio Nou Camp', (3, 5), 'Ismael Rosario Lopez Peñuelas'),
    ('Toluca', 'Atletico San Luis', 12, 'Estadio Nemesio Diez', (1, 1), 'Marco Antonio Ortiz Nava'),
    ('Cruz Azul', 'FC Juarez', 12, 'Estadio Banorte', (5, 0), 'Salvador Perez Villalobos'),
    ('Monterrey', 'Pachuca', 12, 'Estadio BBVA', (2, 1), 'Cesar Arturo Ramos Palazuelos'),
    ('FC Juarez', 'Atlante', 13, 'Estadio Olimpico Benito Juarez', (0, 1), 'Katia Itzel Garcia Mendoza'),
    ('Atletico San Luis', 'Queretaro', 13, 'Estadio Libertad Financiera', (2, 1), 'Adonai Escobedo Gonzalez'),
    ('Tigres', 'Leon', 13, 'Estadio Universitario', (0, 2), 'Marco Antonio Ortiz Nava'),
    ('Guadalajara', 'Necaxa', 13, 'Estadio Akron', (1, 0), 'Vicente Jassiel Reynoso Arce'),
    ('Puebla', 'Monterrey', 13, 'Estadio Cuauhtemoc', (1, 4), 'Ismael Rosario Lopez Peñuelas'),
    ('Atlas', 'America', 13, 'Estadio Jalisco', (2, 5), 'Cesar Arturo Ramos Palazuelos'),
    ('Toluca', 'Tijuana', 13, 'Estadio Nemesio Diez', (2, 2), 'Joaquin Alberto Vizcarra Armenta'),
    ('Pachuca', 'Cruz Azul', 13, 'Estadio Hidalgo', (1, 2), 'Daniel Quintero Huitron'),
    ('Santos Laguna', 'Pumas UNAM', 13, 'Estadio TSM Corona', (2, 0), 'Guillermo Pacheco Larios'),
    ('Necaxa', 'FC Juarez', 14, 'Estadio Victoria', (1, 1), 'Martin Molina Astorga'),
    ('Atlante', 'Atletico San Luis', 14, 'Estadio Banorte', (0, 1), 'Ivan Antonio Lopez Sanchez'),  # designación FMF (antes Lopez Peñuelas)
    ('Leon', 'Toluca', 14, 'Estadio Nou Camp', (1, 1), 'Fernando Hernandez Gomez'),
    ('Monterrey', 'Guadalajara', 14, 'Estadio BBVA', (0, 1), 'Victor Alfonso Caceres Hernandez'),
    ('Pumas UNAM', 'Tigres', 14, 'Estadio Olimpico Universitario', (1, 1), 'Jorge Abraham Camacho Peregrina'),
    ('Atlas', 'Puebla', 14, 'Estadio Jalisco', (4, 3), 'Abraham De Jesus Quirarte Contreras'),
    ('America', 'Pachuca', 14, 'Estadio Banorte', (1, 2), 'Maximiliano Quintero Hernandez'),
    ('Queretaro', 'Cruz Azul', 14, 'Estadio Corregidora', (1, 3), 'Cesar Arturo Ramos Palazuelos'),
    ('Tijuana', 'Santos Laguna', 14, 'Estadio Caliente', (4, 1), 'Luis Enrique Santander Aguirre'),
    ('FC Juarez', 'Queretaro', 15, 'Estadio Olimpico Benito Juarez', (3, 1), 'Marco Antonio Ortiz Nava'),
    ('Atletico San Luis', 'Atlas', 15, 'Estadio Libertad Financiera', (0, 1), 'Katia Itzel Garcia Mendoza'),
    ('Puebla', 'Pumas UNAM', 15, 'Estadio Cuauhtemoc', (1, 2), 'Oscar Mejia Garcia'),
    ('Pachuca', 'Tigres', 15, 'Estadio Hidalgo', (3, 0), 'Victor Alfonso Caceres Hernandez'),
    ('Monterrey', 'Tijuana', 15, 'Estadio BBVA', (3, 3), 'Jorge Abraham Camacho Peregrina'),
    ('Guadalajara', 'Atlante', 15, 'Estadio Akron', (4, 2), 'Adonai Escobedo Gonzalez'),
    ('America', 'Toluca', 15, 'Estadio Banorte', (2, 2), 'Luis Enrique Santander Aguirre'),
    ('Santos Laguna', 'Necaxa', 15, 'Estadio TSM Corona', (1, 0), 'Daniel Quintero Huitron'),
    ('Cruz Azul', 'Leon', 15, 'Estadio Banorte', (2, 1), 'Jesus Rafael Lopez Valle'),
    ('Necaxa', 'Tijuana', 16, 'Estadio Victoria', (1, 0), 'Adonai Escobedo Gonzalez'),
    ('Atletico San Luis', 'FC Juarez', 16, 'Estadio Libertad Financiera', (0, 1), 'Victor Alfonso Caceres Hernandez'),
    ('Atlante', 'Santos Laguna', 16, 'Estadio Banorte', (0, 2), 'Marco Antonio Ortiz Nava'),
    ('Atlas', 'Pachuca', 16, 'Estadio Jalisco', (1, 4), 'Fernando Hernandez Gomez'),
    ('Tigres', 'Cruz Azul', 16, 'Estadio Universitario', (2, 3), 'Ismael Rosario Lopez Peñuelas'),
    ('Toluca', 'Monterrey', 16, 'Estadio Nemesio Diez', (4, 0), 'Daniel Quintero Huitron'),
    ('Pumas UNAM', 'America', 16, 'Estadio Olimpico Universitario', (2, 2), 'Cesar Arturo Ramos Palazuelos'),
    ('Queretaro', 'Puebla', 16, 'Estadio Corregidora', (0, 2), 'Katia Itzel Garcia Mendoza'),
    ('Leon', 'Guadalajara', 16, 'Estadio Nou Camp', (1, 1), 'Guillermo Pacheco Larios'),
    ('Puebla', 'Atletico San Luis', 17, 'Estadio Cuauhtemoc', (1, 1), 'Karen Hernandez Andrade'),
    ('FC Juarez', 'Atlas', 17, 'Estadio Olimpico Benito Juarez', (3, 3), 'Adonai Escobedo Gonzalez'),
    ('Tijuana', 'Atlante', 17, 'Estadio Caliente', (1, 0), 'Maximiliano Quintero Hernandez'),
    ('Santos Laguna', 'Leon', 17, 'Estadio TSM Corona', (1, 2), 'Luis Enrique Santander Aguirre'),
    ('Pachuca', 'Toluca', 17, 'Estadio Hidalgo', (2, 0), 'Jesus Rafael Lopez Valle'),
    ('Pumas UNAM', 'Monterrey', 17, 'Estadio Olimpico Universitario', (0, 2), 'Fernando Hernandez Gomez'),
    ('Tigres', 'America', 17, 'Estadio Universitario', (1, 0), 'Guillermo Pacheco Larios'),
    ('Guadalajara', 'Cruz Azul', 17, 'Estadio Akron', (1, 0), 'Daniel Quintero Huitron'),
    ('Queretaro', 'Necaxa', 17, 'Estadio Corregidora', (2, 2), 'Salvador Perez Villalobos'),
    # ── LIGUILLA ──────────────────────────────────────────────────────
    # Jornadas 18+ = Liguilla (ver RONDAS_LIGUILLA más abajo). Cada cruce
    # repite un partido de la fase regular, así que horarios y datos
    # reales de la Liguilla usan claves con jornada (ver horario_partido()
    # y datos_reales_partido()). Árbitros: None hasta que la FMF designe.
    # Cuartos de final (calendario Sofascore pegado por fer 2026-11-24):
    # 1 Guadalajara v 8 Pachuca, 2 Cruz Azul v 7 Leon, 3 America v 6
    # Monterrey, 4 Atlas v 5 Toluca. Ida de local el peor posicionado.
    # Árbitros J18: comunicado FMF 154/2026 (24/11), pasado por fer.
    ('Toluca', 'Atlas', 18, 'Estadio Nemesio Diez', (2, 0), 'Guillermo Pacheco Larios'),
    ('Monterrey', 'America', 18, 'Estadio BBVA', (0, 0), 'Victor Alfonso Caceres Hernandez'),
    ('Pachuca', 'Guadalajara', 18, 'Estadio Hidalgo', (2, 1), 'Fernando Hernandez Gomez'),
    ('Leon', 'Cruz Azul', 18, 'Estadio Nou Camp', (0, 4), 'Cesar Arturo Ramos Palazuelos'),
    ('Atlas', 'Toluca', 19, 'Estadio Jalisco', (2, 2), 'Jesus Rafael Lopez Valle'),
    ('America', 'Monterrey', 19, 'Estadio Banorte', (0, 2), 'Luis Enrique Santander Aguirre'),
    ('Guadalajara', 'Pachuca', 19, 'Estadio Akron', (4, 1), 'Daniel Quintero Huitron'),
    ('Cruz Azul', 'Leon', 19, 'Estadio Banorte', (2, 2), 'Adonai Escobedo Gonzalez'),
    # Semifinales (reclasificación): 1 Guadalajara v 6 Monterrey, 2 Cruz Azul
    # v 5 Toluca. Ida de local el peor posicionado. Árbitros: designaciones FMF (capturas de fer, 2026-12-04).
    ('Toluca', 'Cruz Azul', 20, 'Estadio Nemesio Diez', (2, 1), 'Victor Alfonso Caceres Hernandez'),
    ('Monterrey', 'Guadalajara', 20, 'Estadio BBVA', (0, 0), 'Cesar Arturo Ramos Palazuelos'),
    ('Cruz Azul', 'Toluca', 21, 'Estadio Banorte', (2, 0), 'Luis Enrique Santander Aguirre'),
    ('Guadalajara', 'Monterrey', 21, 'Estadio Akron', (1, 1), 'Fernando Hernandez Gomez'),
    # Final: 1 Guadalajara v 2 Cruz Azul. Ida de local el peor posicionado.
    # Árbitros: J23 designación FMF (captura de fer, 2026-12-12); J22 confirmado por
    # TUDN/Claro Sports (dato de fer, 2026-12-16).
    # J23: resultado a 90 minutos (global 2-2). Tiempo extra 1-1 (vuelta
    # 2-1 tras 120', global 3-3) y Cruz Azul campeón 5-4 en penales (bicampeón).
    ('Cruz Azul', 'Guadalajara', 22, 'Estadio Banorte', (2, 1), 'Victor Alfonso Caceres Hernandez'),
    ('Guadalajara', 'Cruz Azul', 23, 'Estadio Akron', (1, 0), 'Cesar Arturo Ramos Palazuelos'),
]

# ─────────────────────────────────────────────────────────────────────────
# HORARIOS_PARTIDO — igual estructura que usaste en el Mundial.
# Formato "YYYY-MM-DD HH:MM", tiempo del centro de México.
# ─────────────────────────────────────────────────────────────────────────
HORARIOS_PARTIDO = {
    ('Necaxa', 'Atlante'): '2026-07-16 19:00',
    ('Tijuana', 'Tigres'): '2026-07-16 20:10',
    ('Atletico San Luis', 'Cruz Azul'): '2026-07-17 19:00',
    ('Leon', 'Atlas'): '2026-07-17 19:00',
    ('FC Juarez', 'Puebla'): '2026-07-17 21:00',
    ('Pumas UNAM', 'Pachuca'): '2026-07-18 17:00',
    ('Guadalajara', 'Toluca'): '2026-07-18 19:07',
    ('Monterrey', 'Santos Laguna'): '2026-07-18 19:05',
    ('Queretaro', 'America'): '2026-07-18 21:10',
    ('Cruz Azul', 'Puebla'): '2026-07-21 19:00',
    ('Toluca', 'Pumas UNAM'): '2026-07-21 21:05',
    ('Tigres', 'Atletico San Luis'): '2026-07-25 21:00',
    ('Tijuana', 'Leon'): '2026-07-24 20:00',
    ('Atlante', 'America'): '2026-07-24 21:00',
    ('Guadalajara', 'FC Juarez'): '2026-07-25 17:07',
    ('Santos Laguna', 'Atlas'): '2026-07-25 21:00',
    ('Necaxa', 'Monterrey'): '2026-07-26 17:00',
    ('Pachuca', 'Queretaro'): '2026-07-26 19:06',
    ('Puebla', 'Guadalajara'): '2026-07-31 19:00',
    ('FC Juarez', 'Pumas UNAM'): '2026-07-31 20:00',
    ('Atletico San Luis', 'Tijuana'): '2026-07-31 21:00',
    ('Queretaro', 'Tigres'): '2026-08-01 17:00',
    ('Atlas', 'Monterrey'): '2026-08-01 18:00',
    ('Leon', 'Pachuca'): '2026-08-01 18:00',
    ('Cruz Azul', 'Atlante'): '2026-08-01 20:00',
    ('America', 'Santos Laguna'): '2026-08-02 16:00',
    ('Toluca', 'Necaxa'): '2026-08-02 18:00',
    ('Atlante', 'Toluca'): '2026-08-15 17:00',
    ('Monterrey', 'FC Juarez'): '2026-08-15 19:00',
    ('Atlas', 'Tigres'): '2026-08-15 20:00',
    ('Pumas UNAM', 'Queretaro'): '2026-08-16 11:00',
    ('America', 'Atletico San Luis'): '2026-08-16 16:00',
    ('Santos Laguna', 'Guadalajara'): '2026-08-16 19:00',
    ('Tijuana', 'Cruz Azul'): '2026-08-16 20:00',
    ('Necaxa', 'Leon'): '2026-08-17 18:00',
    ('Pachuca', 'Puebla'): '2026-08-17 21:00',
    ('Puebla', 'Santos Laguna'): '2026-08-21 18:00',
    ('FC Juarez', 'America'): '2026-08-21 20:00',
    ('Guadalajara', 'Tijuana'): '2026-08-22 16:07',
    ('Queretaro', 'Toluca'): '2026-08-22 17:00',
    ('Leon', 'Monterrey'): '2026-08-22 19:00',
    ('Tigres', 'Atlante'): '2026-08-22 20:00',
    ('Cruz Azul', 'Atlas'): '2026-08-22 20:00',
    ('Pumas UNAM', 'Necaxa'): '2026-08-23 19:00',
    ('Atlante', 'Leon'): '2026-08-28 18:00',
    ('Necaxa', 'Cruz Azul'): '2026-08-28 18:00',
    ('Tijuana', 'Pumas UNAM'): '2026-08-28 21:00',
    ('Pachuca', 'Guadalajara'): '2026-08-29 16:00',
    ('Atlas', 'Queretaro'): '2026-08-29 17:00',
    ('America', 'Puebla'): '2026-08-29 19:00',
    ('Santos Laguna', 'Tigres'): '2026-08-29 20:00',
    ('Toluca', 'FC Juarez'): '2026-08-30 17:00',
    ('Monterrey', 'Atletico San Luis'): '2026-08-30 19:00',
    ('Puebla', 'Toluca'): '2026-09-15 19:00',
    ('FC Juarez', 'Pachuca'): '2026-09-04 21:00',
    ('Atletico San Luis', 'Guadalajara'): '2026-09-05 17:00',
    ('Queretaro', 'Monterrey'): '2026-11-14 19:00',
    ('Tigres', 'Necaxa'): '2026-09-05 19:00',
    ('America', 'Tijuana'): '2026-10-28 21:00',
    ('Atlas', 'Atlante'): '2026-09-05 21:00',
    ('Pumas UNAM', 'Leon'): '2026-09-10 21:05',
    ('Cruz Azul', 'Santos Laguna'): '2026-09-06 17:00',
    ('Necaxa', 'Puebla'): '2026-09-11 19:00',
    ('Atlante', 'Pachuca'): '2026-09-11 21:00',
    ('Tijuana', 'Queretaro'): '2026-09-11 21:10',
    ('Cruz Azul', 'America'): '2026-09-12 21:15',
    ('Toluca', 'Atlas'): '2026-09-12 17:05',
    ('Leon', 'Atletico San Luis'): '2026-09-14 19:00',
    ('Santos Laguna', 'FC Juarez'): '2026-09-13 19:00',
    ('Guadalajara', 'Pumas UNAM'): '2026-09-13 19:07',
    ('Monterrey', 'Tigres'): '2026-09-12 19:10',
    ('Puebla', 'Atlante'): '2026-09-18 19:00',
    ('FC Juarez', 'Tigres'): '2026-09-18 21:00',
    ('Atletico San Luis', 'Necaxa'): '2026-09-19 17:00',
    ('Atlas', 'Pumas UNAM'): '2026-09-19 17:00',
    ('Monterrey', 'Cruz Azul'): '2026-09-19 19:00',
    ('America', 'Guadalajara'): '2026-09-19 21:00',
    ('Toluca', 'Santos Laguna'): '2026-09-20 18:00',
    ('Pachuca', 'Tijuana'): '2026-09-20 18:00',
    ('Queretaro', 'Leon'): '2026-09-20 20:05',
    ('Atlante', 'Monterrey'): '2026-09-25 19:00',
    ('Tijuana', 'Atlas'): '2026-09-25 21:00',
    ('Guadalajara', 'Queretaro'): '2026-09-26 17:07',
    ('Santos Laguna', 'Pachuca'): '2026-09-26 19:00',
    ('Tigres', 'Puebla'): '2026-09-26 19:00',
    ('Cruz Azul', 'Toluca'): '2026-09-26 17:00',
    ('Pumas UNAM', 'Atletico San Luis'): '2026-09-27 12:00',
    ('Leon', 'FC Juarez'): '2026-09-27 19:00',
    ('Necaxa', 'America'): '2026-09-27 21:00',
    ('Queretaro', 'Atlante'): '2026-10-10 17:00',  # corregido: estaba mal como 09/10 19:00 (venía de un error de extracción del calendario original); confirmado 10/10 17:00 hora CDMX vía FoxSports
    ('Puebla', 'Leon'): '2026-10-09 19:00',
    ('Tigres', 'Toluca'): '2026-10-09 21:00',
    ('FC Juarez', 'Tijuana'): '2026-10-10 17:00',
    ('Atlas', 'Guadalajara'): '2026-10-10 19:00',
    ('America', 'Monterrey'): '2026-10-10 21:10',
    ('Pachuca', 'Necaxa'): '2026-10-11 17:10',
    ('Atletico San Luis', 'Santos Laguna'): '2026-10-11 17:00',
    ('Pumas UNAM', 'Cruz Azul'): '2026-10-11 19:15',
    ('Necaxa', 'Atlas'): '2026-10-16 19:00',
    ('Tijuana', 'Puebla'): '2026-10-16 21:00',
    ('Atlante', 'Pumas UNAM'): '2026-10-16 21:00',
    ('Guadalajara', 'Tigres'): '2026-10-17 17:07',
    ('Santos Laguna', 'Queretaro'): '2026-10-17 17:00',
    ('Leon', 'America'): '2026-10-17 19:00',
    ('Toluca', 'Atletico San Luis'): '2026-10-17 19:00',
    ('Cruz Azul', 'FC Juarez'): '2026-10-17 21:10',
    ('Monterrey', 'Pachuca'): '2026-10-18 19:00',
    ('FC Juarez', 'Atlante'): '2026-10-20 19:00',
    ('Atletico San Luis', 'Queretaro'): '2026-10-20 19:00',
    ('Tigres', 'Leon'): '2026-10-20 21:10',
    ('Guadalajara', 'Necaxa'): '2026-10-20 18:07',
    ('Puebla', 'Monterrey'): '2026-10-21 19:00',
    ('Atlas', 'America'): '2026-10-21 19:00',
    ('Toluca', 'Tijuana'): '2026-10-21 19:00',
    ('Pachuca', 'Cruz Azul'): '2026-10-21 21:10',
    ('Santos Laguna', 'Pumas UNAM'): '2026-10-21 21:10',
    ('Necaxa', 'FC Juarez'): '2026-10-23 19:00',
    ('Atlante', 'Atletico San Luis'): '2026-10-23 21:00',
    ('Leon', 'Toluca'): '2026-10-24 17:00',
    ('Monterrey', 'Guadalajara'): '2026-10-24 19:00',
    ('Pumas UNAM', 'Tigres'): '2026-10-24 21:10',
    ('Atlas', 'Puebla'): '2026-10-25 17:00',
    ('America', 'Pachuca'): '2026-10-25 19:05',
    ('Queretaro', 'Cruz Azul'): '2026-10-25 19:00',
    ('Tijuana', 'Santos Laguna'): '2026-10-25 20:10',
    ('FC Juarez', 'Queretaro'): '2026-10-30 20:00',
    ('Atletico San Luis', 'Atlas'): '2026-10-30 20:00',
    ('Puebla', 'Pumas UNAM'): '2026-10-30 21:00',
    ('Pachuca', 'Tigres'): '2026-10-31 18:00',
    ('Monterrey', 'Tijuana'): '2026-10-31 20:00',
    ('Guadalajara', 'Atlante'): '2026-10-31 20:07',
    ('America', 'Toluca'): '2026-10-31 22:00',
    ('Santos Laguna', 'Necaxa'): '2026-11-01 17:00',
    ('Cruz Azul', 'Leon'): '2026-11-01 19:00',
    ('Necaxa', 'Tijuana'): '2026-11-06 20:00',
    ('Atletico San Luis', 'FC Juarez'): '2026-11-06 20:00',
    ('Atlante', 'Santos Laguna'): '2026-11-06 22:00',
    ('Atlas', 'Pachuca'): '2026-11-07 18:00',
    ('Tigres', 'Cruz Azul'): '2026-11-07 18:00',
    ('Toluca', 'Monterrey'): '2026-11-07 20:00',
    ('Pumas UNAM', 'America'): '2026-11-07 21:00',
    ('Queretaro', 'Puebla'): '2026-11-08 19:00',
    ('Leon', 'Guadalajara'): '2026-11-08 21:00',
    ('Puebla', 'Atletico San Luis'): '2026-11-20 20:00',
    ('FC Juarez', 'Atlas'): '2026-11-20 22:00',
    ('Tijuana', 'Atlante'): '2026-11-20 22:00',
    ('Santos Laguna', 'Leon'): '2026-11-21 18:00',
    ('Pachuca', 'Toluca'): '2026-11-21 17:00',
    ('Pumas UNAM', 'Monterrey'): '2026-11-21 20:00',
    ('Tigres', 'America'): '2026-11-21 22:00',
    ('Guadalajara', 'Cruz Azul'): '2026-11-22 18:07',
    ('Queretaro', 'Necaxa'): '2026-11-22 20:00',
    # Liguilla: clave (local, visita, jornada) porque el cruce ya existe en
    # la fase regular. Horas tal cual el calendario de Sofascore de fer.
    ('Toluca', 'Atlas', 18): '2026-11-25 19:00',
    ('Monterrey', 'America', 18): '2026-11-25 21:00',
    ('Pachuca', 'Guadalajara', 18): '2026-11-26 19:00',
    ('Leon', 'Cruz Azul', 18): '2026-11-26 21:10',
    ('Atlas', 'Toluca', 19): '2026-11-28 19:00',
    ('America', 'Monterrey', 19): '2026-11-28 21:10',
    ('Guadalajara', 'Pachuca', 19): '2026-11-29 19:07',
    ('Cruz Azul', 'Leon', 19): '2026-11-29 21:00',
    ('Toluca', 'Cruz Azul', 20): '2026-12-02 20:00',
    ('Monterrey', 'Guadalajara', 20): '2026-12-03 21:00',
    ('Cruz Azul', 'Toluca', 21): '2026-12-05 21:00',
    ('Guadalajara', 'Monterrey', 21): '2026-12-06 20:07',
    ('Cruz Azul', 'Guadalajara', 22): '2026-12-10 20:00',
    ('Guadalajara', 'Cruz Azul', 23): '2026-12-13 20:07',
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
ELO = {
    "Pumas UNAM":         1673,
    "Guadalajara":        1670,
    "Cruz Azul":          1631,
    "Toluca":             1598,
    "Pachuca":            1590,
    "Tigres":             1542,
    "America":            1521,
    "Atlas":              1516,
    "Tijuana":            1498,
    "Leon":               1452,
    "Queretaro":          1450,
    "Monterrey":          1436,
    "Atlante":            1435,  # recién ascendido, plantel Miguel Herrera — sin tabla real
    "FC Juarez":          1434,
    "Atletico San Luis":  1433,
    "Necaxa":             1424,
    "Puebla":             1353,
    "Santos Laguna":      1328,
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
TARJETAS_EQUIPO_LIGAMX = {
    # equipo: (amarillas_totales, rojas_totales, partidos_jugados)
    "Santos Laguna":      (50, 5, 17),
    "Pumas UNAM":         (50, 4, 17),
    "Cruz Azul":          (49, 1, 17),
    "Guadalajara":        (49, 0, 17),
    "Tigres":             (44, 5, 17),
    "Pachuca":            (43, 7, 17),
    "Toluca":             (42, 5, 17),
    "Atlas":              (42, 4, 17),
    "Tijuana":            (42, 2, 17),
    "Queretaro":          (40, 3, 17),
    "Necaxa":             (36, 7, 17),
    "Leon":               (36, 2, 17),
    "Puebla":             (35, 6, 17),
    "FC Juarez":          (34, 3, 17),
    "Atletico San Luis":  (33, 3, 17),
    "America":            (27, 2, 17),
    "Monterrey":          (26, 1, 17),
    "Atlante":            (35, 1, 17),  # ⚠️ heredado de Mazatlán, verificar con datos reales
}

DATOS_REALES_LIGAMX = {
    # Jornada 1 — 16-18 julio 2026
    "Necaxa_Atlante":             {"am": 0,  "co": 16, "ro": 0, "am_l": 0, "am_v": 0, "ro_l": 0, "ro_v": 0},   # 0 NEC + 0 ATL | 11 NEC + 5 ATL
    "Tijuana_Tigres":             {"am": 6,  "co": 5, "ro": 1, "am_l": 2, "am_v": 4, "ro_l": 0, "ro_v": 1},    # 2 TIJ + 4 TIG | 1 TIJ + 4 TIG | rojas: Sofascore J1
    "Atletico San Luis_Cruz Azul":{"am": 3,  "co": 8, "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},    # 2 ASL + 1 CAZ | 4 ASL + 4 CAZ
    "Leon_Atlas":                 {"am": 4,  "co": 8, "ro": 1, "am_l": 2, "am_v": 2, "ro_l": 1, "ro_v": 0},    # 2 LEO + 2 ATA | 6 LEO + 2 ATA | rojas: Sofascore J1
    "FC Juarez_Puebla":           {"am": 2,  "co": 12, "ro": 1, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 1},   # 1 JUA + 1 PUE | 5 JUA + 7 PUE | rojas: Sofascore J1
    "Pumas UNAM_Pachuca":         {"am": 1,  "co": 13, "ro": 0, "am_l": 1, "am_v": 0, "ro_l": 0, "ro_v": 0},   # 1 PUM + 0 PAC | 9 PUM + 4 PAC
    "Monterrey_Santos Laguna":    {"am": 0,  "co": 10, "ro": 0, "am_l": 0, "am_v": 0, "ro_l": 0, "ro_v": 0},   # 0 MTY + 0 SAN | 5 MTY + 5 SAN
    "Guadalajara_Toluca":         {"am": 4,  "co": 11, "ro": 1, "am_l": 2, "am_v": 2, "ro_l": 1, "ro_v": 0},   # 2 GDL + 2 TOL | 9 GDL + 2 TOL | rojas: Sofascore J1
    "Queretaro_America":          {"am": 10, "co": 14, "ro": 1, "am_l": 6, "am_v": 4, "ro_l": 0, "ro_v": 1},   # 6 QRO + 4 AME | 2 QRO + 12 AME | rojas: Sofascore J1

    # Jornada 2 — resultados y estadísticas confirmados
    "Cruz Azul_Puebla":           {"am": 5,  "co": 10, "ro": 0, "am_l": 2, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 2 CAZ + 3 PUE | 7 CAZ + 3 PUE
    "Toluca_Pumas UNAM":          {"am": 2,  "co": 10, "ro": 0, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 1 TOL + 1 PUM | 9 TOL + 1 PUM
    "Atlante_America":            {"am": 4,  "co": 11, "ro": 0, "am_l": 1, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 1 ATL + 3 AME | 2 ATL + 9 AME
    "Tijuana_Leon":                {"am": 2,  "co": 13, "ro": 0, "am_l": 0, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 0 TIJ + 2 LEO | 3 TIJ + 10 LEO
    "Guadalajara_FC Juarez":      {"am": 3,  "co": 12, "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 GDL + 2 JUA | 10 GDL + 2 JUA
    "Santos Laguna_Atlas":        {"am": 3,  "co": 9,  "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 SAN + 1 ATA | 4 SAN + 5 ATA
    "Tigres_Atletico San Luis":   {"am": 3,  "co": 12, "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 TIG + 1 ASL | 9 TIG + 3 ASL
    "Necaxa_Monterrey":           {"am": 4,  "co": 5,  "ro": 1, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 1},  # 2 NEC + 2 MTY | 4 NEC + 1 MTY | 0 NEC + 1 MTY roja
    "Pachuca_Queretaro":          {"am": 5,  "co": 7,  "ro": 0, "am_l": 2, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 2 PAC + 3 QRO | 1 PAC + 6 QRO

    # Jornada 3 — resultados y estadísticas confirmados (fuente: Sofascore)
    "Atletico San Luis_Tijuana":  {"am": 3,  "co": 6,  "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 ASL + 2 TIJ | 5 ASL + 1 TIJ
    "FC Juarez_Pumas UNAM":       {"am": 3,  "co": 2,  "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 JUA + 1 PUM | 2 JUA + 0 PUM
    # Puebla_Guadalajara: córners confirmados (1 PUE + 7 GDL = 8), pero
    # Sofascore no mostró la fila de tarjetas en el resumen que me diste
    # (sí la mostró para los otros 2 partidos) — no metí "am"/"ro" para
    # no inventar el dato; complétalo si lo consigues.
    "Puebla_Guadalajara":         {"am": 0, "co": 8,  "ro": 0, "am_l": 0, "am_v": 0, "ro_l": 0, "ro_v": 0},  # 0 amarillas y 0 rojas (confirmado por fer 2026-11-19) | 1 PUE + 7 GDL

    "Queretaro_Tigres":           {"am": 9,  "co": 17, "ro": 0, "am_l": 6, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 6 QRO + 3 TIG | 6 QRO + 11 TIG
    "Atlas_Monterrey":            {"am": 7,  "co": 8,  "ro": 3, "am_l": 5, "am_v": 2, "ro_l": 2, "ro_v": 1},  # 5 ATA + 2 MTY | 6 ATA + 2 MTY | 2 ATA + 1 MTY rojas (Duk y Valenzuela expulsados x VAR + Salcedo)
    "Leon_Pachuca":               {"am": 11, "co": 10, "ro": 1, "am_l": 4, "am_v": 7, "ro_l": 0, "ro_v": 1},  # 4 LEO + 7 PAC | 4 LEO + 6 PAC | 0 LEO + 1 PAC roja
    "America_Santos Laguna":      {"am": 1,  "co": 15, "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 AME + 1 SAN | 4 AME + 11 SAN
    "Cruz Azul_Atlante":          {"am": 3,  "co": 12, "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 CAZ + 1 ATL | 7 CAZ + 5 ATL
    "Toluca_Necaxa":              {"am": 5,  "co": 8,  "ro": 2, "am_l": 1, "am_v": 4, "ro_l": 0, "ro_v": 2},  # 1 TOL + 4 NEC | 6 TOL + 2 NEC | 0 TOL + 2 NEC rojas

    # Jornada 4 — resultados y estadísticas confirmados (fuente: BSD /
    # Bzzoiro Sports Data, verificado en vivo agosto 2026). Los valores
    # "am"/"ro" de BSD cuentan CADA tarjeta como evento individual —
    # incluye la amarilla previa a una expulsión por doble amarilla o
    # roja directa tras revisión VAR (ver Atlas_Tigres: la roja de J.
    # Purata por "professional foul last man" viene junto con la
    # amarilla que la originó), así que el total puede ser 1 más que el
    # resumen "Yellow cards X/Y" que muestra el box score de Sofascore.
    "Atlante_Toluca":             {"am": 2, "co": 15, "ro": 0, "am_l": 2, "am_v": 0, "ro_l": 0, "ro_v": 0},  # Sofascore: 2 ATL + 0 TOL | 8 ATL + 7 TOL
    "Monterrey_FC Juarez":        {"am": 0, "co": 10, "ro": 0, "am_l": 0, "am_v": 0, "ro_l": 0, "ro_v": 0},
    "Atlas_Tigres":               {"am": 3, "co": 18, "ro": 1, "am_l": 2, "am_v": 1, "ro_l": 1, "ro_v": 0},  # Sofascore: 2 ATL + 1 TIG | 2 ATL + 16 TIG | 1 ATL + 0 TIG roja (BSD daba 4 am, contando la amarilla previa a la roja)
    "Pumas UNAM_Queretaro":       {"am": 4, "co": 7,  "ro": 0, "am_l": 1, "am_v": 3, "ro_l": 0, "ro_v": 0},  # Sofascore: 1 PUM + 3 QRO | 6 PUM + 1 QRO
    "America_Atletico San Luis":  {"am": 4, "co": 15, "ro": 1, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 1},  # Sofascore: 2 AME + 2 ASL | 10 AME + 5 ASL | 0 AME + 1 ASL roja (BSD daba 3 am y 0 rojas)
    "Santos Laguna_Guadalajara":  {"am": 1, "co": 12, "ro": 1, "am_l": 1, "am_v": 0, "ro_l": 1, "ro_v": 0},  # Sofascore: 1 SAN + 0 GDL | 5 SAN + 7 GDL | 1 SAN + 0 GDL roja (BSD daba 0 rojas)
    "Tijuana_Cruz Azul":          {"am": 6, "co": 11, "ro": 0, "am_l": 2, "am_v": 4, "ro_l": 0, "ro_v": 0},  # Sofascore: 2 TIJ + 4 CAZ | 5 TIJ + 6 CAZ
    "Necaxa_Leon":                {"am": 3, "co": 10, "ro": 1, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 1},  # 2 NEC + 1 LEO | 7 NEC + 3 LEO | 0 NEC + 1 LEO roja (Rodrigo Echeverría, León, 61')
    "Pachuca_Puebla":             {"am": 0, "co": 8,  "ro": 0, "am_l": 0, "am_v": 0, "ro_l": 0, "ro_v": 0},  # 0 amarillas y 0 rojas (confirmado por fer 2026-11-19) | 5 PAC + 3 PUE

    # Jornada 5 — resultados y estadísticas confirmados (fuente: Sofascore)
    "Pumas UNAM_Necaxa":          {"am": 4,  "co": 12, "ro": 0, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 2 PUM + 2 NEC | 8 PUM + 4 NEC
    "Leon_Monterrey":             {"am": 4,  "co": 13, "ro": 1, "am_l": 1, "am_v": 3, "ro_l": 0, "ro_v": 1},  # 1 LEO + 3 MTY | 3 LEO + 10 MTY | 0 LEO + 1 MTY roja
    "Tigres_Atlante":             {"am": 2,  "co": 6,  "ro": 1, "am_l": 0, "am_v": 2, "ro_l": 1, "ro_v": 0},  # 0 TIG + 2 ATL | 5 TIG + 1 ATL | 1 TIG + 0 ATL roja
    "FC Juarez_America":          {"am": 6,  "co": 12, "ro": 0, "am_l": 5, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 5 JUA + 1 AME | 5 JUA + 7 AME
    "Queretaro_Toluca":           {"am": 6,  "co": 13, "ro": 1, "am_l": 3, "am_v": 3, "ro_l": 0, "ro_v": 1},  # 3 QRO + 3 TOL | 7 QRO + 6 TOL | 0 QRO + 1 TOL roja
    "Puebla_Santos Laguna":       {"am": 1,  "co": 13, "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 PUE + 1 SAN | 6 PUE + 7 SAN
    "Guadalajara_Tijuana":        {"am": 4,  "co": 8,  "ro": 0, "am_l": 3, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 3 GDL + 1 TIJ | 4 GDL + 4 TIJ
    "Cruz Azul_Atlas":            {"am": 1,  "co": 13, "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 CAZ + 1 ATA | 9 CAZ + 4 ATA
    "Atletico San Luis_Pachuca":  {"am": 2,  "co": 5,  "ro": 1, "am_l": 0, "am_v": 2, "ro_l": 0, "ro_v": 1},  # 0 ASL + 2 PAC | 1 ASL + 4 PAC | 0 ASL + 1 PAC roja

    # Jornada 6 — resultados y estadísticas confirmados (fuente: Sofascore)
    "Atlante_Leon":               {"am": 3,  "co": 6,  "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 ATL + 1 LEO | 3 ATL + 3 LEO
    "Necaxa_Cruz Azul":           {"am": 7,  "co": 14, "ro": 0, "am_l": 5, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 5 NEC + 2 CAZ | 7 NEC + 7 CAZ
    "Tijuana_Pumas UNAM":         {"am": 2,  "co": 9,  "ro": 1, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 1},  # 1 TIJ + 1 PUM | 3 TIJ + 6 PUM | 0 TIJ + 1 PUM roja
    "Atlas_Queretaro":            {"am": 2,  "co": 8,  "ro": 1, "am_l": 0, "am_v": 2, "ro_l": 1, "ro_v": 0},  # 0 ATL + 2 QRO | 6 ATL + 2 QRO | 1 ATL + 0 QRO roja
    "Santos Laguna_Tigres":       {"am": 6,  "co": 15, "ro": 1, "am_l": 4, "am_v": 2, "ro_l": 0, "ro_v": 1},  # 4 SAN + 2 TIG | 12 SAN + 3 TIG | 0 SAN + 1 TIG roja
    "America_Puebla":             {"am": 1,  "co": 11, "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 AME + 1 PUE | 3 AME + 8 PUE
    "Pachuca_Guadalajara":        {"am": 4,  "co": 15, "ro": 0, "am_l": 4, "am_v": 0, "ro_l": 0, "ro_v": 0},  # 4 PAC + 0 GDL | 8 PAC + 7 GDL
    "Toluca_FC Juarez":           {"am": 2,  "co": 8,  "ro": 0, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 1 TOL + 1 JUA | 5 TOL + 3 JUA
    "Monterrey_Atletico San Luis": {"am": 3, "co": 15, "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 MTY + 2 ASL | 14 MTY + 1 ASL

    # Jornada 7 — resultados y estadísticas confirmados (fuente: Sofascore)
    "FC Juarez_Pachuca":          {"am": 10, "co": 4,  "ro": 0, "am_l": 6, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 6 JUA + 4 PAC | 1 JUA + 3 PAC
    "Atletico San Luis_Guadalajara": {"am": 1, "co": 5,  "ro": 0, "am_l": 1, "am_v": 0, "ro_l": 0, "ro_v": 0},  # 1 ASL + 0 GDL | 3 ASL + 2 GDL
    "Atlas_Atlante":              {"am": 5,  "co": 4,  "ro": 0, "am_l": 2, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 2 ATL + 3 ATE | 3 ATL + 1 ATE
    "Tigres_Necaxa":               {"am": 5,  "co": 9,  "ro": 0, "am_l": 3, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 3 TIG + 2 NEC | 6 TIG + 3 NEC
    "Cruz Azul_Santos Laguna":     {"am": 1,  "co": 14, "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 CAZ + 1 SAN | 9 CAZ + 5 SAN
    "America_Tijuana":             {"am": 6,  "co": 11, "ro": 1, "am_l": 2, "am_v": 4, "ro_l": 0, "ro_v": 1},  # 2 AME + 4 TIJ | 9 AME + 2 TIJ | roja: 1 TIJ (Alejandro Gomez, 93') — reprogramado, jugado 28/oct

    # Jornada 8 — resultados y estadísticas confirmados (fuente: Sofascore)
    "Necaxa_Puebla":               {"am": 4,  "co": 13, "ro": 1, "am_l": 1, "am_v": 3, "ro_l": 1, "ro_v": 0},  # 1 NEC + 3 PUE | 8 NEC + 5 PUE | 1 NEC + 0 PUE roja
    "Tijuana_Queretaro":           {"am": 5,  "co": 17, "ro": 0, "am_l": 0, "am_v": 5, "ro_l": 0, "ro_v": 0},  # 0 TIJ + 5 QRO | 13 TIJ + 4 QRO
    "Atlante_Pachuca":             {"am": 6,  "co": 10, "ro": 0, "am_l": 2, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 2 ATL + 4 PAC | 5 ATL + 5 PAC
    "Toluca_Atlas":                {"am": 4,  "co": 13, "ro": 0, "am_l": 1, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 1 TOL + 3 ATL | 6 TOL + 7 ATL
    "Monterrey_Tigres":            {"am": 6,  "co": 6,  "ro": 1, "am_l": 3, "am_v": 3, "ro_l": 0, "ro_v": 1},  # 3 MTY + 3 TIG | 6 MTY + 0 TIG | 0 MTY + 1 TIG roja
    "Cruz Azul_America":           {"am": 7,  "co": 15, "ro": 0, "am_l": 5, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 5 CAZ + 2 AME | 6 CAZ + 9 AME
    "Santos Laguna_FC Juarez":     {"am": 8,  "co": 18, "ro": 0, "am_l": 4, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 4 SAN + 4 JUA | 12 SAN + 6 JUA
    "Guadalajara_Pumas UNAM":      {"am": 3,  "co": 10, "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 GDL + 2 PUM | 6 GDL + 4 PUM
    "Leon_Atletico San Luis":      {"am": 3,  "co": 8,  "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 LEO + 2 ASL | 6 LEO + 2 ASL
    "Puebla_Toluca":               {"am": 1,  "co": 11, "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 PUE + 1 TOL | 6 PUE + 5 TOL
    "Pumas UNAM_Leon":             {"am": 3,  "co": 10, "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 PUM + 1 LEO | 8 PUM + 2 LEO

    # Jornada 9 — resultados y estadísticas confirmados (fuente: Sofascore)
    "Puebla_Atlante":              {"am": 1,  "co": 17, "ro": 0, "am_l": 1, "am_v": 0, "ro_l": 0, "ro_v": 0},  # 1 PUE + 0 ATL | 6 PUE + 11 ATL
    "Atletico San Luis_Necaxa":    {"am": 2,  "co": 7,  "ro": 0, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 1 ASL + 1 NEC | 2 ASL + 5 NEC
    "Atlas_Pumas UNAM":            {"am": 0,  "co": 14, "ro": 1, "am_l": 0, "am_v": 0, "ro_l": 0, "ro_v": 1},  # 0 ATL + 0 PUM | 8 ATL + 6 PUM | 0 ATL + 1 PUM roja
    "Monterrey_Cruz Azul":         {"am": 3,  "co": 10, "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 MTY + 2 CAZ | 6 MTY + 4 CAZ
    "America_Guadalajara":         {"am": 4,  "co": 10, "ro": 0, "am_l": 1, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 1 AME + 3 GDL | 4 AME + 6 GDL
    "Toluca_Santos Laguna":        {"am": 2,  "co": 13, "ro": 1, "am_l": 1, "am_v": 1, "ro_l": 1, "ro_v": 0},  # 1 TOL + 1 SAN | 6 TOL + 7 SAN | 1 TOL + 0 SAN roja
    "Pachuca_Tijuana":             {"am": 4,  "co": 10, "ro": 0, "am_l": 1, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 1 PAC + 3 TIJ | 10 PAC + 0 TIJ
    "Queretaro_Leon":              {"am": 7,  "co": 9,  "ro": 0, "am_l": 4, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 4 QRO + 3 LEO | 8 QRO + 1 LEO
    "FC Juarez_Tigres":            {"am": 2,  "co": 11, "ro": 0, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 1 JUA + 1 TIG | 2 JUA + 9 TIG

    # Jornada 10 — resultados y estadísticas confirmados (fuente: Sofascore)
    "Atlante_Monterrey":           {"am": 4,  "co": 8,  "ro": 0, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 2 ATL + 2 MTY | 2 ATL + 6 MTY
    "Tijuana_Atlas":               {"am": 4,  "co": 16, "ro": 0, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 2 TIJ + 2 ATL | 5 TIJ + 11 ATL
    "Guadalajara_Queretaro":       {"am": 2,  "co": 18, "ro": 1, "am_l": 0, "am_v": 2, "ro_l": 1, "ro_v": 0},  # 0 GDL + 2 QRO | 12 GDL + 6 QRO | 1 GDL + 0 QRO roja
    "Cruz Azul_Toluca":            {"am": 5,  "co": 9,  "ro": 0, "am_l": 4, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 4 CAZ + 1 TOL | 4 CAZ + 5 TOL
    "Santos Laguna_Pachuca":       {"am": 5,  "co": 15, "ro": 0, "am_l": 2, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 2 SAN + 3 PAC | 10 SAN + 5 PAC
    "Tigres_Puebla":               {"am": 1,  "co": 5,  "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 TIG + 1 PUE | 5 TIG + 0 PUE
    "Pumas UNAM_Atletico San Luis": {"am": 3, "co": 13, "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0}, # 1 PUM + 2 ASL | 11 PUM + 2 ASL
    "Leon_FC Juarez":              {"am": 4,  "co": 5,  "ro": 0, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 2 LEO + 2 JUA | 1 LEO + 4 JUA
    "Necaxa_America":              {"am": 5,  "co": 8,  "ro": 0, "am_l": 3, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 3 NEC + 2 AME | 3 NEC + 5 AME
    "Puebla_Leon":                 {"am": 2,  "co": 12, "ro": 1, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 1},  # 1 PUE + 1 LEO | 6 PUE + 6 LEO | roja LEO
    "Tigres_Toluca":               {"am": 5,  "co": 11, "ro": 0, "am_l": 1, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 1 TIG + 4 TOL | 5 TIG + 6 TOL
    "Queretaro_Atlante":           {"am": 4,  "co": 14, "ro": 0, "am_l": 1, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 1 QRO + 3 ATL | 6 QRO + 8 ATL
    "FC Juarez_Tijuana":           {"am": 9,  "co": 15, "ro": 1, "am_l": 5, "am_v": 4, "ro_l": 1, "ro_v": 0},  # 5 JUA + 4 TIJ | 9 JUA + 6 TIJ | roja JUA
    "Atlas_Guadalajara":           {"am": 8,  "co": 14, "ro": 1, "am_l": 3, "am_v": 5, "ro_l": 0, "ro_v": 1},  # 3 ATS + 5 GDL | 7 ATS + 7 GDL | roja GDL
    "America_Monterrey":           {"am": 2,  "co": 11, "ro": 1, "am_l": 1, "am_v": 1, "ro_l": 1, "ro_v": 0},  # 1 AME + 1 MTY | 6 AME + 5 MTY | roja AME
    "Pachuca_Necaxa":              {"am": 8,  "co": 8,  "ro": 0, "am_l": 4, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 4 PAC + 4 NEC | 5 PAC + 3 NEC
    "Atletico San Luis_Santos Laguna": {"am": 1,  "co": 9,  "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 ASL + 1 SAN | 6 ASL + 3 SAN
    "Pumas UNAM_Cruz Azul":        {"am": 3,  "co": 10, "ro": 1, "am_l": 2, "am_v": 1, "ro_l": 1, "ro_v": 0},  # 2 PUM + 1 CAZ | 4 PUM + 6 CAZ | roja PUM
    "Tijuana_Puebla":              {"am": 4,  "co": 15, "ro": 0, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 2 TIJ + 2 PUE | 12 TIJ + 3 PUE
    "Necaxa_Atlas":                {"am": 2,  "co": 16, "ro": 1, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 1},  # 1 NEC + 1 ATS | 10 NEC + 6 ATS | roja ATS
    "Atlante_Pumas UNAM":          {"am": 3,  "co": 10, "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 ATL + 1 PUM | 10 ATL + 0 PUM
    "Cruz Azul_FC Juarez":         {"am": 5,  "co": 10, "ro": 0, "am_l": 1, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 1 CAZ + 4 JUA | 2 CAZ + 8 JUA
    "Santos Laguna_Queretaro":     {"am": 4,  "co": 4,  "ro": 1, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 1},  # 2 SAN + 2 QRO | 3 SAN + 1 QRO | roja QRO
    "Guadalajara_Tigres":          {"am": 2,  "co": 16, "ro": 1, "am_l": 2, "am_v": 0, "ro_l": 0, "ro_v": 1},  # 2 GDL + 0 TIG | 10 GDL + 6 TIG | roja TIG
    "Toluca_Atletico San Luis":    {"am": 0,  "co": 17, "ro": 0, "am_l": 0, "am_v": 0, "ro_l": 0, "ro_v": 0},  # sin tarjetas listadas en Sofascore (por confirmar) | 15 TOL + 2 ASL
    "Leon_America":                {"am": 8,  "co": 9,  "ro": 0, "am_l": 4, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 4 LEO + 4 AME | 7 LEO + 2 AME
    "Monterrey_Pachuca":           {"am": 6,  "co": 11, "ro": 0, "am_l": 3, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 3 MON + 3 PAC | 3 MON + 8 PAC (rojas: no mostradas en Sofascore)
    "Guadalajara_Necaxa":          {"am": 1,  "co": 14, "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 GDL + 1 NEC | 9 GDL + 5 NEC
    "FC Juarez_Atlante":           {"am": 6,  "co": 17, "ro": 0, "am_l": 3, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 3 JUA + 3 ATL | 8 JUA + 9 ATL
    "Atletico San Luis_Queretaro": {"am": 0,  "co": 7,  "ro": 0, "am_l": 0, "am_v": 0, "ro_l": 0, "ro_v": 0},  # 0 amarillas y 0 rojas (confirmado por fer 2026-11-19) | 5 SLP + 2 QRO
    "Tigres_Leon":                 {"am": 1,  "co": 20, "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 TIG + 1 LEO | 16 TIG + 4 LEO (amarillas a DT no cuentan)
    "Pachuca_Cruz Azul":           {"am": 8,  "co": 8,  "ro": 0, "am_l": 5, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 5 PAC + 3 CAZ | 0 PAC + 8 CAZ
    "Puebla_Monterrey":            {"am": 2,  "co": 10, "ro": 0, "am_l": 0, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 0 PUE + 2 MON | 2 PUE + 8 MON
    "Atlas_America":               {"am": 3,  "co": 13, "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 ATS + 1 AME | 9 ATS + 4 AME
    "Toluca_Tijuana":              {"am": 0,  "co": 22, "ro": 0, "am_l": 0, "am_v": 0, "ro_l": 0, "ro_v": 0},  # 0 amarillas y 0 rojas (confirmado por fer 2026-11-19) | 17 TOL + 5 TIJ
    "Santos Laguna_Pumas UNAM":    {"am": 5,  "co": 11, "ro": 1, "am_l": 3, "am_v": 2, "ro_l": 0, "ro_v": 1},  # 3 SAN + 2 PUM | 8 SAN + 3 PUM | roja: 1 PUM
    # Jornada 14 — 23-25 octubre 2026
    "Necaxa_FC Juarez":            {"am": 4,  "co": 12, "ro": 0, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 2 NEC + 2 JUA | 7 NEC + 5 JUA | rojas no mostradas en Sofascore (0 sin confirmar)
    "Atlante_Atletico San Luis":   {"am": 4,  "co": 9,  "ro": 0, "am_l": 3, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 3 ATL + 1 SLP | 7 ATL + 2 SLP | rojas no mostradas en Sofascore (0 sin confirmar)
    "Leon_Toluca":                 {"am": 6,  "co": 9,  "ro": 0, "am_l": 3, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 3 LEO + 3 TOL | 3 LEO + 6 TOL | rojas no mostradas en Sofascore (0 sin confirmar)
    "Monterrey_Guadalajara":       {"am": 2,  "co": 11, "ro": 1, "am_l": 2, "am_v": 0, "ro_l": 1, "ro_v": 0},  # 2 MON + 0 GUA | 8 MON + 3 GUA | roja: 1 MON (Pineda, 90')
    "Pumas UNAM_Tigres":           {"am": 6,  "co": 8,  "ro": 0, "am_l": 3, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 3 PUM + 3 TIG | 6 PUM + 2 TIG | rojas no mostradas en Sofascore (0 sin confirmar)
    "Tijuana_Santos Laguna":       {"am": 6,  "co": 7,  "ro": 0, "am_l": 2, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 2 TIJ + 4 SAN | 3 TIJ + 4 SAN | rojas no mostradas en Sofascore (0 sin confirmar)
    "Atlas_Puebla":                {"am": 3,  "co": 10, "ro": 1, "am_l": 0, "am_v": 3, "ro_l": 0, "ro_v": 1},  # 0 ATS + 3 PUE | 7 ATS + 3 PUE | roja: 1 PUE
    "America_Pachuca":             {"am": 4,  "co": 11, "ro": 0, "am_l": 2, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 2 AME + 2 PAC | 6 AME + 5 PAC | rojas no mostradas en Sofascore (0 sin confirmar)
    "Queretaro_Cruz Azul":         {"am": 2,  "co": 14, "ro": 0, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 1 QRO + 1 CAZ | 8 QRO + 6 CAZ | rojas no mostradas en Sofascore (0 sin confirmar)
    # Jornada 15 — 30 octubre 2026
    "FC Juarez_Queretaro":         {"am": 3,  "co": 12, "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 JUA + 2 QRO | 2 JUA + 10 QRO | rojas no mostradas en Sofascore (0 sin confirmar)
    "Atletico San Luis_Atlas":     {"am": 5,  "co": 11, "ro": 0, "am_l": 1, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 1 SLP + 4 ATS | 7 SLP + 4 ATS | rojas no mostradas en Sofascore (0 sin confirmar)
    # Jornada 15 — 31 octubre-1 noviembre 2026
    "Pachuca_Tigres":              {"am": 3,  "co": 8,  "ro": 1, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 1},  # 2 PAC + 1 TIG | 4 PAC + 4 TIG | roja: 1 TIG
    "Monterrey_Tijuana":           {"am": 5,  "co": 11, "ro": 0, "am_l": 3, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 3 MON + 2 TIJ | 9 MON + 2 TIJ | rojas no mostradas en Sofascore (0 sin confirmar)
    "Guadalajara_Atlante":         {"am": 1,  "co": 10, "ro": 0, "am_l": 0, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 0 GUA + 1 ATL | 6 GUA + 4 ATL | rojas no mostradas en Sofascore (0 sin confirmar)
    "America_Toluca":              {"am": 6,  "co": 11, "ro": 2, "am_l": 3, "am_v": 3, "ro_l": 1, "ro_v": 1},  # 3 AME + 3 TOL | 6 AME + 5 TOL | rojas: 1 AME + 1 TOL
    "Santos Laguna_Necaxa":        {"am": 4,  "co": 18, "ro": 0, "am_l": 1, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 1 SAN + 3 NEC | 12 SAN + 6 NEC | rojas no mostradas en Sofascore (0 sin confirmar)
    "Cruz Azul_Leon":              {"am": 9,  "co": 10, "ro": 0, "am_l": 4, "am_v": 5, "ro_l": 0, "ro_v": 0},  # 4 CAZ + 5 LEO | 4 CAZ + 6 LEO | rojas no mostradas en Sofascore (0 sin confirmar)
    "Puebla_Pumas UNAM":           {"am": 2,  "co": 10, "ro": 0, "am_l": 0, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 0 PUE + 2 PUM | 7 PUE + 3 PUM | rojas no mostradas en Sofascore (0 sin confirmar)
    "Necaxa_Tijuana":              {"am": 3,  "co": 11, "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 NEC + 2 TIJ | 5 NEC + 6 TIJ | rojas no mostradas en Sofascore (0 sin confirmar)
    "Atletico San Luis_FC Juarez": {"am": 5,  "co": 11, "ro": 0, "am_l": 2, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 2 ASL + 3 JUA | 8 ASL + 3 JUA | rojas no mostradas en Sofascore (0 sin confirmar)
    "Atlante_Santos Laguna":       {"am": 2,  "co": 9,  "ro": 2, "am_l": 0, "am_v": 2, "ro_l": 2, "ro_v": 0},  # 0 ATL + 2 SAN | 3 ATL + 6 SAN | rojas: Sofascore marca 2 ATL + 0 SAN; Maya Comunicacion reporta 1 y 1 (Portales ATL, Quiros SAN). Total 2 en ambas
    # J16 sábado/domingo (texto Sofascore pegado por fer 2026-11-19; rojas que no aparecen = 0)
    "Atlas_Pachuca":               {"am": 4,  "co": 12, "ro": 1, "am_l": 3, "am_v": 1, "ro_l": 1, "ro_v": 0},  # 3 ATS + 1 PAC | 7 ATS + 5 PAC | 1 ATS + 0 PAC roja
    "Tigres_Cruz Azul":            {"am": 7,  "co": 14, "ro": 0, "am_l": 3, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 3 TIG + 4 CAZ | 10 TIG + 4 CAZ
    "Toluca_Monterrey":            {"am": 6,  "co": 12, "ro": 1, "am_l": 1, "am_v": 5, "ro_l": 0, "ro_v": 1},  # 1 TOL + 5 MON | 6 TOL + 6 MON | 0 TOL + 1 MON roja
    "Pumas UNAM_America":          {"am": 9,  "co": 6,  "ro": 0, "am_l": 6, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 6 PUM + 3 AME | 4 PUM + 2 AME
    "Queretaro_Puebla":            {"am": 6,  "co": 9,  "ro": 0, "am_l": 3, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 3 QRO + 3 PUE | 9 QRO + 0 PUE
    "Leon_Guadalajara":            {"am": 3,  "co": 8,  "ro": 1, "am_l": 2, "am_v": 1, "ro_l": 1, "ro_v": 0},  # 2 LEO + 1 GDL | 2 LEO + 6 GDL | 1 LEO + 0 GDL roja
    # J7 rezagado (14/11)
    "Queretaro_Monterrey":         {"am": 7,  "co": 10, "ro": 2, "am_l": 4, "am_v": 3, "ro_l": 2, "ro_v": 0},  # 4 QRO + 3 MON | 4 QRO + 6 MON | 2 QRO + 0 MON rojas (QRO terminó con 9; total de rojas QRO en Sofascore = 3, pasado por fer 2026-12-16)
    # J17 (texto Sofascore pegado por fer 2026-11-24; rojas que no aparecen = 0)
    "Puebla_Atletico San Luis":    {"am": 2,  "co": 9,  "ro": 0, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 1 PUE + 1 ASL | 2 PUE + 7 ASL
    "Tijuana_Atlante":             {"am": 7,  "co": 14, "ro": 0, "am_l": 3, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 3 TIJ + 4 ATL | 5 TIJ + 9 ATL
    "FC Juarez_Atlas":             {"am": 3,  "co": 18, "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 JUA + 1 ATS | 9 JUA + 9 ATS
    "Pachuca_Toluca":              {"am": 5,  "co": 7,  "ro": 1, "am_l": 3, "am_v": 2, "ro_l": 0, "ro_v": 1},  # 3 PAC + 2 TOL | 5 PAC + 2 TOL | 0 PAC + 1 TOL roja
    "Queretaro_Necaxa":            {"am": 2,  "co": 11, "ro": 0, "am_l": 2, "am_v": 0, "ro_l": 0, "ro_v": 0},  # 2 QRO + 0 NEC | 5 QRO + 6 NEC
    "Santos Laguna_Leon":          {"am": 2,  "co": 9,  "ro": 1, "am_l": 0, "am_v": 2, "ro_l": 1, "ro_v": 0},  # 0 SAN + 2 LEO | 4 SAN + 5 LEO | 1 SAN + 0 LEO roja
    "Pumas UNAM_Monterrey":        {"am": 4,  "co": 8,  "ro": 2, "am_l": 2, "am_v": 2, "ro_l": 1, "ro_v": 1},  # 2 PUM + 2 MON | 6 PUM + 2 MON | 1 PUM + 1 MON roja
    "Tigres_America":              {"am": 6,  "co": 12, "ro": 0, "am_l": 2, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 2 TIG + 4 AME | 7 TIG + 5 AME
    "Guadalajara_Cruz Azul":       {"am": 5,  "co": 8,  "ro": 0, "am_l": 1, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 1 GDL + 4 CAZ | 3 GDL + 5 CAZ
    # J18 · cuartos ida (texto Sofascore pegado por fer 2026-11-28; rojas que no aparecen = 0)
    "Toluca_Atlas_J18":            {"am": 3,  "co": 12, "ro": 0, "am_l": 2, "am_v": 1, "ro_l": 0, "ro_v": 0},  # 2 TOL + 1 ATS | 7 TOL + 5 ATS
    "Monterrey_America_J18":       {"am": 6,  "co": 15, "ro": 1, "am_l": 0, "am_v": 6, "ro_l": 1, "ro_v": 0},  # 0 MON + 6 AME | 3 MON + 12 AME | 1 MON + 0 AME roja
    "Pachuca_Guadalajara_J18":     {"am": 8,  "co": 7,  "ro": 1, "am_l": 4, "am_v": 4, "ro_l": 1, "ro_v": 0},  # 4 PAC + 4 GDL | 6 PAC + 1 GDL | 1 PAC + 0 GDL roja
    "Leon_Cruz Azul_J18":          {"am": 3,  "co": 9,  "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 LEO + 2 CAZ | 5 LEO + 4 CAZ
    # J19 · cuartos vuelta (texto Sofascore pegado por fer 2026-11-29; rojas que no aparecen = 0)
    "Atlas_Toluca_J19":            {"am": 3,  "co": 20, "ro": 0, "am_l": 1, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 1 ATS + 2 TOL | 10 ATS + 10 TOL
    "America_Monterrey_J19":       {"am": 4,  "co": 11, "ro": 1, "am_l": 2, "am_v": 2, "ro_l": 1, "ro_v": 0},  # 2 AME + 2 MON | 4 AME + 7 MON | 1 AME + 0 MON roja
    "Guadalajara_Pachuca_J19":     {"am": 7,  "co": 9,  "ro": 0, "am_l": 5, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 5 GDL + 2 PAC | 3 GDL + 6 PAC
    "Cruz Azul_Leon_J19":          {"am": 2,  "co": 11, "ro": 1, "am_l": 1, "am_v": 1, "ro_l": 0, "ro_v": 1},  # 1 CAZ + 1 LEO | 8 CAZ + 3 LEO | 0 CAZ + 1 LEO roja
    # J20 · semis ida (texto Sofascore pegado por fer 2026-12-03; rojas que no aparecen = 0)
    "Toluca_Cruz Azul_J20":        {"am": 8,  "co": 4,  "ro": 0, "am_l": 5, "am_v": 3, "ro_l": 0, "ro_v": 0},  # 5 TOL + 3 CAZ | 3 TOL + 1 CAZ
    "Monterrey_Guadalajara_J20":   {"am": 5,  "co": 11, "ro": 0, "am_l": 3, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 3 MON + 2 GDL | 6 MON + 5 GDL
    # J21 · semis vuelta y J22 · final ida (texto Sofascore pegado por fer 2026-12-12; rojas que no aparecen = 0)
    "Cruz Azul_Toluca_J21":        {"am": 5,  "co": 3,  "ro": 0, "am_l": 3, "am_v": 2, "ro_l": 0, "ro_v": 0},  # 3 CAZ + 2 TOL | 1 CAZ + 2 TOL
    "Guadalajara_Monterrey_J21":   {"am": 7,  "co": 9,  "ro": 2, "am_l": 3, "am_v": 4, "ro_l": 0, "ro_v": 2},  # 3 GDL + 4 MON | 7 GDL + 2 MON | 0 GDL + 2 MON rojas
    "Cruz Azul_Guadalajara_J22":   {"am": 6,  "co": 10, "ro": 1, "am_l": 1, "am_v": 5, "ro_l": 0, "ro_v": 1},  # 1 CAZ + 5 GDL | 8 CAZ + 2 GDL | 0 CAZ + 1 GDL roja
    # J23 · final vuelta (datos de fer 2026-12-16, Marca/BeSoccer; totales del partido incluyendo tiempo extra)
    "Guadalajara_Cruz Azul_J23":   {"am": 6,  "co": 15, "ro": 0, "am_l": 2, "am_v": 4, "ro_l": 0, "ro_v": 0},  # 2 GDL + 4 CAZ | 11 GDL + 4 CAZ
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
    # Apertura 2026: GDL 1-0 CAZ a 90' (global 2-2); prórroga 1-1 (global 3-3);
    # penales 4-5, Cruz Azul campeón (datos de fer, 2026-12-16).
    ('Guadalajara', 'Cruz Azul', 23): {"tiempo_extra": (1, 1), "penales": (4, 5)},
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
