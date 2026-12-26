#!/bin/sh
# Isolated demo: no change to machine trust, firewall or router settings.
set -eu
cd "$(dirname "$0")/.."
export ARENA_IP="${1:?Pass a private IPv4 address}"
python3 - "$ARENA_IP" <<'PY'
import ipaddress, sys
address = ipaddress.IPv4Address(sys.argv[1])
if not any(address in ipaddress.ip_network(n) for n in
           ("10.0.0.0/8","172.16.0.0/12","192.168.0.0/16","127.0.0.1/32")):
    sys.exit("Only a private IPv4 address or the loopback test address is allowed.")
PY
umask 077
export ARENA_TLS="$HOME/.pixel-arena/tls-$ARENA_IP"
mkdir -p "$ARENA_TLS"
chmod 700 "$ARENA_TLS"
compose_wifi() {
  docker compose -p pixel-arena-wifi -f compose.yaml -f compose.wifi.yaml "$@"
}
case "${2:-up}" in
  down) compose_wifi down; exit ;;
  up) ;;
  *) echo "Expected up or down" >&2; exit 2 ;;
esac
(
  cd "$ARENA_TLS"
  if ! test -s server.key || ! openssl verify -x509_strict -CAfile ca.pem -verify_ip "$ARENA_IP" server.pem >/dev/null 2>&1; then
    # Discard the temporary signing key; never mount it or install trust.
    trap 'rm -f signer.key server.csr extensions' EXIT
    openssl req -new -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
      -keyout signer.key -out ca.pem -days 7 -subj "/CN=Pixel Arena demo $ARENA_IP" \
      -addext subjectKeyIdentifier=hash -addext basicConstraints=critical,CA:TRUE,pathlen:0 -addext keyUsage=critical,keyCertSign
    rm -f server.key
    openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
      -keyout server.key -out server.csr -subj "/CN=$ARENA_IP"
    printf 'subjectAltName=IP:%s\nextendedKeyUsage=serverAuth\nbasicConstraints=critical,CA:FALSE\nsubjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid:always\nkeyUsage=critical,digitalSignature\n' "$ARENA_IP" > extensions
    openssl x509 -req -in server.csr -CA ca.pem -CAkey signer.key -set_serial 1 \
      -days 7 -extfile extensions -out server.pem
  fi
  openssl x509 -in ca.pem -noout -fingerprint -sha256
)
# Non-root nginx reads individual files inside the owner-only parent directory.
sed '/listen 8080;/a\
        listen 8443 ssl;\
        ssl_certificate /etc/nginx/server.pem;\
        ssl_certificate_key /etc/nginx/server.key;\
        ssl_protocols TLSv1.2 TLSv1.3;
' frontend/nginx.conf > "$ARENA_TLS/nginx.conf"
chmod 644 "$ARENA_TLS/server.key" "$ARENA_TLS/server.pem"
chmod 644 "$ARENA_TLS/nginx.conf"
compose_wifi up -d --build --force-recreate --wait
curl -fsS --cacert "$ARENA_TLS/ca.pem" "https://$ARENA_IP:8443/api/health"
printf '\nTrusted devices only: https://%s:8443/\nPublic CA certificate: %s/ca.pem\n' "$ARENA_IP" "$ARENA_TLS"
