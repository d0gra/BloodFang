resource "oci_core_security_list" "web" {
  compartment_id = var.compartment
  vcn_id         = var.vcn
  ingress_security_rules {
    protocol = "6"
    # expect: tf.oci.ingress-open
    source   = "0.0.0.0/0"
    tcp_options {
      min = 22
      max = 22
    }
  }
}
