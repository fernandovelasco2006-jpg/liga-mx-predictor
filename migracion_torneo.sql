-- Migración dic/2026: columna `torneo` para separar el Apertura 2026 del
-- Clausura 2027 y de los torneos siguientes.
-- Correr UNA vez en el SQL Editor de Supabase (proyecto Liga MX), ANTES de
-- cambiar TORNEO_ACTUAL en el skeleton. Todo lo guardado hasta hoy es del
-- Apertura 2026 ("A2026").
--
-- Sin esta columna, en enero las filas de la J1 del Clausura se
-- confundirían con las de la J1 del Apertura: el análisis automático daría
-- la jornada por "ya analizada" y una apuesta vieja podría evaluarse con un
-- resultado nuevo. Mientras no se corra, la app guarda sin la columna (igual
-- que con migracion_calibracion.sql), pero esas filas contarían como
-- Apertura 2026.

ALTER TABLE predicciones_ligamx       ADD COLUMN IF NOT EXISTS torneo text;
ALTER TABLE apuestas_historial_ligamx ADD COLUMN IF NOT EXISTS torneo text;
ALTER TABLE parlays_historial_ligamx  ADD COLUMN IF NOT EXISTS torneo text;
ALTER TABLE apuestas_reales_ligamx    ADD COLUMN IF NOT EXISTS torneo text;

UPDATE predicciones_ligamx       SET torneo = 'A2026' WHERE torneo IS NULL;
UPDATE apuestas_historial_ligamx SET torneo = 'A2026' WHERE torneo IS NULL;
UPDATE parlays_historial_ligamx  SET torneo = 'A2026' WHERE torneo IS NULL;
UPDATE apuestas_reales_ligamx    SET torneo = 'A2026' WHERE torneo IS NULL;

CREATE INDEX IF NOT EXISTS predicciones_ligamx_torneo_jornada
    ON predicciones_ligamx (torneo, jornada);
CREATE INDEX IF NOT EXISTS apuestas_historial_ligamx_torneo_jornada
    ON apuestas_historial_ligamx (torneo, jornada);
