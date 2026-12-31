resource "aws_instance" "example" {
  name = "example"
  metadata_options { http_tokens = "required" }
}
