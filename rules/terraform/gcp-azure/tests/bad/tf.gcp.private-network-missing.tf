# expect: tf.gcp.private-network-missing
resource "google_data_fusion_instance" "example" {
  name = "example"
}
