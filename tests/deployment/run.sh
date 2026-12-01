#!/usr/bin/env bash
# Dedicated disposable Ubuntu 24.04 CI runner only: starts local test services.
set -euo pipefail
cd "$(dirname "$0")/../.."
package="${1:-dist/pico}"
test -f "$package/index.php"
test -f "$package/vendor/autoload.php"
site=/var/www/pico-deployment
if [ -e "$site" ]; then echo "Refusing to overwrite existing $site" >&2; exit 1; fi
sudo mkdir "$site"
sudo cp -a "$package/." "$site/"
sudo mkdir -p "$site"/{config,content/sub,assets,plugins/DeploymentProbe,tests}
sudo tee "$site/config/config.yml" >/dev/null <<'YAML'
site_title: Deployment checks
base_url: https://publish.example.test/
rewrite_url: true
debug: false
theme: default
twig_config:
    debug: false
    cache: false
YAML
printf '%s\n' '---' 'Title: Deployment home' '---' 'PICO_DEPLOYMENT_HOME' | sudo tee "$site/content/index.md" >/dev/null
printf '%s\n' '---' 'Title: Deployment page' '---' 'PICO_DEPLOYMENT_PAGE' | sudo tee "$site/content/sub/page.md" >/dev/null
printf '%s\n' '---' 'Title: Missing' '---' 'PICO_DEPLOYMENT_404' | sudo tee "$site/content/404.md" >/dev/null
for relative in content/_secret.md .env .git/config tests/probe.txt; do
    sudo mkdir -p "$(dirname "$site/$relative")"
    echo PICO_PRIVATE_SENTINEL | sudo tee "$site/$relative" >/dev/null
done
for relative in assets/probe.txt themes/default/probe.css plugins/DeploymentProbe/probe.css; do
    echo PICO_PUBLIC_ASSET | sudo tee "$site/$relative" >/dev/null
done
for relative in plugins/DeploymentProbe/probe.php plugins/DeploymentProbe/index.php themes/default/probe.php themes/default/probe.PHP assets/probe.php; do
    echo '<?php echo "PICO_PRIVATE_SENTINEL";' | sudo tee "$site/$relative" >/dev/null
done
sudo tee "$site/plugins/DeploymentProbe/DeploymentProbe.php" >/dev/null <<'PHP'
<?php
class DeploymentProbe extends AbstractPicoPlugin
{
    const API_VERSION = 4;
}
PHP
# Web workers can only read the application; all writes are publication-side.
sudo chown -R root:root "$site"
sudo find "$site" -type d -exec chmod 555 {} +
sudo find "$site" -type f -exec chmod 444 {} +
sudo -u www-data test ! -w "$site/content/index.md"
sudo -u www-data test ! -w "$site/config/config.yml"
sudo -u www-data test ! -w "$site/index.php"

echo 'Listen 127.0.0.1:8081' | sudo tee /etc/apache2/ports.conf >/dev/null
sudo cp tests/deployment/apache.conf /etc/apache2/sites-available/000-default.conf
sudo a2dismod mpm_event
sudo a2enmod mpm_prefork php8.3 rewrite
sudo apache2ctl configtest
sudo systemctl restart apache2
sudo cp tests/deployment/nginx.conf /etc/nginx/sites-available/default
sudo nginx -t
sudo systemctl restart php8.3-fpm nginx
php8.3 --version
apache2 -v
nginx -v
for port in 8081 8082 8083; do
    python3 tests/deployment/check.py "$port"
done
# Reproduce Pico Lab's query-mode configuration without weakening HTTP protection.
sudo sed -i 's/^rewrite_url: true$/rewrite_url: false/' "$site/config/config.yml"
for port in 8081 8082 8083; do
    python3 tests/deployment/check.py "$port" query
done
sudo sed -i 's/^rewrite_url: false$/rewrite_url: true/' "$site/config/config.yml"
# Cause a real exception after healthy checks; details must stay off HTTP.
sudo sed -i 's/^theme: default$/theme: nonexistent-deployment-theme/' "$site/config/config.yml"
for port in 8081 8082 8083; do
    python3 tests/deployment/check.py "$port" error
done
# Apache fails closed without mod_rewrite, rather than serving Markdown/config.
sudo a2dismod rewrite
sudo systemctl restart apache2
status="$(curl -sS -o /tmp/pico-no-rewrite-body -w '%{http_code}' http://127.0.0.1:8081/content/index.md)"
test "$status" = 403
! grep -q PICO_DEPLOYMENT_HOME /tmp/pico-no-rewrite-body
echo 'PASS Apache without mod_rewrite fails closed (403)'
