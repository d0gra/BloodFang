resource "aws_db_instance" "example" {
  name = "example"
  backup_retention_period = 7
}
