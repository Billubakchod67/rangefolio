#!/bin/sh
# Run on the maintained Linux host with the full sha of a reviewed release.
set -eu
[ "$(id -u)" -ne 0 ] || { echo "Use the unprivileged deploy account" >&2; exit 1; }
if [ -r /etc/rangefolio-release.env ]; then set -a; . /etc/rangefolio-release.env; set +a; fi
: "${REPO_URL:?Set approved repository HTTPS URL}"
: "${SITE_ORIGIN:?Set public HTTPS origin}"
revision=${1:?Provide reviewed commit SHA}
case "$revision" in *[!0-9a-f]*|'') exit 2;; esac
[ "${#revision}" -eq 40 ]
base=/srv/rangefolio
mkdir -p "$base/releases"
exec 9>"$base/deploy.lock"
flock -n 9
dest=$(mktemp -d "$base/releases/build.XXXXXXXX")
chmod 755 "$dest"
git clone --quiet "$REPO_URL" "$dest"
cd "$dest"
git checkout --quiet --detach "$revision"
python3 build.py
python3 verify.py
python3 test_service.py
old=$(readlink "$base/current" || true)
ln -s "$dest" "$base/next"
mv -Tf "$base/next" "$base/current"
sudo -n /usr/bin/systemctl restart rangefolio.service
if ! curl -fsS --retry 4 --retry-connrefused http://127.0.0.1:8766/api/reviews >/dev/null; then
  if [ -n "$old" ]; then ln -s "$old" "$base/next"; mv -Tf "$base/next" "$base/current"; sudo -n /usr/bin/systemctl restart rangefolio.service; fi
  exit 1
fi
