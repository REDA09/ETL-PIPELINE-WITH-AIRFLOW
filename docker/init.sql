-- docker/init.sql

-- Création de la table weather_data
CREATE TABLE IF NOT EXISTS weather_data (
    id SERIAL PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    lat NUMERIC(8,5),
    lon NUMERIC(8,5),
    date DATE NOT NULL,
    t_max NUMERIC(5,2),
    t_min NUMERIC(5,2),
    precipitation NUMERIC(6,2),
    windspeed NUMERIC(5,2),
    t_mean NUMERIC(5,2),   -- Ajout pour correspondre au fichier transformé
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
