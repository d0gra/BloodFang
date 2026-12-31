resource "aws_db_instance" "example" {
  name = "example"
  enabled_cloudwatch_logs_exports = ["audit", "error"]
}
