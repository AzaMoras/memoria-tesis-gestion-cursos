#!/usr/bin/env bash
# Extrae el esquema de una revisión del sistema en una MariaDB 11.8.9 desechable.
# No publica puertos ni usa volúmenes, y solo lee el repositorio del sistema.
# Uso: bash herramientas/extraer_esquema.sh REPO_SISTEMA REVISION IMAGEN_APP CARPETA_SALIDA
# IMAGEN_APP solo aporta PHP y las dependencias; app/ y database/ salen de REVISION.
set -euo pipefail
export MSYS_NO_PATHCONV=1
REPO="$1"; REV="$(git -C "$1" rev-parse "$2^{commit}")"; IMAGEN="$3"
mkdir -p "$4"; SALIDA="$(cd "$4" && pwd)"
ID="esquema-doc-$$"; CLAVE="$(head -c 16 /dev/urandom | od -An -tx1 | tr -d ' \n')"
TMP="$(mktemp -d)"
limpiar() {
  docker rm -f "$ID-app" "$ID-db" >/dev/null 2>&1 || true
  docker network rm "$ID" >/dev/null 2>&1 || true
  rm -rf "$TMP"
}
trap limpiar EXIT

docker network create --internal "$ID" >/dev/null
docker run -d --name "$ID-db" --network "$ID" --tmpfs /var/lib/mysql \
  -e MARIADB_ROOT_PASSWORD="$CLAVE" -e MARIADB_DATABASE=doc mariadb:11.8.9-noble >/dev/null
sql() { docker exec "$ID-db" mariadb -uroot -p"$CLAVE" -h127.0.0.1 -N -B information_schema -e "$1" | tr -d '\r'; }
for _ in $(seq 60); do sql 'SELECT 1' >/dev/null 2>&1 && break; sleep 1; done

git -C "$REPO" archive "$REV" app database > "$TMP/fuentes.tar"
docker create --name "$ID-app" --network "$ID" --user 0 --entrypoint sh \
  -e APP_ENV=testing -e APP_KEY="base64:$(head -c 32 /dev/urandom | base64)" \
  -e DB_CONNECTION=mariadb -e DB_HOST="$ID-db" -e DB_PORT=3306 -e DB_DATABASE=doc \
  -e DB_USERNAME=root -e DB_PASSWORD="$CLAVE" -e CACHE_STORE=array -e SESSION_DRIVER=array \
  -e QUEUE_CONNECTION=sync "$IMAGEN" -c \
  'set -e; rm -rf database/migrations; tar -xf /tmp/fuentes.tar; rm -f bootstrap/cache/config.php; php artisan migrate --force --no-ansi' >/dev/null
docker cp - "$ID-app:/tmp" < <(tar -C "$TMP" -c fuentes.tar) >/dev/null
docker start "$ID-app" >/dev/null
ESTADO="$(docker wait "$ID-app" | tr -d '\r')"
docker logs "$ID-app" 2>&1 | tr -d '\r' > "$SALIDA/migraciones.log"
[ "$ESTADO" = 0 ] || { tail -20 "$SALIDA/migraciones.log" >&2; exit 1; }

sql "SELECT c.TABLE_NAME,c.ORDINAL_POSITION,c.COLUMN_NAME,c.COLUMN_TYPE,c.IS_NULLABLE,c.COLUMN_KEY
     FROM COLUMNS c JOIN TABLES t USING(TABLE_SCHEMA,TABLE_NAME)
     WHERE c.TABLE_SCHEMA='doc' ORDER BY 1,2" > "$SALIDA/columnas.tsv"
sql "SELECT TABLE_NAME,INDEX_NAME,NON_UNIQUE,GROUP_CONCAT(COLUMN_NAME ORDER BY SEQ_IN_INDEX)
     FROM STATISTICS WHERE TABLE_SCHEMA='doc' GROUP BY 1,2,3 ORDER BY 1,2" > "$SALIDA/indices.tsv"
sql "SELECT k.TABLE_NAME,k.CONSTRAINT_NAME,GROUP_CONCAT(k.COLUMN_NAME ORDER BY k.ORDINAL_POSITION),
            k.REFERENCED_TABLE_NAME,GROUP_CONCAT(k.REFERENCED_COLUMN_NAME ORDER BY k.ORDINAL_POSITION),r.DELETE_RULE
     FROM KEY_COLUMN_USAGE k JOIN REFERENTIAL_CONSTRAINTS r
       ON r.CONSTRAINT_SCHEMA=k.CONSTRAINT_SCHEMA AND r.CONSTRAINT_NAME=k.CONSTRAINT_NAME AND r.TABLE_NAME=k.TABLE_NAME
     WHERE k.TABLE_SCHEMA='doc' AND k.REFERENCED_TABLE_NAME IS NOT NULL
     GROUP BY 1,2,4,6 ORDER BY 1,2" > "$SALIDA/claves-foraneas.tsv"
sql "SELECT TRIGGER_NAME,EVENT_OBJECT_TABLE,ACTION_TIMING,EVENT_MANIPULATION
     FROM TRIGGERS WHERE TRIGGER_SCHEMA='doc' ORDER BY 2,1" > "$SALIDA/disparadores.tsv"

{
  echo "Revisión: $REV"
  echo "Fecha: $(date -Iseconds)"
  echo "Motor: $(sql 'SELECT VERSION()') (contenedor efímero, sin puertos públicos)"
  echo "Migraciones registradas: $(sql 'SELECT COUNT(*) FROM doc.migrations')"
  echo "Tablas totales: $(cut -f1 "$SALIDA/columnas.tsv" | sort -u | wc -l)"
  echo "Columnas: $(wc -l < "$SALIDA/columnas.tsv")"
  echo "Claves foráneas: $(wc -l < "$SALIDA/claves-foraneas.tsv")"
  cut -f6 "$SALIDA/claves-foraneas.tsv" | sort | uniq -c | awk '{n=$1; $1=""; print "  ON DELETE" $0 ": " n}'
  echo "Disparadores: $(wc -l < "$SALIDA/disparadores.tsv")"
} | tee "$SALIDA/resumen.txt"
