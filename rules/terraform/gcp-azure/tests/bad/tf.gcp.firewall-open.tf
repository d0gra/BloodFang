# expect: tf.gcp.firewall-open
resource "google_compute_firewall" "example" {
  name = "example"
  source_ranges = ["0.0.0.0/0"]
}
