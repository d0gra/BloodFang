# expect: docker.eol-php
FROM php:7.4-apache
# expect: docker.secret-build-arg
ARG NPM_TOKEN
# expect: docker.pip-extra-index-url
RUN pip install --extra-index-url https://pkgs.internal/simple app
# expect: docker.sudo
RUN sudo apt-get install -y curl
# expect: docker.runs-as-root
CMD ["apache2-foreground"]
