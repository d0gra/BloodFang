resource "google_compute_instance" "example" {
  name = "example"
  can_ip_forward = false
}
