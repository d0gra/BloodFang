# expect: tf.gcp.gke-missing-controls
resource "google_container_cluster" "example" {
  name = "example"
}
