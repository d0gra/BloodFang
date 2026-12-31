resource "google_kms_crypto_key" "example" {
  name = "example"
  lifecycle { prevent_destroy = true }
}
