FROM php:8.3-apache
RUN --mount=type=secret,id=npm npm ci
RUN pip install --index-url https://pkgs.internal/simple app
USER www-data
CMD ["apache2-foreground"]
