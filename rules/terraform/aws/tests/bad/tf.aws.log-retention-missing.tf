# expect: tf.aws.log-retention-missing
resource "aws_cloudwatch_log_group" "example" {
  name = "example"
}
