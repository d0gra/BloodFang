import { Bucket } from "@aws-cdk/aws-s3";

@Controller("go")
export class GoController {
  @Get()
  @Redirect()
  go(@Query("to") to: string) {
    // expect: js.nestjs.open-redirect
    return {url: to};
  }
}

// expect: js.cdk.insecure-resource
const logs = new Bucket(this, "Logs");
