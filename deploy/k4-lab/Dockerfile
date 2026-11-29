# Official multi-platform OCI index verified against registry-1.docker.io.
FROM php:8.4.28-apache-bookworm@sha256:4920870fe522bc33b79781364545992d5a2c7f2a80ae06ff3ac657c486f2b8fb

ARG PICO_SOURCE_COMMIT
ARG PICO_ARTIFACT_SHA256
ARG PICO_DEMO_SHA256
LABEL org.opencontainers.image.title="Pico independent revival — K4 LAB candidate" \
      org.opencontainers.image.source="https://github.com/komete4/Pico" \
      org.opencontainers.image.revision="${PICO_SOURCE_COMMIT}" \
      io.github.komete4.pico.artifact-sha256="${PICO_ARTIFACT_SHA256}" \
      io.github.komete4.pico.demo-sha256="${PICO_DEMO_SHA256}"

# The official image already compiles DOM and mbstring. No Composer or package
# manager runs here: the reviewed candidate supplies all seven PHP libraries.
RUN php -r 'exit(PHP_VERSION_ID === 80428 && extension_loaded("dom") && extension_loaded("mbstring") ? 0 : 1);' \
    && cp "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini" \
    && a2enmod rewrite \
    && printf 'Listen 8080\n' > /etc/apache2/ports.conf
COPY apache.conf /etc/apache2/sites-available/000-default.conf
COPY php.ini /usr/local/etc/php/conf.d/zz-pico.ini
COPY healthcheck.php /usr/local/bin/pico-healthcheck.php
COPY provenance.json candidate-build-manifest.json /usr/local/share/pico/
COPY pico/ /var/www/html/
RUN find /var/www/html -type d -exec chmod 555 {} + \
    && find /var/www/html -type f -exec chmod 444 {} + \
    && chown -R root:root /var/www/html \
    && apache2ctl configtest

USER 33:33
WORKDIR /var/www/html
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=5 \
    CMD ["php", "/usr/local/bin/pico-healthcheck.php"]
CMD ["apache2-foreground"]
