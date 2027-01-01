resource "aws_security_group" "example" {
  name = "example"
  ingress { cidr_blocks = ["10.0.0.0/8"] }
}
