# Simulación de pérdida del directorio original. Solo usa los tmpfs del contenedor.
set -eu
umask 077
export PGHOST=/tmp PGDATABASE=postgres
raiz=/var/lib/postgresql/data
export PGDATA="$raiz/primario"
initdb --auth-host=reject --auth-local=trust --no-locale -E UTF8 >/dev/null
iniciar() {
    pg_ctl -o "-c listen_addresses='' -c unix_socket_directories=/tmp -c statement_timeout=10000" -l /tmp/registro -w start >/dev/null
}
sql() { psql -XqtA -v ON_ERROR_STOP=1 "$@"; }
iniciar
trap 'pg_ctl -m fast -w stop >/dev/null' EXIT
sql <<'SQL'
CREATE ROLE consulta LOGIN;
CREATE TABLE eventos(id integer PRIMARY KEY, valor integer NOT NULL);
INSERT INTO eventos SELECT i, i*3 FROM generate_series(1,100) i;
GRANT SELECT ON eventos TO consulta;
SQL
antes=$(sql -U consulta -c 'SELECT md5(string_agg(id::text||chr(58)||valor::text,chr(44) ORDER BY id)) FROM eventos')
test -n "$antes"
pg_basebackup -D "$raiz/copia" -X stream --checkpoint=fast --manifest-checksums=SHA256
pg_verifybackup "$raiz/copia" >/dev/null
sql -c 'INSERT INTO eventos VALUES (101,303)'
test "$(sql -U consulta -c 'SELECT count(*) FROM eventos')" = 101
pg_ctl -m fast -w stop >/dev/null
trap - EXIT
export PGDATA="$raiz/copia"
cp "$PGDATA/PG_VERSION" /tmp/original
printf 'x' >> "$PGDATA/PG_VERSION"
if pg_verifybackup "$PGDATA" >/dev/null 2>&1; then exit 1; fi
cp /tmp/original "$PGDATA/PG_VERSION"
pg_verifybackup "$PGDATA" >/dev/null
iniciar
trap 'pg_ctl -m fast -w stop >/dev/null' EXIT
test "$(sql -c 'show data_directory')" = "$PGDATA"
test "$(sql -U consulta -c 'SELECT count(*) FROM eventos')" = 100
test "$(sql -U consulta -c 'SELECT count(*) FROM eventos WHERE id=101')" = 0
test "$(sql -U consulta -c 'SELECT md5(string_agg(id::text||chr(58)||valor::text,chr(44) ORDER BY id)) FROM eventos')" = "$antes"
if sql -U consulta -v VERBOSITY=sqlstate -c 'DELETE FROM eventos WHERE false' 2>/tmp/denegado; then exit 1; fi
grep -q '42501' /tmp/denegado
printf '%s\n' '{"copia_fisica":true,"manifiesto":true,"arranque_alterno":true,"integridad_filas":true,"limite_recuperado":true,"rol_recuperado":true}'
