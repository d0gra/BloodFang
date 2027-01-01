resource "aws_dynamodb_table" "example" {
  name = "example"
  point_in_time_recovery { enabled = true }
  server_side_encryption { enabled = true }
}
