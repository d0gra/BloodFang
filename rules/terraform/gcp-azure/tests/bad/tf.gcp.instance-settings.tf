# expect: tf.gcp.instance-settings
resource "google_compute_instance" "example" {
  name = "example"
  can_ip_forward = true
}
