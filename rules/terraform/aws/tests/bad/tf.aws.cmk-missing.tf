# expect: tf.aws.cmk-missing
resource "aws_backup_vault" "example" {
  name = "example"
}
