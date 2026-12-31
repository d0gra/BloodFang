# expect: tf.aws.public-ip
resource "aws_instance" "example" {
  name = "example"
  associate_public_ip_address = true
}
