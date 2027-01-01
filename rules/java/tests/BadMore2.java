import java.security.MessageDigest;
import org.slf4j.Logger;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

public class BadMore2 {
  // log.error("Exception with processing canarytoken: {}", id) is fine
  private static final Logger log = null;

  void configure(HttpSecurity http) throws Exception {
    http.authorizeHttpRequests(a -> a.anyRequest().authenticated())
        // expect: java.spring.csrf-disabled-chained
        .csrf(AbstractHttpConfigurer::disable)
        .formLogin(f -> f.permitAll());
  }

  void login(String user, String password) {
    // expect: java.log.secret-value
    log.info("Login for user with password: {}", password);
    // expect: java.log.secret-value
    log.info("Password for Admin: {}", password);
  }

  String hashPassword(String password) throws Exception {
    // expect: java.crypto.fast-password-hash
    MessageDigest md = MessageDigest.getInstance("SHA-256");
    return new String(md.digest(password.getBytes()));
  }
}
