# expect: tf.aws.ip-forwarding
resource "aws_instance" "example" {
  name = "example"
  source_dest_check = false
}
