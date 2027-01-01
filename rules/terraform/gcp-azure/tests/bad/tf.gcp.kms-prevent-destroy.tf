# expect: tf.gcp.kms-prevent-destroy
resource "google_kms_crypto_key" "example" {
  name = "example"
}
