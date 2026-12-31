# expect: tf.aws.db-public
resource "aws_db_instance" "example" {
  name = "example"
  publicly_accessible = true
}
