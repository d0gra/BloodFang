resource "aws_security_group_rule" "example" {
  name = "example"
  cidr_blocks = ["10.0.0.0/8"]
}
