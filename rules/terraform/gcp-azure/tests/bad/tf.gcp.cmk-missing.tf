# expect: tf.gcp.cmk-missing
resource "google_artifact_registry_repository" "example" {
  name = "example"
}
