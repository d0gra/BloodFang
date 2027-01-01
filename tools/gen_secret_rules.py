#!/usr/bin/env python3
"""Writes rules/secrets/tokens.yaml from the table below.

Two kinds of entry:
  prefix   a token with its own recognisable shape (for example "ghp_" + 36 characters)
  keyword  a value of a known length that sits next to the vendor's name, as in
           STRIPE_KEY = "..." or "datadog": "..."
Formats come from each vendor's public token documentation.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "rules", "secrets", "tokens.yaml")

# (id, title, keywords for the prefilter, regex)
PREFIX = [
    ("age-secret-key", "age encryption secret key", ["AGE-SECRET-KEY"], r"AGE-SECRET-KEY-1[0-9A-Z]{58}"),
    ("adobe-client-secret", "Adobe client secret", ["p8e-"], r"\bp8e-[a-zA-Z0-9]{32}\b"),
    ("alibaba-access-key-id", "Alibaba Cloud access key ID", ["LTAI"], r"\bLTAI[a-zA-Z0-9]{20}\b"),
    ("aws-access-key-id-any", "AWS access key ID (any prefix)", ["AKIA", "ASIA", "AGPA", "AIDA", "AROA", "AIPA", "ANPA", "ANVA", "ABIA", "ACCA", "A3T"], r"\b(A3T[A-Z0-9]|AKIA|ASIA|AGPA|AIDA|AROA|AIPA|ANPA|ANVA|ABIA|ACCA)[A-Z2-7]{16}\b"),
    ("aws-appsync-key", "AWS AppSync API key", ["da2-"], r"\bda2-[a-z0-9]{26}\b"),
    ("aws-mws-token", "Amazon MWS auth token", ["amzn.mws"], r"amzn\.mws\.[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"),
    ("artifactory-token", "Artifactory API key or password", ["AKC", "AP"], r"\b(AKC[a-zA-Z0-9]{10,}|AP[0-9A-F][a-zA-Z0-9]{8,})\b"),
    ("authress-key", "Authress service client key", ["acc_", "acc-"], r"\b(sc|ext|scauth|authress)_[a-z0-9]{5,30}\.[a-z0-9]{4,6}\.acc[_-][a-z0-9-]{10,32}\.[a-z0-9+/_=-]{30,120}"),
    ("bcrypt-hash", "bcrypt password hash", ["$2"], r"\$2[aby]?\$[0-9]{2}\$[./A-Za-z0-9]{53}"),
    ("clojars-token", "Clojars deploy token", ["CLOJARS_"], r"(?i)CLOJARS_[a-z0-9]{60}"),
    ("cloudflare-origin-ca-key", "Cloudflare origin CA key", ["v1.0-"], r"\bv1\.0-[a-f0-9]{24}-[a-f0-9]{146}\b"),
    ("databricks-token", "Databricks token", ["dapi"], r"\bdapi[a-h0-9]{32}\b"),
    ("digitalocean-token", "DigitalOcean token", ["do_v1_", "dop_v1_", "doo_v1_", "dor_v1_"], r"\bdo[opr]_v1_[a-f0-9]{64}\b"),
    ("doppler-token", "Doppler token", ["dp.pt."], r"\bdp\.pt\.[a-zA-Z0-9]{43}\b"),
    ("duffel-token", "Duffel API token", ["duffel_"], r"\bduffel_(test|live)_[a-zA-Z0-9_=-]{43}"),
    ("dynatrace-token", "Dynatrace API token", ["dt0c01."], r"\bdt0c01\.[a-zA-Z0-9]{24}\.[a-zA-Z0-9]{64}\b"),
    ("easypost-token", "EasyPost API key", ["EZAK", "EZTK"], r"\bEZ[AT]K[a-zA-Z0-9]{54}\b"),
    ("facebook-access-token", "Facebook access token", ["EAA"], r"\bEAA[A-Za-z0-9]{0,10}(ZD|ZA|ZB|ZC|ZBA|ZBB)?[A-Za-z0-9]{20,}\b"),
    ("flutterwave-key", "Flutterwave key", ["FLWSECK", "FLWPUBK"], r"\bFLW(SECK|PUBK)_TEST-[a-hA-H0-9]{12,32}(-X)?"),
    ("frameio-token", "Frame.io API token", ["fio-u-"], r"\bfio-u-[a-zA-Z0-9_=-]{64}"),
    ("gcp-service-account", "Google service account key file", ["service_account"], r"[\"']type[\"']\s*:\s*[\"']service_account[\"']"),
    ("github-fine-grained-pat", "GitHub fine-grained token", ["github_pat_"], r"\bgithub_pat_[0-9a-zA-Z_]{82}\b"),
    ("github-app-token", "GitHub app, OAuth or refresh token", ["ghu_", "ghs_", "gho_", "ghr_"], r"\bgh[usor]_[0-9a-zA-Z]{36}\b"),
    ("gitlab-token", "GitLab token", ["glpat-", "glptt-", "GR1348941", "gldt-", "glrt-", "glcbt-"], r"\b(glpat-[0-9a-zA-Z_-]{20}|glptt-[0-9a-f]{40}|GR1348941[0-9a-zA-Z_-]{20}|gldt-[0-9a-zA-Z_-]{20}|glrt-[0-9a-zA-Z_-]{20})"),
    ("google-oauth-token", "Google OAuth access token", ["ya29."], r"\bya29\.[0-9A-Za-z_-]{20,}"),
    ("google-oauth-client", "Google OAuth client ID", ["apps.googleusercontent.com"], r"[0-9]+-[0-9A-Za-z_]{32}\.apps\.googleusercontent\.com"),
    ("grafana-token", "Grafana API or service account token", ["eyJrIjoi", "glc_", "glsa_"], [r"\beyJrIjoi[A-Za-z0-9]{70,}", r"\bglc_[A-Za-z0-9+/]{32,}", r"\bglsa_[A-Za-z0-9]{32}_[A-Fa-f0-9]{8}"]),
    ("harness-token", "Harness API key", ["pat.", "sat."], r"\b(pat|sat)\.[a-zA-Z0-9]{22}\.[a-zA-Z0-9]{24}\.[a-zA-Z0-9]{20}\b"),
    ("hashicorp-tf-token", "Terraform Cloud API token", ["atlasv1"], r"(?i)\b[a-z0-9]{14}\.atlasv1\.[a-z0-9_=-]{60,70}"),
    ("huggingface-token", "Hugging Face token", ["hf_", "api_org_"], r"\b(hf_[a-zA-Z]{34}|api_org_[a-zA-Z]{34})\b"),
    ("infracost-token", "Infracost API token", ["ico-"], r"\bico-[a-zA-Z0-9]{32}\b"),
    ("intra42-secret", "42 intranet client secret", ["s-s4t2"], r"\bs-s4t2(ud|af)-[a-f0-9]{64}\b"),
    ("jwt", "JSON Web Token", ["eyJ"], r"\beyJ[A-Za-z0-9_-]{14,}\.eyJ[A-Za-z0-9_-]{13,}\.[A-Za-z0-9_-]{10,}={0,2}"),
    ("jwt-base64", "Base64-wrapped JSON Web Token", ["ZXlK"], r"\bZXlK[A-Za-z0-9+/]{20,}={0,2}"),
    ("kolide-token", "Kolide API key", ["k2sk_v"], r"\bk2sk_v[0-9]_[0-9a-zA-Z]{24}\b"),
    ("linear-api-key", "Linear API key", ["lin_api_"], r"\blin_api_[a-zA-Z0-9]{40}\b"),
    ("mailchimp-key", "Mailchimp API key", ["-us"], r"\b[0-9a-f]{32}-us[0-9]{1,2}\b"),
    ("mailgun-key", "Mailgun API key", ["key-"], r"\bkey-[0-9a-zA-Z]{32}\b"),
    ("ms-teams-webhook", "Microsoft Teams or Outlook webhook", ["webhook.office.com", "outlook.office.com/webhook"], r"https://([a-z0-9]+\.webhook\.office\.com/webhookb2|outlook\.office\.com/webhook)/[a-z0-9@/-]{36,}"),
    ("new-relic-key", "New Relic key", ["NRAK-", "NRII-", "NRJS-"], r"\b(NRAK-[A-Z0-9]{27}|NRII-[a-zA-Z0-9-]{32}|NRJS-[a-f0-9]{19})\b"),
    ("npm-token", "npm access token", ["npm_"], r"\bnpm_[a-zA-Z0-9]{36}\b"),
    ("npm-registry-auth", "npm registry auth in .npmrc", ["_authToken", "_auth", "_password"], r"(?m)^\s*(//[^\s]+:)?_(authToken|auth|password)\s*=\s*[^\s$][^\s]{8,}"),
    ("onfido-token", "Onfido live API token", ["api_live"], r"\bapi_live(_[a-zA-Z]{2})?\.[a-zA-Z0-9_-]{11}\.[a-zA-Z0-9_-]{32}"),
    ("openai-key", "OpenAI API key", ["sk-", "T3BlbkFJ"], [r"\bsk-[A-Za-z0-9]{20}T3BlbkFJ[A-Za-z0-9]{20}", r"\bsk-(proj|svcacct|admin)-[A-Za-z0-9_-]{20,}T3BlbkFJ"]),
    ("anthropic-key", "Anthropic API key", ["sk-ant-"], r"\bsk-ant-(api|admin)[0-9]{2}-[A-Za-z0-9_-]{80,}"),
    ("paypal-braintree-token", "PayPal Braintree access token", ["access_token$production"], r"access_token\$production\$[0-9a-z]{16}\$[0-9a-f]{32}"),
    ("pgp-private-key", "PGP private key block", ["BEGIN PGP PRIVATE KEY"], r"-----BEGIN PGP PRIVATE KEY BLOCK-----"),
    ("planetscale-token", "PlanetScale token or password", ["pscale_"], r"\bpscale_(tkn|oauth|pw)_[a-zA-Z0-9=._-]{32,64}"),
    ("postman-token", "Postman API key", ["PMAK-"], r"\bPMAK-[a-f0-9]{24}-[a-f0-9]{34}\b"),
    ("prefect-token", "Prefect API key", ["pnu_"], r"\bpnu_[a-zA-Z0-9]{36}\b"),
    ("pulumi-token", "Pulumi access token", ["pul-"], r"\bpul-[a-f0-9]{40}\b"),
    ("pypi-token", "PyPI upload token", ["pypi-AgEIcHlwaS5vcmc"], r"pypi-AgEIcHlwaS5vcmc[A-Za-z0-9_-]{50,}"),
    ("readme-token", "ReadMe API key", ["rdme_"], r"\brdme_[a-z0-9]{70}\b"),
    ("rubygems-token", "RubyGems API key", ["rubygems_"], r"\brubygems_[a-f0-9]{48}\b"),
    ("scalingo-token", "Scalingo API token", ["tk-us-"], r"\btk-us-[a-zA-Z0-9_-]{48}\b"),
    ("sendgrid-key", "SendGrid API key", ["SG."], r"\bSG\.[a-zA-Z0-9_-]{22}\.[a-zA-Z0-9_-]{43}\b"),
    ("sendinblue-key", "Brevo (Sendinblue) API key", ["xkeysib-"], r"\bxkeysib-[a-f0-9]{64}-[a-zA-Z0-9]{16}\b"),
    ("shippo-token", "Shippo API token", ["shippo_"], r"\bshippo_(live|test)_[a-f0-9]{40}\b"),
    ("shopify-token", "Shopify token or shared secret", ["shpat_", "shpca_", "shppa_", "shpss_"], r"\bshp(at|ca|pa|ss)_[a-fA-F0-9]{32}\b"),
    ("sidekiq-url", "Sidekiq Enterprise credentials in a URL", ["contribsys.com"], r"https?://[a-f0-9]{8}:[a-f0-9]{8}@(gems|enterprise)\.contribsys\.com"),
    ("slack-app-or-config-token", "Slack app or configuration token", ["xapp-", "xoxe"], r"\b(xapp-[0-9]-[A-Z0-9]+-[0-9]+-[a-z0-9]+|xoxe\.xox[bp]-[0-9]-[A-Z0-9]{160,170}|xoxe-[0-9]-[A-Z0-9]{140,150})"),
    ("slack-legacy-token", "Slack legacy or workspace token", ["xoxo-", "xoxs-", "xoxa-", "xoxr-"], r"\bxox[osar]-[0-9a-zA-Z-]{10,}"),
    ("slack-webhook", "Slack incoming webhook", ["hooks.slack.com"], r"hooks\.slack\.com/(services|workflows)/T[A-Za-z0-9_]{8,12}/[A-Za-z0-9_/]{20,}"),
    ("square-token", "Square access token or OAuth secret", ["sq0atp-", "sq0csp-", "EAAA"], r"\b(sq0atp-[0-9A-Za-z_-]{22}|sq0csp-[0-9A-Za-z_-]{43}|EAAA[0-9A-Za-z_-]{60})\b"),
    ("stripe-restricted-key", "Stripe restricted or test key", ["rk_live_", "rk_test_", "sk_test_"], r"\b(rk_live|rk_test|sk_test)_[0-9a-zA-Z]{20,99}\b"),
    ("telegram-bot-token", "Telegram bot token", [":AA"], r"\b[0-9]{8,10}:AA[0-9A-Za-z_-]{33}\b"),
    ("twilio-api-key", "Twilio API key", ["SK"], r"\bSK[0-9a-fA-F]{32}\b"),
    ("vault-token", "HashiCorp Vault token", ["hvs.", "hvb."], r"\b(hvs\.[a-zA-Z0-9_-]{90,120}|hvb\.[a-zA-Z0-9_-]{138,220})"),
    ("google-maps-key", "Google API key", ["AIza"], r"\bAIza[0-9A-Za-z_-]{35}\b"),
    ("ssh-password-in-command", "SSH password on a command line", ["sshpass"], r"sshpass\s+-p\s*['\"]?[^\s'\"%$]"),
    ("etc-shadow", "A shadow password file line", ["root:"], r"(?m)^root:[^:\s]{2,}:[0-9]*:[0-9]*:"),
    ("url-credentials", "A password inside a URL", ["://"], r"\b[a-z][a-z0-9+.-]{1,20}://[A-Za-z0-9._%-]{1,64}:[^@\s/'\"$\{]{6,64}@[A-Za-z0-9.-]+"),
]

# (id, title, vendor keywords, value regex)
KEYWORD = [
    ("adafruit", "Adafruit IO key", ["adafruit"], r"[a-z0-9_-]{32}"),
    ("adobe-client-id", "Adobe client ID", ["adobe"], r"[a-f0-9]{32}"),
    ("airtable", "Airtable API key", ["airtable"], r"[a-z0-9]{17}"),
    ("algolia", "Algolia API key", ["algolia"], r"[a-z0-9]{32}"),
    ("alibaba-secret", "Alibaba Cloud secret key", ["alibaba"], r"[a-z0-9]{30}"),
    ("asana", "Asana client ID or secret", ["asana"], r"([0-9]{16}|[a-z0-9]{32})"),
    ("atlassian", "Atlassian, Jira or Confluence API token", ["atlassian", "confluence", "jira"], r"[a-z0-9]{24}"),
    ("aws-secret", "AWS secret access key", ["aws"], r"[A-Za-z0-9/+=]{40}"),
    ("aws-account-id", "AWS account ID", ["aws_account_id", "AWS_ACCOUNT_ID", "awsAccountId"], r"[0-9]{12}"),
    ("aws-session-token", "AWS session token", ["aws_session_token", "AWS_SESSION_TOKEN"], r"[A-Za-z0-9/+=]{16,}"),
    ("beamer", "Beamer API token", ["beamer"], r"b_[a-z0-9=_-]{44}"),
    ("bitbucket", "Bitbucket client ID or secret", ["bitbucket"], r"([a-z0-9]{32}|[a-z0-9=_-]{64})"),
    ("bittrex", "Bittrex key", ["bittrex"], r"[a-z0-9]{32}"),
    ("cloudflare", "Cloudflare API key", ["cloudflare"], r"([a-z0-9_-]{40}|[a-f0-9]{37})"),
    ("codecov", "Codecov token", ["codecov"], r"[a-z0-9]{32}"),
    ("codeclimate", "Code Climate token", ["codeclima"], r"[0-9a-f]{64}"),
    ("coinbase", "Coinbase token", ["coinbase"], r"[a-z0-9_-]{64}"),
    ("confluent", "Confluent key or secret", ["confluent"], r"([a-z0-9]{16}|[a-z0-9]{64})"),
    ("contentful", "Contentful delivery token", ["contentful"], r"[a-z0-9=_-]{43}"),
    ("datadog", "Datadog token", ["datadog"], r"[a-z0-9]{40}"),
    ("defined-networking", "Defined Networking token", ["dnkey"], r"dnkey-[a-z0-9=_-]{26}-[a-z0-9=_-]{52}"),
    ("discord", "Discord token, client ID or secret", ["discord"], r"([a-f0-9]{64}|[0-9]{18}|[a-z0-9=_-]{32})"),
    ("droneci", "Drone CI token", ["droneci"], r"[a-z0-9]{32}"),
    ("dropbox", "Dropbox token", ["dropbox"], r"([a-z0-9]{15}|sl\.[a-z0-9=_-]{135}|[a-z0-9]{11}AAAAAAAAAA[a-z0-9_=-]{43})"),
    ("etsy", "Etsy token", ["etsy"], r"[a-z0-9]{24}"),
    ("facebook-secret", "Facebook app secret", ["facebook"], r"[a-f0-9]{32}"),
    ("fastly", "Fastly API token", ["fastly"], r"[a-z0-9=_-]{32}"),
    ("finicity", "Finicity token or secret", ["finicity"], r"([a-f0-9]{32}|[a-z0-9]{20})"),
    ("finnhub", "Finnhub token", ["finnhub"], r"[a-z0-9]{20}"),
    ("flickr", "Flickr token", ["flickr"], r"[a-z0-9]{32}"),
    ("freshbooks", "FreshBooks token", ["freshbooks"], r"[a-z0-9]{64}"),
    ("gitter", "Gitter token", ["gitter"], r"[a-z0-9_-]{40}"),
    ("gocardless", "GoCardless token", ["gocardless"], r"live_[a-z0-9_=-]{40}"),
    ("heroku", "Heroku API key", ["heroku"], r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"),
    ("hockeyapp", "HockeyApp token", ["hockey"], r"[0-9a-f]{32}"),
    ("hubspot", "HubSpot API key", ["hubspot"], r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"),
    ("intercom", "Intercom token", ["intercom"], r"[a-z0-9=_-]{60}"),
    ("jfrog", "JFrog API key or token", ["jfrog", "artifactory", "bintray", "xray"], r"([a-z0-9]{73}|[a-z0-9]{64})"),
    ("kraken", "Kraken token", ["kraken"], r"[a-z0-9/=_+-]{80,90}"),
    ("kucoin", "KuCoin key or secret", ["kucoin"], r"([a-f0-9]{24}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"),
    ("launchdarkly", "LaunchDarkly token", ["launchdarkly"], r"[a-z0-9=_-]{40}"),
    ("linear-secret", "Linear client secret", ["linear"], r"[a-f0-9]{32}"),
    ("linkedin", "LinkedIn client ID or secret", ["linkedin", "linked-in"], r"([a-z0-9]{14}|[a-z0-9]{16})"),
    ("lob", "Lob API key", ["lob"], r"(live|test)_(pub_)?[a-f0-9]{31,35}"),
    ("mapbox", "Mapbox token", ["mapbox"], r"pk\.[a-z0-9]{60}\.[a-z0-9]{22}"),
    ("mattermost", "Mattermost token", ["mattermost"], r"[a-z0-9]{26}"),
    ("messagebird", "MessageBird token or client ID", ["messagebird", "message-bird", "message_bird"], r"([a-z0-9]{25}|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"),
    ("netlify", "Netlify token", ["netlify"], r"[a-z0-9=_-]{40,46}"),
    ("newrelic-user-id", "New Relic user API ID", ["newrelic", "new-relic", "new_relic"], r"[a-z0-9]{64}"),
    ("nytimes", "New York Times API token", ["nytimes", "newyorktimes"], r"[a-z0-9=_-]{32}"),
    ("okta", "Okta token", ["okta"], r"[a-z0-9=_-]{42}"),
    ("plaid", "Plaid client ID, secret or token", ["plaid"], r"([a-z0-9]{24}|[a-z0-9]{30}|access-(sandbox|development|production)-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"),
    ("rapidapi", "RapidAPI key", ["rapidapi"], r"[a-z0-9_-]{50}"),
    ("sauce", "Sauce Labs token", ["sauce"], r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[0-9a-f]{4}-[0-9a-f]{12}"),
    ("sendbird", "Sendbird ID or token", ["sendbird"], r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[a-f0-9]{40})"),
    ("sentry", "Sentry token", ["sentry"], r"[a-f0-9]{64}"),
    ("snyk", "Snyk token", ["snyk"], r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"),
    ("softlayer", "SoftLayer API key", ["softlayer"], r"[a-z0-9]{64}"),
    ("sonar", "SonarQube or SonarCloud token", ["sonar"], r"(squ_|sqp_|sqa_)?[0-9a-f]{40}"),
    ("squarespace", "Squarespace token", ["squarespace"], r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"),
    ("sumologic", "Sumo Logic ID or token", ["sumo"], r"(su[a-zA-Z0-9]{12}|[a-z0-9]{64})"),
    ("travisci", "Travis CI token", ["travis"], r"[a-z0-9]{22}"),
    ("twitch", "Twitch token", ["twitch"], r"[a-z0-9]{30}"),
    ("twitter", "Twitter (X) key, secret or token", ["twitter"], r"([a-z0-9]{25}|[a-z0-9]{45}|[a-z0-9]{50}|[0-9]{15,25}-[a-zA-Z0-9]{20,40}|A{22}[a-zA-Z0-9%]{80,100})"),
    ("typeform", "Typeform token", ["typeform"], r"tfp_[a-z0-9_.=-]{59}"),
    ("yandex", "Yandex key or token", ["yandex"], r"(AQVN[A-Za-z0-9_-]{35,38}|YC[a-zA-Z0-9_-]{38}|t1\.[A-Za-z0-9_-]+=*\.[A-Za-z0-9_-]{86}=*)"),
    ("zendesk", "Zendesk secret", ["zendesk"], r"[a-z0-9]{40}"),
    ("generic-api-key", "API key or secret assigned in code", ["key", "secret", "token", "KEY", "SECRET", "TOKEN"], r"[0-9a-zA-Z]{32,45}"),
    ("generic-hex-secret", "Hex key or secret assigned in code", ["key", "secret", "token", "KEY", "SECRET", "TOKEN"], r"[0-9a-fA-F]{64}"),
]

# a value that is a camelCase name (resetPasswordChallenge) is an identifier, not a secret
NAME_VALUE = r"[:=]\s*[\"'`]?[a-z]+([A-Z][a-z]+){2,}$"

ALLOW = [r"(?i)(example|sample|dummy|placeholder|your[_-]|xxxx|0000000000|changeme|redacted|\*\*\*|<|\$\{|\{\{)"]


def q(s):
    return "'" + s.replace("'", "''") + "'"


def main():
    out = ["# Generated by tools/gen_secret_rules.py. Edit the table there, not this file.", "rules:"]
    for rid, title, kws, rx in PREFIX:
        out += [
            f"  - id: secret.{rid}",
            f"    title: {q(title + ' in the code')}",
            "    severity: high",
            "    confidence: high",
            "    languages: [any]",
            "    cwe: [798]",
            "    secret:",
            "      keywords: [" + ", ".join(q(k) for k in kws) + "]",
            *([f"      regex: {q(rx)}"] if isinstance(rx, str) else ["      regexes:"] + [f"        - {q(x)}" for x in rx]),
            "      allow:",
            *[f"        - regex: {q(a)}" for a in ALLOW],
            "        - path: '(\\.lock|package-lock\\.json|yarn\\.lock|go\\.sum|\\.min\\.js|\\.map)$'",
            f"    message: {q(title + ' found at $LOCATION ($SINK).')}",
            "    fix: Revoke the credential, remove it from the code and its history, and load it from a secret store.",
            "",
        ]
    for rid, title, kws, val in KEYWORD:
        # one regex per keyword, so names that end in the keyword (CHALLENGE_KEY, api_secret) match too
        tail = r"[\w.-]{0,20}[\"'`]?\s*(=|:|:=|=>|\?=)\s*[\"'`]?(" + val + r")\b"
        rxs = [r"(?i)\b(" + "|".join(kws) + r")" + tail,
               r"(?i)[_.-](" + "|".join(kws) + r")" + tail,
               r"[a-z0-9](Key|Secret|Token|KEY|SECRET|TOKEN)" + tail]
        if "|" in val:
            rxs = rxs[:2]
        sev = "medium" if rid == "generic-api-key" else "high"
        conf = "low" if rid == "generic-api-key" else "medium"
        out += [
            f"  - id: secret.{rid}",
            f"    title: {q(title + ' in the code')}",
            f"    severity: {sev}",
            f"    confidence: {conf}",
            "    languages: [any]",
            "    cwe: [798]",
            "    secret:",
            "      keywords: [" + ", ".join(q(k) for k in kws) + "]",
            "      regexes:",
            *[f"        - {q(x)}" for x in rxs],
            "      min_distinct: 8",
            "      allow:",
            *[f"        - regex: {q(a)}" for a in ALLOW + [NAME_VALUE]],
            "        - path: '(\\.lock|package-lock\\.json|yarn\\.lock|go\\.sum|\\.min\\.js|\\.map|\\.svg)$'",
            f"    message: {q(title + ' found at $LOCATION ($SINK).')}",
            "    fix: Revoke the credential, remove it from the code and its history, and load it from a secret store.",
            "",
        ]
    open(OUT, "w").write("\n".join(out))
    print(f"wrote {len(PREFIX) + len(KEYWORD)} rules to {os.path.relpath(OUT)}")


if __name__ == "__main__":
    main()
