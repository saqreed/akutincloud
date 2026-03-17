CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    topic VARCHAR(255),
    partition INTEGER,
    message_key VARCHAR(255),
    message_value TEXT,
    received_at TIMESTAMP DEFAULT NOW()
);
