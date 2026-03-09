-- Create exch_rate table in darfa database
-- In pgAdmin: connect to darfa, then run this script
-- In psql: \c darfa then \i schema.sql

CREATE TABLE IF NOT EXISTS exch_rate (
    id   SERIAL PRIMARY KEY,
    rate NUMERIC(12, 8) NOT NULL,
    date DATE NOT NULL UNIQUE
);
