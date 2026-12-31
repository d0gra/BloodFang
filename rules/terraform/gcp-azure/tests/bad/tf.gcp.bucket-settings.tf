# expect: tf.gcp.bucket-settings
resource "google_storage_bucket" "example" {
  name = "example"
}
