resource "google_artifact_registry_repository" "example" {
  name = "example"
  kms_key_name = google_kms_crypto_key.main.id
}
