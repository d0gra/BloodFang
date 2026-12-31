import scala.util.Random
// expect: scala.random.insecure
object Tokens { def next = scala.util.Random.nextLong() }

class Users @Inject()(db: Database, ws: WSClient) extends Controller {
  def find = Action { request =>
    val name = request.getQueryString("name").get
    // expect: scala.injection.play-request
    val rows = db.withConnection(c => c.createStatement().executeQuery("SELECT * FROM users WHERE name = '" + name + "'"))
    Ok("done")
  }
  def lookup(id: String) = {
    // expect: scala.sql.slick-interpolation
    val q = sql"SELECT * FROM users WHERE id = #$id".as[User]
    // expect: scala.process.shell
    val out = Seq("sh", "-c", cmd).!!
    // expect: scala.jwt.hardcoded-secret
    val token = Jwt.encode(claim, "s3cr3t-key", JwtAlgorithm.HS256)
    // expect: scala.scalajs.eval
    js.eval(script)
  }
}
