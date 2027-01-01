resource "google_compute_project_metadata" "example" {
  name = "example"
  metadata = { enable-oslogin = "TRUE" }
}
