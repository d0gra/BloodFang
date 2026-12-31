#!/usr/bin/env python3
"""Maps every rule in Semgrep's open rules repository to the BloodFang rule that covers
the same bug type, or records why it is left out.

  python3 tools/semgrep_coverage.py /path/to/semgrep-rules [folder ...]

Writes docs/coverage/semgrep-<folder>.csv and prints a summary. It fails if a mapping
names a BloodFang rule that does not exist, or if any Semgrep rule is left unmapped.
BloodFang rules are written from scratch; this file only records which bug type each
Semgrep rule looks for and where BloodFang handles it.
"""
import csv
import os
import re
import sys

import yaml

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
QUALITY = "skip: code-quality rule, not a security finding"

# Ordered (regex on "path::id", BloodFang rule id or "skip: reason"). First match wins.
MAP = [
    # ---------------- Python ----------------
    (r"^python/.*::.*tainted-env-args", "py.injection.os-command-env"),
    (r"^python/aws-lambda/.*::(dangerous-|.*spawn|.*subprocess|.*system)", "py.injection.os-command"),
    (r"^python/aws-lambda/.*::dynamodb", "py.injection.nosql"),
    (r"^python/aws-lambda/.*::(.*sqli|tainted-sql-string)", "py.injection.sql"),
    (r"^python/aws-lambda/.*::tainted-code-exec", "py.injection.code"),
    (r"^python/aws-lambda/.*::tainted-html", "py.xss.reflected"),
    (r"^python/aws-lambda/.*::tainted-pickle", "py.deserialization.untrusted"),
    (r"^python/lang/security/audit/.*::dangerous-(os-exec|spawn-process|subprocess-use|system-call|asyncio-(create-exec|exec|shell))-audit", "py.process.shell-true"),
    (r"^python/lang/security/.*::dangerous-(os-exec|spawn-process|subprocess-use|system-call)$", "py.injection.os-command"),
    (r"^python/lang/security/audit/.*::dangerous-(interactive-code-run|subinterpreters-run-string|testcapi-run-in-subinterp)-audit", "py.exec.dynamic"),
    (r"^python/lang/security/.*::dangerous-(interactive-code-run|subinterpreters-run-string|testcapi-run-in-subinterp)$", "py.injection.code"),
    (r"^python/lang/security/.*::dangerous-globals-use", "py.exec.dangerous-globals"),
    (r"^python/lang/security/.*::md5-used-as-password", "py.crypto.md5-password"),
    (r"^python/lang/security/.*::(insecure-hash|sha224-hash)", "py.crypto.weak-hash"),
    (r"^python/lang/security/.*::insecure-uuid-version", "py.crypto.uuid1"),
    (r"^python/lang/security/.*::unverified-ssl-context", "py.tls.verify-disabled"),
    (r"^python/lang/security/.*::use-defused-xml", "py.xml.unsafe-parser"),
    (r"^python/lang/security/.*::use-defusedcsv", "py.injection.csv"),
    (r"^python/lang/security/.*::(multiprocessing-recv|marshal-usage|avoid-pickle|avoid-cPickle|avoid-dill|avoid-shelve|avoid-jsonpickle)", "py.deserialization.any"),
    (r"^python/lang/security/.*::(avoid-pyyaml-load|avoid-unsafe-ruamel)", "py.deserialization.yaml-load"),
    (r"^python/lang/security/.*::(dangerous-annotations-usage|eval-detected|exec-detected)", "py.exec.dynamic"),
    (r"^python/lang/security/.*::dynamic-urllib-use-detected", "py.network.http-in-dynamic-urllib"),
    (r"^python/lang/security/.*::(formatted-sql-query|aiopg-sqli|asyncpg-sqli|pg8000-sqli|psycopg-sqli)", "py.injection.sql-string-format"),
    (r"^python/lang/security/.*::hardcoded-password-default-argument", "py.hardcoded.password-default"),
    (r"^python/lang/security/.*::httpsconnection-detected", "skip: obsolete; HTTPSConnection checks certificates since Python 3.4.3 (disabled checks are py.tls.verify-disabled)"),
    (r"^python/lang/security/.*::insecure-file-permissions", "py.file.world-writable"),
    (r"^python/lang/security/.*::mako-templates-detected", "py.jinja.autoescape-off"),
    (r"^python/lang/security/.*::non-literal-import", "py.import.non-literal"),
    (r"^python/lang/security/.*::paramiko-implicit-trust-host-key", "py.ssh.auto-add-host-key"),
    (r"^python/lang/security/.*::paramiko-exec-command", "py.process.shell-true"),
    (r"^python/lang/security/.*::python-reverse-shell", "py.process.reverse-shell"),
    (r"^python/lang/security/.*::regex_dos", "py.redos"),
    (r"^python/lang/security/.*::(ssl-wrap-socket-is-deprecated|weak-ssl-version)", "py.tls.weak-version"),
    (r"^python/lang/security/.*::no-set-ciphers", "py.tls.custom-ciphers"),
    (r"^python/lang/security/.*::subprocess-list-passed-as-string", "py.process.joined-args"),
    (r"^python/lang/security/.*::subprocess-shell-true", "py.process.shell-true"),
    (r"^python/lang/security/.*::system-wildcard-detected", "py.process.wildcard"),
    (r"^python/lang/security/.*::(telnetlib|use-ftp-tls|.*-ftp)$", "py.transport.cleartext-protocol"),
    (r"^python/lang/security/.*::(insecure-openerdirector-open|insecure-request-object|insecure-urlopen|insecure-urlopener-open|insecure-urlopener-retrieve|insecure-urlretrieve|request-session-http-in-with-context|request-session-with-http|request-with-http|http-not-https-connection)$", "py.transport.cleartext-http"),
    (r"^python/lang/security/.*::avoid-bind-to-all-interfaces", "py.network.bind-all-interfaces"),
    (r"^python/lang/security/.*::disabled-cert-validation", "py.tls.verify-disabled"),
    (r"^python/lang/security/.*::listen-eval", "py.logging.listen"),
    (r"^python/lang/security/.*::python-logger-credential-disclosure", "py.logging.secret"),
    (r"^python/flask/.*::(dangerous-template-string|render-template-string)", "py.flask.render-template-string"),
    (r"^python/flask/.*::flask-api-method-string-format", "py.ssrf"),
    (r"^python/(flask|django)/.*::hashids-with-.*-secret", "py.crypto.hardcoded-hmac-or-hashids-salt"),
    (r"^python/flask/.*::insecure-deserialization", "py.deserialization.untrusted"),
    (r"^python/(flask|django)/.*::open-redirect", "py.open-redirect"),
    (r"^python/flask/.*::avoid_send_file_without_path_sanitization", "py.flask.send-file-param"),
    (r"^python/flask/.*::unescaped-template-extension", "py.jinja.autoescape-off"),
    (r"^python/flask/.*::(response-contains-unsanitized-input|directly-returned-format-string|raw-html-format|make-response-with-unknown-content)", "py.xss.reflected"),
    (r"^python/flask/.*::direct-use-of-jinja2", "py.jinja.autoescape-off"),
    (r"^python/(flask|django)/.*::template-autoescape-off", "tpl.autoescape-off"),
    (r"^python/flask/.*::explicit-unescape-with-markup", "py.web.markup-unescape"),
    (r"^python/flask/.*::template-unescaped-with-safe", "tpl.safe-filter"),
    (r"^python/flask/.*::template-unquoted-attribute-var", "tpl.unquoted-attribute"),
    (r"^python/flask/.*::(avoid_app_run_with_bad_host|avoid_using_app_run_directly)", "py.flask.run-exposed"),
    (r"^python/flask/.*::debug-enabled", "py.flask.debug-enabled"),
    (r"^python/flask/.*::flask-cors-misconfiguration", "py.web.cors-wildcard"),
    (r"^python/flask/.*::flask-url-for-external-true", "py.flask.url-for-external"),
    (r"^python/flask/.*::avoid_hardcoded_config_", "py.flask.hardcoded-config"),
    (r"^python/flask/.*::host-header-injection-python", "py.injection.host-header"),
    (r"^python/flask/.*::secure-set-cookie", "py.web.insecure-cookie"),
    (r"^python/flask/.*::flask-wtf-csrf-disabled", "py.flask.csrf-disabled"),
    (r"^python/(flask|django)/.*::csv-writer-injection", "py.injection.csv"),
    (r"^python/(flask|django)/.*::nan-injection", "py.injection.nan"),
    (r"^python/flask/.*::(os-system-injection|subprocess-injection)", "py.injection.os-command"),
    (r"^python/flask/.*::path-traversal-open", "py.path-traversal"),
    (r"^python/(flask|django)/.*::(ssrf-requests|tainted-url-host|ssrf-injection-requests|ssrf-injection-urllib)", "py.ssrf"),
    (r"^python/(flask|django)/.*::tainted-sql-string", "py.injection.sql"),
    (r"^python/flask/.*::(eval-injection|exec-injection)", "py.injection.code"),
    (r"^python/django/.*::django-no-csrf-token", "tpl.form-without-csrf"),
    (r"^python/django/.*::django-using-request-post-after-is-valid", "py.django.post-after-validation"),
    (r"^python/django/.*::(globals|locals)-as-template-context", "py.django.template-context-globals"),
    (r"^python/django/.*::avoid-insecure-deserialization", "py.deserialization.untrusted"),
    (r"^python/django/.*::(avoid-mark-safe|class-extends-safestring|filter-with-is-safe|html-magic-method|html-safe)", "py.django.mark-safe"),
    (r"^python/django/.*::no-csrf-exempt", "py.django.csrf-exempt"),
    (r"^python/django/.*::(custom-expression-as-sql|extends-custom-expression|avoid-query-set-extra|avoid-raw-sql)", "py.django.raw-sql"),
    (r"^python/django/.*::django-secure-set-cookie", "py.web.insecure-cookie"),
    (r"^python/django/.*::unvalidated-password", "py.django.unvalidated-password"),
    (r"^python/django/.*::(context-autoescape-off|global-autoescape-off)", "py.django.autoescape-off"),
    (r"^python/django/.*::direct-use-of-httpresponse", "py.django.direct-httpresponse"),
    (r"^python/django/.*::formathtml-fstring-parameter", "py.django.format-html-prebuilt"),
    (r"^python/django/.*::(template-blocktranslate-no-escape|template-translate-as-no-escape)", "tpl.translate-unescaped"),
    (r"^python/django/.*::template-var-unescaped-with-safeseq", "tpl.safe-filter"),
    (r"^python/django/.*::debug-template-tag", "tpl.debug-tag"),
    (r"^python/django/.*::missing-throttle-config", "py.django.rest-no-throttle"),
    (r"^python/django/.*::(password-empty-string|use-none-for-password-default)", "py.django.empty-password"),
    (r"^python/django/.*::mass-assignment", "py.mass-assignment"),
    (r"^python/django/.*::(raw-html-format|reflected-data-httpresponse|reflected-data-httpresponsebadrequest)", "py.xss.reflected"),
    (r"^python/django/.*::(request-data-fileresponse|path-traversal-)", "py.path-traversal"),
    (r"^python/django/.*::request-data-write", "py.file.write-request-data"),
    (r"^python/django/.*::sql-injection-", "py.injection.sql"),
    (r"^python/django/.*::(globals-misuse-code-execution|user-eval|user-exec)", "py.injection.code"),
    (r"^python/django/.*::(command-injection-os-system|subprocess-injection)", "py.injection.os-command"),
    (r"^python/django/.*::(xss-html-email-body|xss-send-mail-html-message)", "py.injection.email-html"),
    (r"^python/jwt/.*::jwt-python-none-alg", "py.jwt.none-algorithm"),
    (r"^python/jwt/.*::jwt-python-hardcoded-secret", "py.jwt.hardcoded-secret"),
    (r"^python/jwt/.*::unverified-jwt-decode", "py.jwt.unverified"),
    (r"^python/jwt/.*::jwt-python-exposed-", "py.jwt.sensitive-payload"),
    (r"^python/airflow/.*::formatted-string-bashoperator", "py.process.shell-true"),
    (r"^python/twilio/.*::twiml-injection", "py.injection.xml-string"),
    (r"^python/docker/.*::docker-arbitrary-container-run", "py.docker.privileged-or-arbitrary"),
    (r"^python/sh/.*::string-concat", "py.process.shell-true"),
    (r"^python/boto3/.*::hardcoded-token", "py.hardcoded.cloud-credentials"),
    (r"^python/fastapi/.*::wildcard-cors", "py.web.cors-wildcard"),
    (r"^python/pymongo/.*::mongo-client-bad-auth", "py.network.unencrypted-cluster"),
    (r"^python/distributed/.*::require-encryption", "py.network.unencrypted-cluster"),
    (r"^python/(cryptography|pycryptodome)/.*::empty-aes-key", "py.crypto.empty-key"),
    (r"^python/(cryptography|pycryptodome)/.*::insecure-cipher-algorithm", "py.crypto.weak-cipher"),
    (r"^python/(cryptography|pycryptodome)/.*::insecure-cipher-mode-ecb", "py.crypto.ecb-mode"),
    (r"^python/(cryptography|pycryptodome)/.*::insecure-hash-algorithm", "py.crypto.weak-hash"),
    (r"^python/(cryptography|pycryptodome)/.*::insufficient-.*-key-size", "py.crypto.weak-key-size"),
    (r"^python/(cryptography|pycryptodome)/.*::crypto-mode-without-authentication", "py.crypto.unauthenticated-mode"),
    (r"^python/requests/.*::disabled-cert-validation", "py.tls.verify-disabled"),
    (r"^python/requests/.*::no-auth-over-http", "py.transport.cleartext-auth"),
    (r"^python/jinja2/.*::", "py.jinja.autoescape-off"),
    (r"^python/pyramid/.*::pyramid-authtkt-", "py.pyramid.insecure-auth-cookie"),
    (r"^python/pyramid/.*::pyramid-csrf-", "py.pyramid.csrf-disabled"),
    (r"^python/pyramid/.*::pyramid-set-cookie-", "py.web.insecure-cookie"),
    (r"^python/pyramid/.*::pyramid-direct-use-of-response", "py.xss.reflected"),
    (r"^python/(pyramid|sqlalchemy)/.*::(pyramid-sqlalchemy-sql-injection|sqlalchemy-sql-injection|avoid-sqlalchemy-text)", "py.injection.sql"),
    (r"^python/sqlalchemy/.*::sqlalchemy-execute-raw-query", "py.injection.sql-string-format"),
    # ---------------- JavaScript and TypeScript ----------------
    (r"^javascript/(puppeteer|playwright)/.*::(.*evaluate-code-injection|.*evaluate-arg-injection|.*addinitscript-code-injection)$", "js.audit.param-to-code"),
    (r"^javascript/(puppeteer|playwright|phantom|wkhtmltopdf|wkhtmltoimage)/.*::(.*goto-injection|.*setcontent-injection|phantom-injection|wkhtmlto.*-injection)$", "js.audit.param-to-url"),
    (r"^javascript/chrome-remote-interface/.*::", "js.audit.param-to-code"),
    (r"^javascript/(vm2|sandbox|bluebird|thenify)/.*::", "js.audit.param-to-code"),
    (r"^javascript/(shelljs|deno)/.*::", "js.audit.param-to-shell"),
    (r"^javascript/lang/security/(detect-child-process|audit/dangerous-spawn-shell|spawn-git-clone)\.yaml::", "js.audit.param-to-shell"),
    (r"^javascript/lang/security/audit/sqli/.*::(node-mssql-sqli|node-mysql-sqli|node-postgres-sqli)$", "js.audit.param-to-sql"),
    (r"^(javascript|typescript)/.*::(.*eval.*|.*code-string-concat|.*vm-runincontext.*|.*vm-injection|.*vm2-injection|.*sandbox.*injection|.*-code-injection|multiargs-code-execution|tofastproperties-code-execution|.*compilescript-injection)$", "js.injection.code"),
    (r"^javascript/aws-lambda/.*::(detect-child-process)", "js.injection.os-command"),
    (r"^javascript/aws-lambda/.*::dynamodb-request-object", "js.injection.nosql"),
    (r"^javascript/aws-lambda/.*::(knex-sqli|mysql-sqli|pg-sqli|sequelize-sqli|tainted-sql-string)", "js.injection.sql"),
    (r"^javascript/aws-lambda/.*::tainted-html-", "js.xss.reflected"),
    (r"^(javascript|typescript)/.*::(apollo-axios-ssrf|express-ssrf|mcp-ssrf-typescript|.*-goto-injection|.*-setcontent-injection|express-phantom-injection|express-puppeteer-injection|express-wkhtml.*-injection|phantom-injection|wkhtmlto.*-injection|.*evaluate-arg-injection|.*addinitscript-code-injection)$", "js.ssrf"),
    (r"^(javascript|typescript)/.*::(mcp-command-injection-typescript|detect-child-process|dangerous-spawn-shell|shelljs-exec-injection|deno-dangerous-run)$", "js.injection.os-command"),
    (r"^javascript/lang/.*::spawn-git-clone", "js.process.non-literal-command"),
    (r"^javascript/lang/.*::spawn-shell-true", "js.process.non-literal-command"),
    (r"^(javascript|typescript)/.*::(express-open-redirect|unknown-value-in-redirect|js-open-redirect.*|detect-angular-open-redirect)$", "js.open-redirect"),
    (r"^typescript/nestjs/.*::nestjs-open-redirect", "js.nestjs.open-redirect"),
    (r"^(javascript|typescript)/.*::(express-path-join-resolve-traversal|express-res-sendfile|path-join-resolve-traversal|detect-non-literal-fs-filename|require-request)$", "js.path-traversal"),
    (r"^(javascript|typescript)/.*::(tainted-sql-string|node-knex-sqli|node-mssql-sqli|node-mysql-sqli|node-postgres-sqli|express-sequelize-injection|sequelize-raw-query)$", "js.injection.sql"),
    (r"^(javascript|typescript)/.*::(raw-html-format|direct-response-write|express-insecure-template-usage|res-render-injection)$", "js.xss.reflected"),
    (r"^javascript/browser/.*::(dom-based-xss|insecure-document-method|insecure-innerhtml)$", "js.xss.dom"),
    (r"^javascript/browser/.*::raw-html-concat", "js.html-in-template-string"),
    (r"^javascript/browser/.*::raw-html-join", "js.html-join"),
    (r"^javascript/browser/.*::wildcard-postmessage-configuration", "js.postmessage.wildcard-target"),
    (r"^javascript/browser/.*::insufficient-postmessage-origin-validation", "js.postmessage.no-origin-check"),
    (r"^javascript/jquery/.*::", "js.xss.dom-jquery"),
    (r"^javascript/angular/.*::(detect-angular-element-methods|detect-angular-element-taint|detect-angular-translateprovider-translations-method)$", "js.xss.dom-sinks"),
    (r"^javascript/angular/.*::(detect-angular-resource-loading|detect-angular-sce-disabled)$", "js.angular.sce-disabled"),
    (r"^(javascript|typescript)/angular/.*::(detect-angular-trust-as-.*|angular-bypasssecuritytrust)$", "js.angular.bypass-security"),
    (r"^javascript/fbjs/.*::", "js.react.dangerous-html"),
    (r"^javascript/monaco-editor/.*::", "js.react.dangerous-html"),
    (r"^(javascript|typescript)/react/.*::(react-dangerouslysetinnerhtml|react-markdown-insecure-html|react-unsanitized-method|react-unsanitized-property)$", "js.react.dangerous-html"),
    (r"^typescript/react/.*::react-href-var", "js.react.href-variable"),
    (r"^typescript/react/.*::(react-jwt-in-localstorage|react-jwt-decoded-property)$", "js.react.token-in-localstorage"),
    (r"^typescript/react/.*::react-insecure-request", "js.transport.cleartext"),
    (r"^(javascript|typescript)/.*::(hardcoded-passport-secret|hardcoded-jwt-secret|express-jwt-hardcoded-secret|express-session-hardcoded-secret|hardcoded-hmac-key)$", "js.jwt.hardcoded-secret"),
    (r"^(javascript|typescript)/.*::(jwt-none-alg)$", "js.jwt.none-algorithm"),
    (r"^(javascript|typescript)/.*::(jwt-decode-without-verify|jwt-simple-noverify)$", "js.jwt.decode-without-verify"),
    (r"^(javascript|typescript)/.*::(jwt-exposed-data|jose-exposed-data)$", "js.jwt.sensitive-payload"),
    (r"^javascript/express/.*::express-jwt-not-revoked", "js.jwt.not-revoked"),
    (r"^javascript/express/.*::express-cookie-session-", "js.session.insecure-cookie"),
    (r"^javascript/express/.*::express-check-directory-listing", "js.express.directory-listing"),
    (r"^javascript/express/.*::express-check-csurf-middleware-usage", "skip: absence check for a library choice; CSRF gaps are reported where a route turns checks off"),
    (r"^javascript/lang/.*::detect-no-csrf-before-method-override", "js.express.method-override-before-csrf"),
    (r"^javascript/express/.*::express-detect-notevil-usage", "js.exec.dynamic-code"),
    (r"^javascript/vm2/.*::vm2-context-injection", "js.injection.code"),
    (r"^javascript/express/.*::(express-libxml-noent|express-libxml-vm-noent|express-expat-xxe|express-xml2json-xxe.*)$", "js.xxe"),
    (r"^javascript/(sax|node-expat|xml2json)/.*::", "js.xml.entity-expansion"),
    (r"^javascript/express/.*::(cors-misconfiguration|x-frame-options-misconfiguration)$", "js.header-injection"),
    (r"^javascript/express/.*::(express-data-exfiltration|remote-property-injection)$", "js.mass-assignment"),
    (r"^javascript/express/.*::express-third-party-object-deserialization", "js.deserialization"),
    (r"^javascript/express/.*::(template-explicit-unescape|var-in-href|var-in-script-src|var-in-script-tag|escape-function-overwrite|template-and-attributes)$", "@template"),
    (r"^javascript/vue/.*::avoid-v-html", "tpl.vue-v-html"),
    (r"^javascript/node-crypto/.*::create-de-cipher-no-iv", "js.crypto.cipher-without-iv"),
    (r"^javascript/node-crypto/.*::gcm-no-tag-length", "js.crypto.gcm-no-tag-length"),
    (r"^javascript/node-crypto/.*::aead-no-final", "js.crypto.gcm-no-tag-length"),
    (r"^javascript/argon2/.*::", "js.crypto.argon2-weak-type"),
    (r"^javascript/lang/.*::md5-used-as-password", "js.crypto.md5-password"),
    (r"^javascript/lang/.*::detect-pseudoRandomBytes", "js.crypto.insecure-random"),
    (r"^javascript/lang/.*::detect-insecure-websocket", "js.transport.cleartext"),
    (r"^javascript/grpc/.*::", "js.tls.insecure"),
    (r"^javascript/sequelize/.*::(sequelize-enforce-tls|sequelize-tls-disabled-cert-validation)$", "js.db.unencrypted-connection"),
    (r"^javascript/sequelize/.*::sequelize-weak-tls-version", "js.tls.insecure"),
    (r"^javascript/lang/.*::detect-buffer-noassert", "js.buffer.no-assert"),
    (r"^javascript/lang/.*::detect-disable-mustache-escape", "js.template.escape-disabled"),
    (r"^javascript/serialize-javascript/.*::", "js.template.escape-disabled"),
    (r"^javascript/lang/.*::html-in-template-string", "js.html-in-template-string"),
    (r"^javascript/lang/.*::insecure-object-assign", "js.mass-assignment"),
    (r"^javascript/lang/.*::(prototype-pollution-.*)$", "js.prototype-pollution"),
    (r"^javascript/lang/.*::detect-non-literal-regexp", "js.regex-injection"),
    (r"^javascript/lang/.*::detect-redos", "js.redos"),
    (r"^javascript/lang/.*::detect-non-literal-require", "js.non-literal-require"),
    (r"^javascript/lang/.*::incomplete-sanitization", "js.incomplete-sanitization"),
    (r"^javascript/audit/.*::detect-replaceall-sanitization", "js.manual-html-escaping"),
    (r"^javascript/lang/.*::unknown-value-with-script-tag", "js.html-in-template-string"),
    (r"^javascript/lang/.*::unsafe-dynamic-method", "js.dynamic-method-call"),
    (r"^javascript/lang/.*::unsafe-formatstring", "js.log-or-format-injection"),
    (r"^(javascript|typescript)/lang/.*::cors-regex-wildcard", "js.cors.regex-unescaped-dot"),
    (r"^typescript/nestjs/.*::nestjs-header-cors-any", "js.cors.permissive"),
    (r"^typescript/nestjs/.*::nestjs-header-xss-disabled", "js.headers.xss-protection-off"),
    (r"^javascript/(puppeteer|playwright)/.*::.*exposed-chrome-devtools", "js.headless.devtools-exposed"),
    (r"^javascript/intercom/.*::", "js.misc.risky-options"),
    (r"^javascript/ajv/.*::", "js.misc.risky-options"),
    (r"^typescript/aws-cdk/.*::", "js.cdk.insecure-resource"),
    (r"^javascript/jose/.*::", "js.jwt.hardcoded-secret"),
    # ---------------- generic ----------------
    (r"^generic/secrets/.*::(aws-access-token|detected-aws-access-key-id-value)$", "secret.aws-access-key-id-any"),
    (r"^generic/secrets/.*::(detected-aws-secret-access-key)$", "secret.aws-secret"),
    (r"^generic/secrets/.*::(detected-aws-session-token)$", "secret.aws-session-token"),
    (r"^generic/secrets/.*::(detected-aws-account-id)$", "secret.aws-account-id"),
    (r"^generic/secrets/.*::(detected-aws-appsync-graphql-key)$", "secret.aws-appsync-key"),
    (r"^generic/secrets/.*::(detected-amazon-mws-auth-token)$", "secret.aws-mws-token"),
    (r"^generic/secrets/.*::(detected-artifactory-password|detected-artifactory-token)$", "secret.artifactory-token"),
    (r"^generic/secrets/.*::(detected-bcrypt-hash)$", "secret.bcrypt-hash"),
    (r"^generic/secrets/.*::(detected-codeclimate)$", "secret.codeclimate"),
    (r"^generic/secrets/.*::(detected-etc-shadow)$", "secret.etc-shadow"),
    (r"^generic/secrets/.*::(detected-facebook-access-token|facebook-access-token|facebook-page-access-token)$", "secret.facebook-access-token"),
    (r"^generic/secrets/.*::(detected-facebook-oauth|facebook-secret|facebook)$", "secret.facebook-secret"),
    (r"^generic/secrets/.*::(detected-generic-api-key|detected-generic-secret|generic-api-key)$", "secret.generic-api-key"),
    (r"^generic/secrets/.*::(detected-github-token|github-pat)$", "secret.github.token"),
    (r"^generic/secrets/.*::(github-app-token|github-oauth|github-refresh-token)$", "secret.github-app-token"),
    (r"^generic/secrets/.*::(github-fine-grained-pat)$", "secret.github-fine-grained-pat"),
    (r"^generic/secrets/.*::(gitlab-pat|gitlab-ptt|gitlab-rrt)$", "secret.gitlab-token"),
    (r"^generic/secrets/.*::(detected-google-api-key|detected-google-cloud-api-key|gcp-api-key|google-maps-apikeyleak)$", "secret.google-maps-key"),
    (r"^generic/secrets/.*::(detected-google-gcm-service-account)$", "secret.gcp-service-account"),
    (r"^generic/secrets/.*::(detected-google-oauth-access-token)$", "secret.google-oauth-token"),
    (r"^generic/secrets/.*::(detected-google-oauth-url)$", "secret.google-oauth-client"),
    (r"^generic/secrets/.*::(detected-heroku-api-key|heroku-api-key)$", "secret.heroku"),
    (r"^generic/secrets/.*::(detected-hockeyapp)$", "secret.hockeyapp"),
    (r"^generic/secrets/.*::(detected-jwt-token|jwt)$", "secret.jwt"),
    (r"^generic/secrets/.*::(jwt-base64)$", "secret.jwt-base64"),
    (r"^generic/secrets/.*::(detected-kolide-api-key)$", "secret.kolide-token"),
    (r"^generic/secrets/.*::(detected-mailchimp-api-key)$", "secret.mailchimp-key"),
    (r"^generic/secrets/.*::(mailchimp-api-key)$", "secret.mailchimp-key"),
    (r"^generic/secrets/.*::(detected-mailgun-api-key|mailgun-private-api-token|mailgun-pub-key|mailgun-signing-key)$", "secret.mailgun-key"),
    (r"^generic/secrets/.*::(detected-npm-registry-auth-token)$", "secret.npm-registry-auth"),
    (r"^generic/secrets/.*::(detected-onfido-live-api-token)$", "secret.onfido-token"),
    (r"^generic/secrets/.*::(detected-outlook-team|microsoft-teams-webhook)$", "secret.ms-teams-webhook"),
    (r"^generic/secrets/.*::(detected-paypal-braintree-access-token)$", "secret.paypal-braintree-token"),
    (r"^generic/secrets/.*::(detected-pgp-private-key-block)$", "secret.pgp-private-key"),
    (r"^generic/secrets/.*::(detected-picatic-api-key|detected-stripe-api-key|stripe-access-token)$", "secret.stripe.live-key"),
    (r"^generic/secrets/.*::(detected-stripe-restricted-api-key)$", "secret.stripe-restricted-key"),
    (r"^generic/secrets/.*::(detected-private-key|private-key)$", "secret.private-key"),
    (r"^generic/secrets/.*::(detected-sauce-token)$", "secret.sauce"),
    (r"^generic/secrets/.*::(detected-sendgrid-api-key|sendgrid-api-token)$", "secret.sendgrid-key"),
    (r"^generic/secrets/.*::(detected-slack-token|slack-bot-token|slack-user-token|slack-legacy-bot-token)$", "secret.slack.token"),
    (r"^generic/secrets/.*::(slack-legacy-token|slack-legacy-workspace-token)$", "secret.slack-legacy-token"),
    (r"^generic/secrets/.*::(slack-app-token|slack-config-access-token|slack-config-refresh-token)$", "secret.slack-app-or-config-token"),
    (r"^generic/secrets/.*::(detected-slack-webhook|slack-webhook-url)$", "secret.slack-webhook"),
    (r"^generic/secrets/.*::(detected-snyk-api-key|snyk-api-token)$", "secret.snyk"),
    (r"^generic/secrets/.*::(detected-softlayer-api-key)$", "secret.softlayer"),
    (r"^generic/secrets/.*::(detected-sonarqube-docs-api-key)$", "secret.sonar"),
    (r"^generic/secrets/.*::(detected-square-access-token|detected-square-oauth-secret|square-access-token)$", "secret.square-token"),
    (r"^generic/secrets/.*::(detected-ssh-password)$", "secret.ssh-password-in-command"),
    (r"^generic/secrets/.*::(detected-telegram-bot-api-key|telegram-bot-api-token)$", "secret.telegram-bot-token"),
    (r"^generic/secrets/.*::(detected-twilio-api-key|twilio-api-key)$", "secret.twilio-api-key"),
    (r"^generic/secrets/.*::(detected-username-and-password-in-uri)$", "secret.url-credentials"),
    (r"^generic/secrets/.*::(hashicorp-tf-password)$", "secret.hardcoded-password"),
    (r"^generic/secrets/.*::(sidekiq-secret|sidekiq-sensitive-url)$", "secret.sidekiq-url"),
    (r"^generic/secrets/.*::(new-relic-browser-api-token|new-relic-insert-key|new-relic-user-api-key)$", "secret.new-relic-key"),
    (r"^generic/secrets/.*::(new-relic-user-api-id)$", "secret.newrelic-user-id"),
    (r"^generic/secrets/.*::(digitalocean-.*)$", "secret.digitalocean-token"),
    (r"^generic/secrets/.*::(easypost-.*)$", "secret.easypost-token"),
    (r"^generic/secrets/.*::(flutterwave-.*)$", "secret.flutterwave-key"),
    (r"^generic/secrets/.*::(grafana-.*)$", "secret.grafana-token"),
    (r"^generic/secrets/.*::(huggingface-.*)$", "secret.huggingface-token"),
    (r"^generic/secrets/.*::(planetscale-.*)$", "secret.planetscale-token"),
    (r"^generic/secrets/.*::(shopify-.*)$", "secret.shopify-token"),
    (r"^generic/secrets/.*::(vault-.*)$", "secret.vault-token"),
    (r"^generic/secrets/.*::(lob-.*)$", "secret.lob"),
    (r"^generic/secrets/.*::(linkedin-.*)$", "secret.linkedin"),
    (r"^generic/secrets/.*::(linear-api-key)$", "secret.linear-api-key"),
    (r"^generic/secrets/.*::(linear-client-secret)$", "secret.linear-secret"),
    (r"^generic/secrets/.*::(npm-access-token)$", "secret.npm-token"),
    (r"^generic/secrets/.*::(openai-api-key)$", "secret.openai-key"),
    (r"^generic/secrets/.*::(hashicorp-tf-api-token)$", "secret.hashicorp-tf-token"),
    (r"^generic/secrets/.*::(cloudflare-origin-ca-key)$", "secret.cloudflare-origin-ca-key"),
    (r"^generic/secrets/.*::(cloudflare-.*)$", "secret.cloudflare"),
    (r"^generic/secrets/.*::(alibaba-access-key-id)$", "secret.alibaba-access-key-id"),
    (r"^generic/secrets/.*::(alibaba-secret-key)$", "secret.alibaba-secret"),
    (r"^generic/secrets/.*::(adobe-client-id)$", "secret.adobe-client-id"),
    (r"^generic/secrets/.*::(adobe-client-secret)$", "secret.adobe-client-secret"),
    (r"^generic/secrets/.*::(asana-.*)$", "secret.asana"),
    (r"^generic/secrets/.*::(atlassian-api-token)$", "secret.atlassian"),
    (r"^generic/secrets/.*::(bitbucket-.*)$", "secret.bitbucket"),
    (r"^generic/secrets/.*::(bittrex-.*)$", "secret.bittrex"),
    (r"^generic/secrets/.*::(confluent-.*)$", "secret.confluent"),
    (r"^generic/secrets/.*::(discord-.*)$", "secret.discord"),
    (r"^generic/secrets/.*::(dropbox-.*)$", "secret.dropbox"),
    (r"^generic/secrets/.*::(finicity-.*)$", "secret.finicity"),
    (r"^generic/secrets/.*::(jfrog-.*)$", "secret.jfrog"),
    (r"^generic/secrets/.*::(kucoin-.*)$", "secret.kucoin"),
    (r"^generic/secrets/.*::(messagebird-.*)$", "secret.messagebird"),
    (r"^generic/secrets/.*::(plaid-.*)$", "secret.plaid"),
    (r"^generic/secrets/.*::(sendbird-.*)$", "secret.sendbird"),
    (r"^generic/secrets/.*::(sumologic-.*)$", "secret.sumologic"),
    (r"^generic/secrets/.*::(twitter-.*)$", "secret.twitter"),
    (r"^generic/secrets/.*::(yandex-.*)$", "secret.yandex"),
    (r"^generic/secrets/.*::(age-secret-key|clojars-api-token|databricks-api-token|doppler-api-token|duffel-api-token|dynatrace-api-token|frameio-api-token|harness-api-key|infracost-api-token|intra42-client-secret|postman-api-token|prefect-api-token|pulumi-api-token|pypi-upload-token|readme-api-token|rubygems-api-token|scalingo-api-token|sendinblue-api-token|shippo-api-token|authress-service-client-access-key)$", "@secret-prefix"),
    (r"^generic/secrets/.*::", "@secret-vendor"),
    (r"^generic/html-templates/.*::unquoted-attribute-var", "tpl.unquoted-attribute"),
    (r"^generic/html-templates/.*::var-in-href", "tpl.var-in-href"),
    (r"^generic/html-templates/.*::var-in-script-src", "tpl.var-in-script-src"),
    (r"^generic/html-templates/.*::var-in-script-tag", "tpl.var-in-script"),
    (r"^generic/unicode/.*::", "generic.bidi-characters"),
    # ---------------- PHP ----------------
    (r"^php/wordpress-plugins/.*::wp-ajax-no-auth", "php.wordpress.unauthenticated-ajax"),
    (r"^php/wordpress-plugins/.*::wp-authorisation-checks", "php.wordpress.weak-authorization"),
    (r"^php/wordpress-plugins/.*::wp-code-execution", "php.exec.dynamic"),
    (r"^php/wordpress-plugins/.*::wp-command-execution", "php.exec.command"),
    (r"^php/wordpress-plugins/.*::wp-csrf", "php.wordpress.nonce-not-enforced"),
    (r"^php/wordpress-plugins/.*::wp-(file-download|file-manipulation)", "php.path-traversal"),
    (r"^php/wordpress-plugins/.*::wp-file-inclusion", "php.file-inclusion"),
    (r"^php/wordpress-plugins/.*::wp-open-redirect", "php.redirect.non-literal"),
    (r"^php/wordpress-plugins/.*::wp-php-object-injection", "php.unserialize"),
    (r"^php/wordpress-plugins/.*::wp-sql-injection", "php.sql.string-built"),
    (r"^php/wordpress-plugins/.*::wp-ssrf", "php.ssrf"),
    (r"^php/laravel/.*::laravel-active-debug-code", "php.laravel.debug-on"),
    (r"^php/laravel/.*::laravel-(api-route-)?sql-injection", "php.injection.sql"),
    (r"^php/laravel/.*::laravel-unsafe-validator", "php.injection.sql"),
    (r"^php/laravel/.*::laravel-blade-form-missing-csrf", "php.laravel.blade-form-no-csrf"),
    (r"^php/laravel/.*::laravel-cookie-", "php.laravel.session-cookie-config"),
    (r"^php/laravel/.*::laravel-dangerous-model-construction", "php.laravel.mass-assignment"),
    (r"^php/doctrine/.*::doctrine-(dbal|orm)-dangerous-query", "php.sql.string-built"),
    (r"^php/lang/.*::(assert-use|assert-use-audit|eval-use|mb-ereg-replace-eval)$", "php.exec.dynamic"),
    (r"^php/lang/.*::(backticks-use|exec-use)$", "php.exec.command"),
    (r"^php/lang/.*::tainted-exec$", "php.injection.os-command"),
    (r"^php/lang/.*::base-convert-loses-precision", "php.crypto.base-convert-precision"),
    (r"^php/lang/.*::curl-ssl-verifypeer-off", "php.tls.curl-verify-off"),
    (r"^php/lang/.*::extract-user-data", "php.extract-user-data"),
    (r"^php/lang/.*::file-inclusion", "php.file-inclusion"),
    (r"^php/lang/.*::ftp-use", "php.transport.ftp"),
    (r"^php/lang/.*::ldap-bind-without-password", "php.ldap.anonymous-bind"),
    (r"^php/lang/.*::mcrypt-use", "php.crypto.mcrypt"),
    (r"^php/lang/.*::md5-loose-equality", "php.crypto.loose-hash-compare"),
    (r"^php/lang/.*::md5-used-as-password", "php.crypto.md5-password"),
    (r"^php/lang/.*::openssl-cbc-static-iv", "php.crypto.static-iv"),
    (r"^php/lang/.*::openssl-decrypt-validate", "php.crypto.decrypt-unchecked"),
    (r"^php/lang/.*::(weak-crypto|sha224-hash)", "php.crypto.weak-hash"),
    (r"^php/(lang|symfony)/.*::(php|symfony)-permissive-cors", "php.cors.permissive"),
    (r"^php/lang/.*::(php-ssrf|tainted-url-host)", "php.ssrf"),
    (r"^php/lang/.*::phpinfo-use", "php.info.phpinfo"),
    (r"^php/lang/.*::redirect-to-request-uri", "php.redirect.request-uri"),
    (r"^php/lang/.*::unlink-use", "php.file.non-literal"),
    (r"^php/lang/.*::unserialize-use", "php.unserialize"),
    (r"^php/lang/.*::(echoed-request|printed-request|trigger-error)", "php.xss.reflected"),
    (r"^php/lang/.*::tainted-callable", "php.injection.code"),
    (r"^php/lang/.*::tainted-filename", "php.path-traversal"),
    (r"^php/lang/.*::tainted-object-instantiation", "php.injection.object-instantiation"),
    (r"^php/lang/.*::tainted-session", "php.session.tainted-key"),
    (r"^php/lang/.*::tainted-sql-string", "php.injection.sql"),
    (r"^php/symfony/.*::symfony-csrf-protection-disabled", "php.symfony.csrf-disabled"),
    (r"^php/symfony/.*::symfony-non-literal-redirect", "php.redirect.non-literal"),
    # ---------------- Java ----------------
    (r"^java/jax-rs/.*::(insecure-resteasy-deserialization|default-resteasy-provider-abuse)", "java.deserialization"),
    (r"^java/jax-rs/.*::jax-rs-path-traversal", "java.path-traversal"),
    (r"^java/(jjwt|java-jwt)/.*::(jjwt-none-alg|java-jwt-none-alg|java-jwt-decode-without-verify)", "java.jwt.unverified"),
    (r"^java/java-jwt/.*::java-jwt-hardcoded-secret", "java.jwt.hardcoded-secret"),
    (r"^java/rmi/.*::server-dangerous-(class|object)-deserialization", "java.rmi.object-parameter"),
    (r"^java/aws-lambda/.*::tainted-sql", "java.injection.sql"),
    (r"^java/mongodb/.*::mongodb-nosqli", "java.injection.nosql"),
    (r"^java/servlets/.*::cookie-(issecure-false|setSecure)", "java.cookie.insecure"),
    (r"^java/servlets/.*::security-constraint-http-method", "java.web-xml.http-method-constraint"),
    (r"^java/android/.*::exported_activity", "java.android.exported-component"),
    (r"^java/jboss/.*::seam-log-injection", "skip: JBoss Seam 2 log interpolation; Seam 2 reached end of life in 2012"),
    (r"^java/jboss/.*::find-sql-string-concatenation", "java.sql.string-built"),
    (r"^java/spring/.*::unrestricted-request-mapping", "java.spring.request-mapping-any-method"),
    (r"^java/spring/.*::spel-injection", "java.injection.expression"),
    (r"^java/spring/.*::spring-actuator-", "java.spring.actuator-exposed"),
    (r"^java/spring/.*::spring-csrf-disabled", "java.spring.csrf-disabled"),
    (r"^java/spring/.*::spring-jsp-eval", "java.spring.spel-in-jsp"),
    (r"^java/spring/.*::(spring-sqli|tainted-sql-string)", "java.injection.sql"),
    (r"^java/spring/.*::spring-unvalidated-redirect", "java.open-redirect"),
    (r"^java/spring/.*::tainted-file-path", "java.path-traversal"),
    (r"^java/spring/.*::tainted-html-string", "java.xss.response-writer"),
    (r"^java/spring/.*::tainted-system-command", "java.injection.os-command"),
    (r"^java/spring/.*::tainted-url-host", "java.ssrf"),
    (r"^java/lang/.*::do-privileged-use", "java.reflection.dynamic"),
    (r"^java/lang/.*::httpservlet-path-traversal", "java.path-traversal"),
    (r"^java/lang/.*::(insecure-jms-deserialization|jackson-unsafe-deserialization|use-snakeyaml-constructor|object-deserialization)", "java.deserialization"),
    (r"^java/lang/.*::java-pattern-from-string-parameter", "java.injection.regex"),
    (r"^java/lang/.*::(servletresponse-writer-xss|no-direct-response-writer)", "java.xss.response-writer"),
    (r"^java/lang/.*::(xmlinputfactory-|documentbuilderfactory-|saxparserfactory-|transformerfactory-|xml-decoder)", "java.xxe.parser"),
    (r"^java/lang/.*::(anonymous-ldap-bind|ldap-entry-poisoning)", "java.ldap.anonymous-or-poisoning"),
    (r"^java/lang/.*::bad-hexa-conversion", "java.crypto.bad-hex"),
    (r"^java/lang/.*::(blowfish-insufficient-key-size|use-of-weak-rsa-key)", "java.crypto.weak-key-size"),
    (r"^java/lang/.*::cbc-padding-oracle", "java.crypto.cbc-padding-oracle"),
    (r"^java/lang/.*::(command-injection-formatted-runtime-call|command-injection-process-builder)", "java.command.dynamic"),
    (r"^java/lang/.*::cookie-missing-(httponly|secure-flag)", "java.cookie.insecure"),
    (r"^java/lang/.*::(crlf-injection-logs|http-response-splitting)", "java.header-injection"),
    (r"^java/lang/.*::(dangerous-groovy-shell|script-engine-injection|el-injection|ognl-injection)", "java.injection.expression"),
    (r"^java/lang/.*::(formatted-sql-string|jdbc-sql-formatted-string|hibernate-sqli|jdbc-sqli|jdo-sqli|jpa-sqli|turbine-sqli|vertx-sqli)", "java.sql.string-built"),
    (r"^java/lang/.*::insecure-smtp-connection", "java.transport.cleartext-socket"),
    (r"^java/lang/.*::java-reverse-shell", "java.reverse-shell"),
    (r"^java/lang/.*::(ldap-injection|tainted-ldapi-from-http-request)", "java.injection.ldap"),
    (r"^java/lang/.*::md5-used-as-password", "java.crypto.weak-hash"),
    (r"^java/lang/.*::overly-permissive-file-permission", "java.file.permissive-permissions"),
    (r"^java/lang/.*::permissive-cors", "java.cors.permissive"),
    (r"^java/lang/.*::tainted-cmd-from-http-request", "java.injection.os-command"),
    (r"^java/lang/.*::(tainted-env-from-http-request|tainted-session-from-http-request)", "java.trust-boundary"),
    (r"^java/lang/.*::tainted-xpath-from-http-request", "java.injection.xpath"),
    (r"^java/lang/.*::tainted-sql-from-http-request", "java.injection.sql"),
    (r"^java/lang/.*::unsafe-reflection", "java.reflection.dynamic"),
    (r"^java/lang/.*::unvalidated-redirect", "java.open-redirect"),
    (r"^java/lang/.*::url-rewriting", "java.url-rewriting"),
    (r"^java/lang/.*::(weak-ssl-context|defaulthttpclient-is-deprecated)", "java.tls.weak-protocol"),
    (r"^java/lang/.*::xssrequestwrapper-is-insecure", "java.xss.blocklist-filter"),
    (r"^java/lang/.*::(autoescape-disabled|no-scriptlets|use-escapexml|use-jstl-escaping)", "java.jsp.unescaped-output"),
    (r"^java/lang/.*::(des-is-deprecated|desede-is-deprecated|ecb-cipher|no-null-cipher|rsa-no-padding|use-of-aes-ecb|use-of-blowfish|use-of-default-aes|use-of-rc2|use-of-rc4)", "java.crypto.weak-cipher"),
    (r"^java/lang/.*::gcm-detection", "skip: informational rule that only lists GCM use; fixed GCM nonces are java.crypto.static-iv"),
    (r"^java/lang/.*::(gcm-nonce-reuse|no-static-initialization-vector)", "java.crypto.static-iv"),
    (r"^java/lang/.*::unencrypted-socket", "java.transport.cleartext-socket"),
    (r"^java/lang/.*::(use-of-md5-digest-utils|use-of-md5|use-of-sha1|use-of-sha224)", "java.crypto.weak-hash"),
    (r"^java/lang/.*::weak-random", "java.crypto.weak-random"),
    (r"^java/lang/.*::avoid-implementing-custom-digests", "java.crypto.custom-digest"),
    (r"^java/lang/.*::insecure-(hostname-verifier|trust-manager)", "java.tls.trust-all"),
    # ---------------- Go ----------------
    (r"^go/jwt-go/.*::(jwt-go-none-algorithm|hardcoded-jwt-key|jwt-go-parse-unverified)", "go.jwt.insecure"),
    (r"^go/grpc/.*::grpc-(client|server)-insecure-connection", "go.grpc.insecure"),
    (r"^go/gorilla/.*::handler-assignment-from-multiple-sources", "skip: flags reading one value from several request places; a logic-review hint, not a vulnerability by itself"),
    (r"^go/gorilla/.*::session-cookie-", "go.cookie.insecure"),
    (r"^go/gorilla/.*::websocket-missing-origin-check", "go.websocket.any-origin"),
    (r"^go/gorm/.*::gorm-dangerous-method-usage", "go.injection.sql"),
    (r"^go/otto/.*::dangerous-execution", "go.exec.dynamic"),
    (r"^go/aws-lambda/.*::(database-sqli|tainted-sql-string)", "go.injection.sql"),
    (r"^go/lang/.*::bad-tmp-file-creation", "go.tmp-file"),
    (r"^go/lang/.*::potential-dos-via-decompression-bomb", "go.decompression-bomb"),
    (r"^go/lang/.*::filepath-clean-misuse", "go.path-traversal"),
    (r"^go/lang/.*::reverseproxy-director", "go.http.reverseproxy-director"),
    (r"^go/lang/.*::shared-url-struct-mutation", "skip: data race on a shared url.URL; a concurrency bug, not an input-driven vulnerability"),
    (r"^go/lang/.*::path-traversal-inside-zip-extraction", "go.zip.slip"),
    (r"^go/lang/.*::dangerous-command-write", "skip: writing to a command's stdin is only risky when the command itself is a shell; that case is go.exec.dynamic"),
    (r"^go/lang/.*::(dangerous-exec-cmd|dangerous-exec-command|dangerous-syscall-exec)", "go.exec.dynamic"),
    (r"^go/lang/.*::md5-used-as-password", "go.crypto.md5-password"),
    (r"^go/lang/.*::(reflect-makefunc|use-of-unsafe-block|dynamic-httptrace-clienttrace)", "go.unsafe"),
    (r"^go/lang/.*::unsafe-reflect-by-name", "go.reflection.by-name"),
    (r"^go/lang/.*::(string-formatted-query|gosql-sqli|pg-orm-sqli|pg-sqli|pgx-sqli)", "go.sql.string-built"),
    (r"^go/lang/.*::avoid-bind-to-all-interfaces", "go.net.bind-all"),
    (r"^go/lang/.*::cookie-missing-(httponly|secure)", "go.cookie.insecure"),
    (r"^go/lang/.*::(formatted-template-string|unescaped-data-in-(htmlattr|js|url)|unsafe-template-type|import-text-template)", "go.template.unescaped"),
    (r"^go/lang/.*::fs-directory-listing", "go.http.directory-listing"),
    (r"^go/lang/.*::pprof-debug-exposure", "go.http.pprof-exposed"),
    (r"^go/lang/.*::use-tls", "go.http.no-tls"),
    (r"^go/lang/.*::(wip-xss-using-responsewriter-and-printf|no-direct-write-to-responsewriter|no-fprintf-to-responsewriter|no-io-writestring-to-responsewriter|no-printf-in-responsewriter)", "go.http.direct-write"),
    (r"^go/lang/.*::no-interpolation-js-template-string", "tpl.var-in-script"),
    (r"^go/lang/.*::no-interpolation-in-tag", "skip: template output used as an HTML tag name; html/template already refuses to render it"),
    (r"^go/lang/.*::insecure-module-used", "go.http.cgi"),
    (r"^go/lang/.*::(avoid-ssh-insecure-ignore-host-key|ssl-v3-is-insecure|tls-with-insecure-cipher)", "go.tls.insecure"),
    (r"^go/lang/.*::math-random-used", "go.crypto.math-rand"),
    (r"^go/lang/.*::missing-ssl-minversion", "go.tls.missing-min-version"),
    (r"^go/lang/.*::(sha224-hash|use-of-md5|use-of-sha1|use-of-DES|use-of-rc4)$", "go.crypto.weak"),
    (r"^go/lang/.*::use-of-weak-rsa-key", "go.crypto.weak-rsa-key"),
    (r"^go/lang/.*::parsing-external-entities-enabled", "go.xxe.libxml2"),
    (r"^go/lang/.*::go-unsafe-deserialization-interface", "skip: Go's json and yaml decoders build only maps, slices and basic types into interface{}, so no code runs"),
    (r"^go/lang/.*::open-redirect", "go.open-redirect"),
    (r"^go/lang/.*::raw-html-format", "go.xss.response"),
    (r"^go/lang/.*::tainted-sql-string", "go.injection.sql"),
    (r"^go/lang/.*::tainted-url-host", "go.ssrf"),
    (r"^go/template/.*::go-insecure-templates", "go.template.unescaped"),
    (r"^go/template/.*::go-ssti", "go.template.ssti"),
    # ---------------- Ruby ----------------
    (r"^ruby/jwt/.*::(ruby-jwt-hardcoded-secret|ruby-jwt-none-alg|ruby-jwt-decode-without-verify)", "ruby.jwt.insecure"),
    (r"^ruby/jwt/.*::ruby-jwt-exposed-credentials", "ruby.jwt.payload-secret"),
    (r"^ruby/jwt/.*::ruby-jwt-exposed-data", "skip: flags any method argument put into a JWT; payloads are meant to carry data, so this is a review hint without a fixed bug"),
    (r"^ruby/aws-lambda/.*::(activerecord-sqli|mysql2-sqli|pg-sqli|sequel-sqli|tainted-sql-string)", "ruby.injection.sql"),
    (r"^ruby/aws-lambda/.*::tainted-deserialization", "ruby.deserialization"),
    (r"^ruby/rails/.*::avoid-logging-everything", "ruby.logging.params"),
    (r"^ruby/rails/.*::avoid-session-manipulation", "ruby.session.tainted-key"),
    (r"^ruby/rails/.*::(avoid-tainted-file-access|avoid-render-dynamic-path|check-dynamic-render-local-file-include|check-render-local-file-include|check-send-file)", "ruby.path-traversal"),
    (r"^ruby/rails/.*::(avoid-tainted-ftp-call|avoid-tainted-http-request|tainted-url-host)", "ruby.ssrf"),
    (r"^ruby/rails/.*::avoid-tainted-shell-call", "ruby.injection.os-command"),
    (r"^ruby/rails/.*::detailed-exceptions", "ruby.rails.insecure-config"),
    (r"^ruby/rails/.*::rails-skip-forgery-protection", "ruby.rails.csrf-off"),
    (r"^ruby/rails/.*::(ruby-pg-sqli|check-sql|tainted-sql-string)", "ruby.injection.sql"),
    (r"^ruby/rails/.*/templates/.*::", "ruby.erb.unescaped"),
    (r"^ruby/rails/.*::(avoid-content-tag|avoid-html-safe|avoid-raw|avoid-render-inline|avoid-render-text|manual-template-creation)", "ruby.xss.unescaped"),
    (r"^ruby/rails/.*::(avoid-link-to|raw-html-format)", "ruby.xss"),
    (r"^ruby/rails/.*::avoid-default-routes", "ruby.rails.routes"),
    (r"^ruby/rails/.*::(avoid-redirect|check-redirect-to)", "ruby.open-redirect"),
    (r"^ruby/rails/.*::(libxml-backend|xml-external-entities-enabled|check-cookie-store-session-security-attributes)", "ruby.rails.insecure-config"),
    (r"^ruby/rails/.*::(check-before-filter|check-http-verb-confusion|check-validation-regex)", "ruby.rails.filter-gaps"),
    (r"^ruby/rails/.*::check-permit-attributes-(high|medium)", "ruby.rails.mass-assignment"),
    (r"^ruby/rails/.*::(check-rails-secret-yaml|check-rails-session-secret-handling)", "ruby.rails.hardcoded-secret"),
    (r"^ruby/rails/.*::check-regex-dos", "ruby.regex.dos"),
    (r"^ruby/rails/.*::check-reverse-tabnabbing", "ruby.rails.reverse-tabnabbing"),
    (r"^ruby/rails/.*::check-secrets", "secret.hardcoded-password"),
    (r"^ruby/rails/.*::(check-unsafe-reflection-methods|check-unsafe-reflection)", "ruby.injection.code"),
    (r"^ruby/rails/.*::check-unscoped-find", "ruby.rails.unscoped-find"),
    (r"^ruby/lang/.*::(bad-deserialization-env|bad-deserialization)$", "ruby.deserialization"),
    (r"^ruby/lang/.*::bad-deserialization-yaml", "ruby.deserialization.unsafe-load"),
    (r"^ruby/lang/.*::(cookie-serialization|file-disclosure|force-ssl-false|json-entity-escape)", "ruby.rails.insecure-config"),
    (r"^ruby/lang/.*::(create-with|mass-assignment-protection-disabled|model-attr-accessible|model-attributes-attr-accessible|mass-assignment-vuln)", "ruby.rails.mass-assignment"),
    (r"^ruby/lang/.*::(dangerous-exec|dangerous-open|dangerous-open3-pipeline|dangerous-subshell|dangerous-syscall)$", "ruby.exec.dynamic"),
    (r"^ruby/lang/.*::divide-by-zero", "ruby.divide-by-zero"),
    (r"^ruby/lang/.*::filter-skipping", "ruby.rails.routes"),
    (r"^ruby/lang/.*::hardcoded-http-auth-in-controller", "ruby.rails.hardcoded-secret"),
    (r"^ruby/lang/.*::(hardcoded-secret-rsa-passphrase|insufficient-rsa-key-size)", "ruby.crypto.rsa-key"),
    (r"^ruby/lang/.*::md5-used-as-password", "ruby.crypto.md5-password"),
    (r"^ruby/lang/.*::missing-csrf-protection", "ruby.rails.csrf-off"),
    (r"^ruby/lang/.*::(ruby-eval|bad-send)$", "ruby.injection.code"),
    (r"^ruby/lang/.*::ssl-mode-no-verify", "ruby.tls.verify-none"),
    (r"^ruby/lang/.*::(weak-hashes-md5|weak-hashes-sha1|sha224-hash)", "ruby.crypto.weak-hash"),
    # ---------------- C# ----------------
    (r"^csharp/.*::mvc-missing-antiforgery", "cs.aspnet.antiforgery-missing"),
    (r"^csharp/.*::(net-webconfig-debug|net-webconfig-trace-enabled|web-config-insecure-cookie-settings)", "cs.web-config.insecure"),
    (r"^csharp/.*::razor-template-injection", "cs.injection.razor-template"),
    (r"^csharp/.*::(use_deprecated_cipher_algorithm|use_ecb_mode|use_weak_rng_for_keygeneration|use_weak_rsa_encryption_padding)", "cs.crypto.weak"),
    (r"^csharp/.*::ldap-injection", "cs.param.injection.ldap"),
    (r"^csharp/.*::mass-assignment", "skip: flags every action that binds a model; telling over-posting from normal binding needs the model's types, which a token scanner cannot see"),
    (r"^csharp/.*::misconfigured-lockout-option", "cs.auth.weak-settings"),
    (r"^csharp/.*::missing-or-broken-authorization", "cs.aspnet.controller-no-authorize"),
    (r"^csharp/.*::(open-directory-listing|stacktrace-disclosure)", "cs.aspnet.error-details"),
    (r"^csharp/.*::(razor-use-of-htmlstring|html-raw-json)", "cs.xss.raw-html"),
    (r"^csharp/.*::xpath-injection", "cs.param.injection.xpath"),
    (r"^csharp/.*::missing-hsts-header", "cs.aspnet.no-hsts"),
    (r"^csharp/.*::open-redirect", "cs.param.open-redirect"),
    (r"^csharp/.*::(jwt-tokenvalidationparameters-no-expiry-validation|unsigned-security-token)", "cs.auth.weak-settings"),
    (r"^csharp/.*::csharp-sqli", "cs.sql.string-built"),
    (r"^csharp/.*::os-command-injection", "cs.param.injection.os-command"),
    (r"^csharp/.*::http-listener-wildcard-bindings", "cs.http-listener.wildcard"),
    (r"^csharp/.*::regular-expression-dos-infinite-timeout", "cs.regex.no-timeout"),
    (r"^csharp/.*::regular-expression-dos$", "cs.param.regex.dos"),
    (r"^csharp/.*::unsafe-path-combine", "cs.param.path-traversal"),
    (r"^csharp/.*::ssrf", "cs.param.ssrf"),
    (r"^csharp/.*::(X509-subject-name-validation|X509Certificate2-privkey)", "cs.x509.weak-checks"),
    (r"^csharp/.*::(xmldocument-unsafe-parser-override|xmlreadersettings-unsafe-parser-override|xmltextreader-unsafe-defaults)", "cs.xxe.parser"),
    (r"^csharp/.*::(insecure-.*-deserialization|data-contract-resolver|insecure-typefilterlevel-full)", "cs.deserialization.unsafe-formatter"),
    (r"^csharp/.*::memory-marshal-create-span", "cs.memory.create-span"),
    # ---------------- Kotlin ----------------
    (r"^kotlin/.*::build-gradle-password-hardcoded", "kt.gradle.hardcoded-password"),
    (r"^kotlin/.*::anonymous-ldap-bind", "kt.ldap.anonymous-bind"),
    (r"^kotlin/.*::bad-hexa-conversion", "java.crypto.bad-hex"),
    (r"^kotlin/.*::command-injection-formatted-runtime-call", "java.command.dynamic"),
    (r"^kotlin/.*::cookie-missing-(httponly|secure-flag)", "java.cookie.insecure"),
    (r"^kotlin/.*::(defaulthttpclient-is-deprecated|no-null-cipher|unencrypted-socket)", "kt.jvm.risky-constructors"),
    (r"^kotlin/.*::ecb-cipher", "java.crypto.weak-cipher"),
    (r"^kotlin/.*::gcm-detection", "skip: informational rule that only lists GCM use; fixed GCM nonces are java.crypto.static-iv"),
    (r"^kotlin/.*::(use-of-md5|use-of-sha1)", "java.crypto.weak-hash"),
    (r"^kotlin/.*::use-of-weak-rsa-key", "java.crypto.weak-key-size"),
    # ---------------- Scala ----------------
    (r"^scala/.*::(scala-slick-overrideSql-literal|scala-slick-sql-non-literal)", "scala.sql.slick-interpolation"),
    (r"^scala/.*::(conf-csrf-headers-bypass|conf-insecure-cookie-settings)", "scala.play.insecure-conf"),
    (r"^scala/.*::(tainted-html-response|tainted-slick-sqli|tainted-sql-from-http-request|tainted-sql-string|webservice-ssrf|dispatch-ssrf|io-source-ssrf|scalaj-http-ssrf|path-traversal-fromfile)", "scala.injection.play-request"),
    (r"^scala/.*::twirl-html-var", "scala.xss.twirl-html"),
    (r"^scala/.*::(jwt-scala-hardcode|scala-jwt-hardcoded-secret)", "scala.jwt.hardcoded-secret"),
    (r"^scala/.*::(dangerous-seq-run|dangerous-shell-run|scala-dangerous-process-run)", "scala.process.shell"),
    (r"^scala/.*::(documentbuilder-dtd-enabled|sax-dtd-enabled|xmlinputfactory-dtd-enabled)", "java.xxe.parser"),
    (r"^scala/.*::insecure-random", "scala.random.insecure"),
    (r"^scala/.*::rsa-padding-set", "java.crypto.weak-cipher"),
    (r"^scala/.*::scalac-debug", "scala.sbt.debug-flags"),
    (r"^scala/.*::scalajs-eval", "scala.scalajs.eval"),
    # ---------------- Swift ----------------
    (r"^swift/.*::swift-potential-sqlite-injection", "swift.sqlite.string-built"),
    (r"^swift/.*::insecure-random", "swift.random.insecure"),
    (r"^swift/.*::swift-user-defaults", "swift.userdefaults.secret"),
    (r"^swift/.*::swift-webview-config-allows-js-open-windows", "swift.webview.js-open-windows"),
    # ---------------- C ----------------
    (r"^c/.*::(double-free|function-use-after-free|use-after-free)", "skip: needs pointer lifetime tracking across statements, which BloodFang's token matcher does not do; use a compiler sanitizer (ASan) or a C-specific analyzer"),
    (r"^c/.*::(info-leak-on-non-formated-string|insecure-use-printf-fn)", "c.format-string"),
    (r"^c/.*::(insecure-use-gets-fn|insecure-use-scanf-fn|insecure-use-strcat-fn|insecure-use-string-copy-fn|insecure-use-strtok-fn)", "c.unsafe-string-function"),
    (r"^c/.*::insecure-use-memset", "c.memset-dead-store"),
    (r"^c/.*::random-fd-exhaustion", "skip: flags reading /dev/urandom without checking the byte count; needs return-value tracking, and getrandom() is the fix"),
]

