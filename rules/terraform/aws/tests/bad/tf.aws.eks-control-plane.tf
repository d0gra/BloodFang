# expect: tf.aws.eks-control-plane
resource "aws_eks_cluster" "example" {
  name = "example"
  endpoint_public_access = true
}
