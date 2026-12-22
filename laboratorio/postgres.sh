set -eu
umask 077
export PGHOST=/tmp PGDATA=/var/lib/postgresql/data PGDATABASE=postgres
initdb -A reject --auth-local=trust --no-locale -E UTF8 >/dev/null
pg_ctl -o "-c listen_addresses='' -c unix_socket_directories=/tmp -c statement_timeout=5000" -l /tmp/registro -w start >/dev/null
trap 'pg_ctl -m fast -w stop >/dev/null' EXIT
sql() { psql -XqtA -v ON_ERROR_STOP=1 "$@"; }
sql <<'SQL'
CREATE ROLE sede_a LOGIN;
CREATE ROLE sede_b LOGIN;
CREATE ROLE observador LOGIN;
CREATE TABLE movimientos (sede name NOT NULL, importe integer NOT NULL);
INSERT INTO movimientos VALUES ('sede_a',100), ('sede_b',250);
ALTER TABLE movimientos ENABLE ROW LEVEL SECURITY;
ALTER TABLE movimientos FORCE ROW LEVEL SECURITY;
CREATE POLICY por_sede ON movimientos USING (sede=current_user) WITH CHECK (sede=current_user);
GRANT SELECT,INSERT ON movimientos TO sede_a,sede_b;
GRANT SELECT ON movimientos TO observador;
SQL
verificar() {
  test "$(sql -U sede_a -c 'SELECT sum(importe) FROM movimientos')" = 100
  test "$(sql -U sede_b -c 'SELECT sum(importe) FROM movimientos')" = 250
  test "$(sql -U observador -c 'SELECT count(*) FROM movimientos')" = 0
  test "$(sql -U observador -c 'BEGIN READ ONLY; SELECT count(*) FROM pg_catalog.pg_stat_database WHERE datname=current_database(); COMMIT')" = 1
  if sql -U observador -v VERBOSITY=sqlstate -c "INSERT INTO movimientos VALUES ('observador',5)" 2>/tmp/error; then exit 1; fi
  grep -q 42501 /tmp/error
  if sql -U sede_a -v VERBOSITY=sqlstate -c "INSERT INTO movimientos VALUES ('sede_b',5)" 2>/tmp/error; then exit 1; fi
  grep -q 42501 /tmp/error
}
verificar
huella() { sql -c 'COPY (SELECT * FROM movimientos ORDER BY sede, importe) TO STDOUT' | sha256sum; }
antes=$(huella)
pg_dump -Fc -f /tmp/copia
sha256sum /tmp/copia >/tmp/sello
cp /tmp/copia /tmp/integra
printf 'x' >> /tmp/copia
if sha256sum -c /tmp/sello >/dev/null 2>&1; then exit 1; fi
mv /tmp/integra /tmp/copia
sha256sum -c /tmp/sello >/dev/null
createdb recuperada
export PGDATABASE=recuperada
pg_restore -d recuperada --exit-on-error --single-transaction /tmp/copia
test "$(huella)" = "$antes"
verificar
printf '%s\n' '{"rls":true,"observador":true,"escritura_denegada":true,"copia_alterada_rechazada":true,"restauracion":true,"permisos_restaurados":true}'
