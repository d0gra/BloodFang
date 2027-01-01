# expect: tf.aws.config-aggregator-regions
resource "aws_config_configuration_aggregator" "example" {
  name = "example"
}
