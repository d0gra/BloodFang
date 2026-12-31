# expect: tf.aws.redshift-ssl
resource "aws_redshift_parameter_group" "example" {
  name = "example"
}
