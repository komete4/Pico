#!/usr/bin/env bash
# Disposable GitHub Ubuntu 24.04 runner only. No deployment or registry writes.
set -euo pipefail
cd "$(dirname "$0")/../.."
test "${GITHUB_ACTIONS:-}" = true || { echo 'Use a disposable Actions runner for this privileged server fixture.' >&2; exit 1; }
site=/var/www/pico-sitemap-beta/fixture/pico
test ! -e /var/www/pico-sitemap-beta || { echo 'Refusing to overwrite sitemap test parent.' >&2; exit 1; }
archive="$RUNNER_TEMP/pico-43-native-beta.zip"
curl --fail --location --silent --show-error --retry 2 \
  https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/pico-revival-0.1.0-beta.1.zip \
  --output "$archive"
sudo install -d -o "$(id -un)" -g "$(id -gn)" /var/www/pico-sitemap-beta
python3 tests/robots-sitemap.py --prepare /var/www/pico-sitemap-beta/fixture --archive "$archive" \
  --sha256 d7b859648a19dc108c164652e0559ae23f7468f5bb223bb1d54b7a75d726f811
find "$site" -type d -exec chmod 755 {} +
find "$site" -type f -exec chmod 644 {} +
sudo -u www-data test ! -w "$site/content/index.md"
sudo -u www-data test ! -w "$site/config/config.yml"

# Keep the existing deployment fixture separate; use new listeners and site.
sed -e 's/8081/8091/g' -e "s|/var/www/pico-deployment|$site|g" \
  -e 's/pico-deployment-/pico-sitemap-/g' tests/deployment/apache.conf \
  | sudo tee /etc/apache2/sites-available/pico-sitemap.conf >/dev/null
echo 'Listen 127.0.0.1:8091' | sudo tee -a /etc/apache2/ports.conf >/dev/null
sudo a2enmod rewrite
sudo a2ensite pico-sitemap
sed -e 's/8081/8091/g' -e 's/8082/8092/g' -e 's/8083/8093/g' \
  -e "s|/var/www/pico-deployment|$site|g" tests/deployment/nginx.conf \
  | sudo tee /etc/nginx/conf.d/pico-sitemap.conf >/dev/null
sudo apache2ctl configtest
sudo nginx -t
sudo systemctl restart apache2 php8.3-fpm nginx
mkdir -p deployment-evidence
before="$(systemctl show apache2 php8.3-fpm nginx -p MainPID)"
for spec in apache:8091 nginx:8092 proxy:8093; do
  profile="${spec%:*}"; port="${spec#*:}"
  python3 tests/robots-sitemap.py --site "$site" \
    --base-url "http://127.0.0.1:$port/" --profile "$profile" \
    --output "deployment-evidence/sitemap-$profile.json"
done
after="$(systemctl show apache2 php8.3-fpm nginx -p MainPID)"
test "$before" = "$after" || { echo 'Server PID changed during live Markdown edits.' >&2; exit 1; }
sudo -u www-data test ! -w "$site/content/index.md"
sudo -u www-data test ! -w "$site/config/config.yml"
printf '%s\n' "$before" > deployment-evidence/sitemap-stable-server-pids.txt
dpkg-query -W apache2 nginx php8.3-fpm libapache2-mod-php8.3 > deployment-evidence/sitemap-versions.txt
echo 'PASS published-beta sitemap edits without server restart; web workers cannot write content/config.'
