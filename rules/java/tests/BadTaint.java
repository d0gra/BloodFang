import javax.servlet.http.*;
import org.springframework.web.bind.annotation.*;

public class BadTaint extends HttpServlet {
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws Exception {
        String id = req.getParameter("id");
        String sql = "SELECT * FROM users WHERE id = '" + id + "'";
        // expect: java.injection.sql
        ResultSet rs = conn.createStatement().executeQuery(sql);

        String host = req.getParameter("host");
        // expect: java.injection.os-command
        Process p = Runtime.getRuntime().exec("ping -c 1 " + host);

        String expr = req.getParameter("expr");
        // expect: java.injection.expression
        Object v = parser.parseExpression(expr).getValue();

        String name = req.getParameter("file");
        // expect: java.path-traversal
        FileInputStream in = new FileInputStream("/data/" + name);

        String q = req.getParameter("q");
        // expect: java.xss.response-writer
        resp.getWriter().println("<p>" + q + "</p>");

        String next = req.getParameter("next");
        // expect: java.open-redirect
        resp.sendRedirect(next);

        String target = req.getParameter("url");
        // expect: java.ssrf
        URL u = new URL(target);

        String user = req.getParameter("user");
        // expect: java.injection.ldap
        ctx.search("ou=people", "(uid=" + user + ")", controls);

        String path = req.getParameter("path");
        // expect: java.injection.xpath
        xpath.evaluate("/users/user[name='" + path + "']", doc);

        String lang = req.getParameter("lang");
        // expect: java.header-injection
        resp.setHeader("Content-Language", lang);

        String role = req.getParameter("role");
        // expect: java.trust-boundary
        req.getSession().setAttribute("role", role);

        String cls = req.getParameter("type");
        // expect: java.injection.reflection
        Class<?> c = Class.forName(cls);

        String pat = req.getParameter("pattern");
        // expect: java.injection.regex
        Pattern rx = Pattern.compile(pat);

        String js = req.getParameter("where");
        // expect: java.injection.nosql
        query.put("$where", js);
    }
}

@RestController
class UserController {
    @GetMapping("/users")
    public List<User> find(@RequestParam String name) {
        // expect: java.injection.sql
        return jdbcTemplate.query("SELECT * FROM users WHERE name = '" + name + "'", mapper);
    }

    @GetMapping("/go")
    public String go(@RequestParam("to") String to) {
        // expect: java.open-redirect
        return "redirect:" + to;
    }
}
