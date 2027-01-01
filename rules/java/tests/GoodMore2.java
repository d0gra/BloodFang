import java.security.MessageDigest;
import org.slf4j.Logger;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

public class GoodMore2 {
  private static final Logger log = null;

  void login(String user, String password) {
    log.info("Login attempt for user {}", user);
    log.error("Exception with processing password reset: {}", user);
  }

  String hashPassword(String password) {
    return new BCryptPasswordEncoder().encode(password);
  }

  String checksum(byte[] data) throws Exception {
    return new String(MessageDigest.getInstance("SHA-256").digest(data));
  }
}
