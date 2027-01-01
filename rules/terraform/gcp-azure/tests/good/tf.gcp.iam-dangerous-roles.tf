resource "google_folder_iam_binding" "example" {
  name = "example"
  role = "roles/viewer"
}
