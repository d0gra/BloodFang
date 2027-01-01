import javax.servlet.http.*;
import org.springframework.web.bind.annotation.*;

public class GoodTaint extends HttpServlet {
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        String id = req.getParameter("id");
        PreparedStatement ps = conn.prepareStatement("SELECT * FROM users WHERE id = ?");
        ps.setString(1, id);
        ResultSet rs = ps.executeQuery();

        int port = Integer.parseInt(req.getParameter("port"));
        Process p = new ProcessBuilder("nc", "-z", "localhost", String.valueOf(port)).start();

        String q = req.getParameter("q");
        resp.getWriter().println("<p>" + Encode.forHtml(q) + "</p>");

        resp.sendRedirect("/home");

        String pat = Pattern.quote(req.getParameter("pattern"));
        Pattern rx = Pattern.compile(pat);
    }
}

@RestController
class UserController {
    @GetMapping("/users")
    public List<User> find(@RequestParam String name) {
        return jdbcTemplate.query("SELECT * FROM users WHERE name = ?", mapper, name);
    }
}
