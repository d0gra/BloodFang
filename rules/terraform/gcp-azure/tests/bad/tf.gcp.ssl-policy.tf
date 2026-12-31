# expect: tf.gcp.ssl-policy
resource "google_compute_ssl_policy" "example" {
  name = "example"
  min_tls_version = "TLS_1_0"
}