SECRET_ALIASES = {
    "age-secret-key": "age-secret-key", "clojars-api-token": "clojars-token", "databricks-api-token": "databricks-token",
    "doppler-api-token": "doppler-token", "duffel-api-token": "duffel-token", "dynatrace-api-token": "dynatrace-token",
    "frameio-api-token": "frameio-token", "harness-api-key": "harness-token", "infracost-api-token": "infracost-token",
    "intra42-client-secret": "intra42-secret", "postman-api-token": "postman-token", "prefect-api-token": "prefect-token",
    "pulumi-api-token": "pulumi-token", "pypi-upload-token": "pypi-token", "readme-api-token": "readme-token",
    "rubygems-api-token": "rubygems-token", "scalingo-api-token": "scalingo-token", "sendinblue-api-token": "sendinblue-key",
    "shippo-api-token": "shippo-token", "authress-service-client-access-key": "authress-key",
}


def template_target(sg_path, sg_id):
    if "/ejs/" in sg_path:
        return {"template-explicit-unescape": "tpl.ejs-unescaped", "var-in-href": "tpl.var-in-href", "var-in-script-src": "tpl.var-in-script-src", "var-in-script-tag": "tpl.var-in-script"}.get(sg_id)
    if "/mustache/" in sg_path:
        return {"template-explicit-unescape": "tpl.mustache-unescaped", "var-in-script-tag": "tpl.var-in-script", "escape-function-overwrite": "js.template.escape-disabled"}.get(sg_id)
    if "/pug/" in sg_path:
        return {"template-explicit-unescape": "tpl.pug-unescaped", "template-and-attributes": "tpl.pug-unescaped", "var-in-href": "tpl.var-in-href", "var-in-script-tag": "tpl.var-in-script"}.get(sg_id)
    return None


