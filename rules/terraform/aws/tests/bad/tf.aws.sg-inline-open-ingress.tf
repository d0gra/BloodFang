resource "aws_security_group" "example" {
  name = "example"
  # expect: tf.aws.sg-inline-open-ingress
  ingress { cidr_blocks = ["0.0.0.0/0"] }
}
