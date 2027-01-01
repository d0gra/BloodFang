# expect: tf.gcp.cloudsql-exposure
resource "google_sql_database_instance" "example" {
  name = "example"
  require_ssl = false
}