def load_semgrep(root, folders):
    rows = []
    for folder in folders:
        for dp, _, fs in os.walk(os.path.join(root, folder)):
            for f in sorted(fs):
                if not f.endswith((".yaml", ".yml")) or ".test." in f:
                    continue
                p = os.path.join(dp, f)
                try:
                    doc = yaml.safe_load(open(p))
                except Exception:
                    continue
                if not isinstance(doc, dict) or "rules" not in doc:
                    continue
                for r in doc["rules"]:
                    md = r.get("metadata") or {}
                    cwe = md.get("cwe", "")
                    if isinstance(cwe, list):
                        cwe = "; ".join(cwe)
                    rows.append({"path": os.path.relpath(p, root), "id": str(r.get("id")), "category": md.get("category", ""),
                                 "languages": ",".join(r.get("languages") or []), "cwe": " ".join(re.findall(r"CWE-\d+", str(cwe)))})
    return rows


def bloodfang_ids():
    ids = set()
    for dp, _, fs in os.walk(os.path.join(ROOT, "rules")):
        if "/tests" in dp:
            continue
        for f in fs:
            if f.endswith(".yaml"):
                doc = yaml.safe_load(open(os.path.join(dp, f)))
                if isinstance(doc, dict):
                    for r in doc.get("rules", [doc]):
                        if isinstance(r, dict) and "id" in r:
                            ids.add(r["id"])
    return ids


