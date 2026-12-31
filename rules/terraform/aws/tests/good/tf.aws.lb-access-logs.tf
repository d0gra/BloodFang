resource "aws_lb" "example" {
  name = "example"
  access_logs { bucket = "logs" enabled = true }
}
