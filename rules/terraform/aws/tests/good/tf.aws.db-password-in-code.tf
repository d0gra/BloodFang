resource "aws_db_instance" "example" {
  name = "example"
  manage_master_user_password = true
}
