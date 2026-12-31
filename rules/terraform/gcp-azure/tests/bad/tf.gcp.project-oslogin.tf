# expect: tf.gcp.project-oslogin
resource "google_compute_project_metadata" "example" {
  name = "example"
}
