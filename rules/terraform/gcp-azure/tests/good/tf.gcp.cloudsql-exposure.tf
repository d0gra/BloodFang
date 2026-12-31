resource "google_sql_database_instance" "example" {
  name = "example"
  ssl_mode = "ENCRYPTED_ONLY"
}
