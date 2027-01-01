# expect: tf.aws.sg-open-ingress
resource "aws_security_group_rule" "example" {
  name = "example"
  cidr_blocks = ["0.0.0.0/0"]
}
