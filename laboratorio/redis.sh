# Instancia sintética sin puerto TCP. ACL y persistencia solo en memoria temporal.
set -eu
umask 077
cd /data
cat > /tmp/permisos.acl <<'ACL'
user default on nopass ~* +@all
user consulta on nopass ~norte:* -@all +get +ping
ACL
cliente() { redis-cli -s /tmp/lab.sock --raw "$@"; }
iniciar() {
    redis-server --port 0 --unixsocket /tmp/lab.sock --unixsocketperm 700 \
        --dir /data --save '' --appendonly yes --appendfsync always --aclfile /tmp/permisos.acl \
        > /tmp/registro 2>&1 &
    proceso=$!
    intentos=0
    until test "$(cliente PING 2>/dev/null)" = PONG; do
        intentos=$((intentos+1))
        test "$intentos" -lt 50
        sleep 0.1
    done
}
detener() {
    cliente SHUTDOWN NOSAVE >/dev/null
    wait "$proceso"
}
comprobar() {
    # AUTH afecta solo al socket actual. La cuenta ficticia no contiene secretos.
    r=$(cliente <<'REDIS'
AUTH consulta sintetica
GET norte:uno
GET sur:uno
SET norte:uno 99
REDIS
)
    test "$(printf '%s\n' "$r" | sed -n '1p')" = OK
    test "$(printf '%s\n' "$r" | sed -n '2p')" = 21
    test "$(printf '%s\n' "$r" | grep -c '^NOPERM')" = 2
    test "$(cliente GET norte:uno)" = 21
    test "$(cliente GET sur:uno)" = 12
}
iniciar
test "$(cliente SET norte:uno 21 NX)" = OK
test "$(cliente SET sur:uno 12 NX)" = OK
test -z "$(cliente SET norte:uno 56 NX)"
comprobar
test "$(cliente SET norte:efimero 1 PX 250)" = OK
sleep 0.4
test "$(cliente EXISTS norte:efimero)" = 0
detener
iniciar
comprobar
test "$(cliente EXISTS norte:efimero)" = 0
test "$(cliente DBSIZE)" = 2
detener
printf '%s\n' '{"alcance_redis":true,"escritura_redis":true,"unicidad":true,"caducidad":true,"reinicio_aof":true,"acl_reinicio":true}'
