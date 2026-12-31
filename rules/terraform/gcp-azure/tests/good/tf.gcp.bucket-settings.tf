resource "google_storage_bucket" "example" {
  name = "example"
  uniform_bucket_level_access = true
  logging { log_bucket = "logs" }
}
