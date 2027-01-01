import java.security.SecureRandom

class Users @Inject()(db: Database) extends Controller {
  def find = Action { request =>
    val ps = conn.prepareStatement("SELECT * FROM users WHERE name = ?")
    Ok("done")
  }
  def lookup(id: String) = {
    val q = sql"SELECT * FROM users WHERE id = $id".as[User]
    val out = Seq("git", "status").!!
    val token = Jwt.encode(claim, config.get[String]("jwt.key"), JwtAlgorithm.HS256)
  }
}
