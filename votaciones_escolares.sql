CREATE DATABASE IF NOT EXISTS votaciones_escolares;
USE votaciones_escolares;

-- Tabla partidos
CREATE TABLE partidos (
    id INT(11) NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Tabla candidatos
CREATE TABLE candidatos (
    id INT(11) NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT DEFAULT NULL,
    foto VARCHAR(255) DEFAULT NULL,
    partido_id INT(11) NOT NULL,
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),
    KEY partido_id (partido_id),

    CONSTRAINT candidatos_ibfk_1
        FOREIGN KEY (partido_id)
        REFERENCES partidos(id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
