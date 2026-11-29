# Registro de estudiantes - Equipo 1

Aplicación web (Python/Flask) con MariaDB en dos contenedores Docker.
Permite registrar, consultar, editar y eliminar estudiantes.

## Requisitos
- Ubuntu Server 24.04 LTS
- Docker Engine y Docker Compose (repositorio oficial)

## Estructura
- `app/`: código de la web
- `db/init.sql`: tabla y permisos
- `Dockerfile`: imagen de la web
- `compose.yaml`: servicios, red y volumen
- `.env.example`: plantilla de variables

## 1. Configurar
Entrar a la carpeta del proyecto y crear el archivo de variables:

```bash
cp .env.example .env
nano .env
chmod 600 .env
```

Cambiar `DB_PASSWORD` y `DB_ROOT_PASSWORD`.
No cambiar `DB_NAME` ni `DB_USER`, porque `db/init.sql` usa esos nombres.

## 2. Construir
```bash
docker compose build
docker images
```

## 3. Iniciar
```bash
docker compose up -d
```

## 4. Verificar
```bash
docker compose ps
docker compose logs
docker network ls
docker volume ls
hostname -I
```
Abrir en el navegador: `http://IP-DE-LA-VM:8080`

## 5. Detener
```bash
docker compose down
```
Los datos se conservan en el volumen `db_data`.
**No usar `docker compose down -v`: borra los datos.**

## Probar la persistencia
Registrar un estudiante, ejecutar `docker compose down`,
luego `docker compose up -d` y recargar la página.

## Diagnóstico
```bash
docker compose ps -a
docker compose logs web db
sudo ss -tulpn | grep 8080
```
Si la base está detenida: `docker compose start db`

## Seguridad
- Las claves están en `.env`, que no se sube al repositorio.
- El puerto 3306 no se publica.
- La web corre con un usuario sin privilegios.
- El usuario de la base solo accede a los datos de la tabla de estudiantes.
- La página no tiene inicio de sesión: es solo para laboratorio.
