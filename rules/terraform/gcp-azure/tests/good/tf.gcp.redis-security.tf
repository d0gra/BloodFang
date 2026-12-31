resource "google_redis_instance" "example" {
  name = "example"
  auth_enabled = true
  transit_encryption_mode = "SERVER_AUTHENTICATION"
}
