SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS estudiantes (
  cedula          VARCHAR(20)  NOT NULL PRIMARY KEY,
  nombre_completo VARCHAR(120) NOT NULL,
  carrera         VARCHAR(100) NOT NULL,
  correo          VARCHAR(254) NOT NULL UNIQUE,
  creado_en       TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

REVOKE ALL PRIVILEGES ON registro.* FROM 'app'@'%';
GRANT SELECT, INSERT, UPDATE, DELETE ON registro.estudiantes TO 'app'@'%';
