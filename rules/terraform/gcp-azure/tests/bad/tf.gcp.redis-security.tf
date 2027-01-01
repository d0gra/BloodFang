# expect: tf.gcp.redis-security
resource "google_redis_instance" "example" {
  name = "example"
}
