CREATE TABLE IF NOT EXISTS files (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_size BIGINT,
    file_type VARCHAR(100),
    upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    description TEXT
);

CREATE INDEX idx_filename ON files(filename);

-- Registro de ejemplo
INSERT INTO files (filename, original_filename, file_size, file_type, description)
VALUES ('example.pdf', 'documento_guia.pdf', 1024, 'application/pdf', 'Archivo de prueba inicial');

