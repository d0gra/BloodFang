# expect: tf.aws.db-password-in-code
resource "aws_db_instance" "example" {
  name = "example"
  password = "placeholder-pw"
}
