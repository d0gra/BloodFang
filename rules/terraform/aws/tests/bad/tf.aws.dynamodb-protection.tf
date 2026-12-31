# expect: tf.aws.dynamodb-protection
resource "aws_dynamodb_table" "example" {
  name = "example"
}
