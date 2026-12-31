resource "aws_codebuild_project" "example" {
  name = "example"
  encryption_disabled = false
}
