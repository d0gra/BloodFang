resource "aws_redshift_parameter_group" "example" {
  name = "example"
  parameter {
    name  = "require_ssl"
    value = "true"
  }
}
