# expect: tf.aws.nacl-all-ports
resource "aws_network_acl_rule" "example" {
  name = "example"
  protocol = "-1"
}
