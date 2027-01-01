import { Bucket, BucketEncryption } from "@aws-cdk/aws-s3";

@Controller("go")
export class GoController {
  @Get()
  @Redirect()
  go() {
    return {url: "/home"};
  }
}

const logs = new Bucket(this, "Logs", { encryption: BucketEncryption.S3_MANAGED, enforceSSL: true });
