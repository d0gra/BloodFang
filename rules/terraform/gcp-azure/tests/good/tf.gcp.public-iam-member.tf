resource "google_artifact_registry_repository_iam_binding" "example" {
  name = "example"
  member = "group:team@example.com"
}