def resolve(row, have):
    key = f"{row['path']}::{row['id']}"
    for rx, target in MAP:
        if re.search(rx, key):
            if target == "@template":
                return template_target(row["path"], row["id"]) or "UNMAPPED"
            if target == "@secret-vendor":
                parts = row["id"].split("-")
                for n in range(len(parts), 0, -1):
                    cand = "secret." + "-".join(parts[:n])
                    if cand in have:
                        return cand
                return "UNMAPPED"
            if target == "@secret-prefix":
                return "secret." + SECRET_ALIASES.get(row["id"], row["id"])
            return target
    if row["category"] and row["category"] != "security":
        return QUALITY
    return "UNMAPPED"


def main():
    root = sys.argv[1]
    folders = sys.argv[2:] or ["python", "javascript", "typescript", "php", "java", "go", "ruby", "csharp", "kotlin", "scala", "swift", "c", "generic/secrets", "generic/html-templates", "generic/unicode"]
    have = bloodfang_ids()
    rows = load_semgrep(root, folders)
    os.makedirs(os.path.join(ROOT, "docs", "coverage"), exist_ok=True)
    by_folder = {}
    bad = []
    for row in rows:
        t = resolve(row, have)
        row["bloodfang"] = t
        if t == "UNMAPPED" or (not t.startswith("skip:") and t not in have):
            bad.append((row["path"], row["id"], t))
        top = row["path"].split("/")[0] if not row["path"].startswith("generic/") else "generic"
        by_folder.setdefault(top, []).append(row)
    for top, rs in by_folder.items():
        with open(os.path.join(ROOT, "docs", "coverage", f"semgrep-{top}.csv"), "w", newline="") as fh:
            w = csv.writer(fh, lineterminator="\n")
            w.writerow(["semgrep_file", "semgrep_rule", "category", "cwe", "bloodfang_rule_or_reason"])
            for r in sorted(rs, key=lambda r: (r["path"], r["id"])):
                w.writerow([r["path"], r["id"], r["category"], r["cwe"], r["bloodfang"]])
        cov = sum(1 for r in rs if not r["bloodfang"].startswith("skip:") and r["bloodfang"] in have)
        skip = sum(1 for r in rs if r["bloodfang"].startswith("skip:"))
        print(f"{top:12s} {len(rs):4d} rules: {cov} covered, {skip} skipped with a reason, {len(rs) - cov - skip} open")
    for b in bad:
        print("OPEN", *b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
