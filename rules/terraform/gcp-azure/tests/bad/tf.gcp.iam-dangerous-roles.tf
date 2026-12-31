# expect: tf.gcp.iam-dangerous-roles
resource "google_folder_iam_binding" "example" {
  name = "example"
  role = "roles/iam.serviceAccountUser"
}
