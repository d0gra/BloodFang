# expect: tf.gcp.gke-hardening
resource "google_container_cluster" "example" {
  name = "example"
  enable_legacy_abac = true
}
