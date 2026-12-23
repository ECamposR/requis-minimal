# Despliegue conjunto: UX-LIQ-02 + FIX-STATIC-01

Estado: **preparado, no ejecutado**. Requiere autorizacion explicita antes de tocar produccion.

## Alcance
- `UX-LIQ-02`: encabezado persistente en `/liquidar`.
- `FIX-STATIC-01`: versionado automatico de CSS/JS/logo (ADR-013).
- `FIX-LIQ-01` (REQ-1844): **tambien entra**, porque ya esta en `main` y sigue registrado como pendiente de despliegue. Cambia la operacion: Bodega debe elegir RETORNABLE o CONSUMIBLE en cada articulo sin clasificacion automatica. Conviene avisar a Bodega.
- Desde `cdab059` no hay cambios en modelos, migraciones, dependencias, Docker ni Caddy. Si produccion esta en un commit anterior a `cdab059`, detenerse y revisar lo adicional.

## Compatibilidad revisada
| Punto | Resultado |
|---|---|
| Caddy | Sin cambios. Conserva `?v=...`, no tiene cache propia y no requiere reinicio. |
| Docker | Sin cambios. Los hashes se calculan al arrancar y son iguales tras reiniciar. |
| Base de datos | Mismo esquema antes, despues y tras el rollback. |

Ensayado el 2026-12-23 en contenedores locales (Podman) con el `Dockerfile` y `Caddyfile` del repo y una base sintetica: `cdab059` -> nueva version -> rollback. No se ensayo `docker compose` ni el servidor real.

Riesgos existentes, no causados por este cambio:
- **No hay `.dockerignore`**: `COPY . .` incluye en la imagen `.env`, `data/` (base productiva) y `backups/` si estan en la carpeta. No publicar ni compartir la imagen. Tarea `SEC-DOCKER-01`.
- El compose de Caddy publica `8081`; README y ADR-004 indican `80`. Confirmar el puerto real.

## 1. Comprobaciones previas (no modifican nada)
Ejecutar todo en el servidor, desde la raiz del repo y en la misma sesion de terminal.
```bash
git status --short                 # sin cambios locales en archivos rastreados
git rev-parse HEAD                 # commit actual
git merge-base --is-ancestor cdab059 HEAD && echo "base esperada" || echo "DETENERSE Y REVISAR"
docker ps --filter name=requisiciones --filter name=caddy
docker port caddy                  # puerto publicado
docker inspect -f '{{range .Mounts}}{{.Source}} -> {{.Destination}}{{"\n"}}{{end}}' requisiciones   # debe incluir /app/data
docker compose exec requisiciones python -c "from app.database import DATABASE_URL; print(DATABASE_URL)"   # sqlite:////app/data/requisiciones.db
df -h .
```
No continuar si `/app/data` no esta montado: la base se perderia al recrear el contenedor.

## 2. Respaldo y punto de retorno
Elegir un momento sin liquidaciones en curso. Guardar el respaldo **fuera del repo**: contiene `.env` y la base.
```bash
export PREV_COMMIT=$(git rev-parse HEAD)
export APP_IMAGE=$(docker inspect -f '{{.Config.Image}}' requisiciones)
export ROLLBACK_IMAGE=requisiciones-rollback:$(date +%Y%m%d)
docker tag "$(docker inspect -f '{{.Image}}' requisiciones)" "$ROLLBACK_IMAGE"
echo "$PREV_COMMIT | $APP_IMAGE | $ROLLBACK_IMAGE"      # anotar estos tres valores

umask 077
OUTPUT_DIR=/srv/backups/requisiciones ./scripts/backup_docker_prod.sh
tar -tzf "$(ls -t /srv/backups/requisiciones/*.tar.gz | head -1)" | grep requisiciones.db
```
No continuar sin la imagen etiquetada y la base dentro del respaldo.

## 3. Despliegue
```bash
git fetch origin
git switch main
git merge --ff-only origin/main
git log --oneline -1               # debe ser el commit autorizado

docker compose build               # la app sigue activa
docker compose up -d               # corte breve al recrear el contenedor
```
No ejecutar `init_db.py`. No reiniciar Caddy.

## 4. Comprobaciones posteriores
Ajustar `PUERTO` segun la seccion 1.
```bash
PUERTO=8081
curl -fsS http://localhost:$PUERTO/health
curl -s http://localhost:$PUERTO/login | grep -oE '/static/[^"]+'      # 6 enlaces, todos con ?v=
U=$(curl -s http://localhost:$PUERTO/login | grep -oE '/static/theme.css[^"]+')
echo "$U"; curl -s "http://localhost:$PUERTO$U" | sha256sum | cut -c1-12   # igual al valor de ?v=
docker compose exec requisiciones python -c "import sqlite3; print(sqlite3.connect('/app/data/requisiciones.db').execute('pragma integrity_check').fetchone())"
docker compose logs --since 10m requisiciones | grep -iE 'traceback|error|static_asset_unavailable'   # sin resultados
```
En el navegador, desde un equipo de usuario y con recarga normal:
1. Iniciar sesion y abrir Bodega, Todas las Requisiciones y Monitor; los totales deben ser los habituales.
2. Abrir el detalle de una requisicion (confirma `app.js`).
3. Abrir `/liquidar` en una requisicion con muchos articulos y desplazarse. **No enviar** el formulario solo para probar.
4. Acompanar la primera liquidacion real de Bodega.

`/health` no comprueba la base: no basta por si solo.

## 5. Rollback
Aplicarlo si la app no arranca, falla el inicio de sesion, se cargan mal los estilos o scripts, o no se puede liquidar.
```bash
docker tag "$ROLLBACK_IMAGE" "$APP_IMAGE"
docker compose up -d --no-build --force-recreate requisiciones
curl -fsS http://localhost:$PUERTO/health
git switch --detach "$PREV_COMMIT"      # alinea el codigo del host con la imagen
```
- **No restaurar la base**: el esquema no cambia y se perderia lo registrado desde el respaldo. Restaurarla solo ante dano comprobado de datos, con autorizacion.
- La version anterior no usa `?v=`; si un equipo muestra estilos mezclados, recargar con `Ctrl+F5`.
- Para volver a la linea normal: `git switch main`.

Conservar la imagen de retorno hasta confirmar varios dias de operacion estable y luego borrarla con `docker rmi "$ROLLBACK_IMAGE"`.
