# expect: tf.gcp.gke-nodepool-integrity
resource "google_container_node_pool" "example" {
  name = "example"
  enable_integrity_monitoring = false
}
