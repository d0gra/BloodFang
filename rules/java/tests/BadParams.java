public class BadParams {
    public void find(JdbcTemplate jdbc, String name) {
        // expect: java.sql.param-to-query
        jdbc.execute("select * from users where name = '" + name + "'");
    }
    public void run(String file) throws Exception {
        // expect: java.command.param-to-exec
        Runtime.getRuntime().exec("gzip " + file);
    }
    public boolean check(String pattern, String text) {
        // expect: java.regex.param-pattern
        return Pattern.matches(pattern, text);
    }
    public void go(HttpServletResponse res, String url) throws Exception {
        // expect: java.redirect.param
        res.sendRedirect(url);
    }
    public void who(DirContext ctx, String uid) throws Exception {
        // expect: java.ldap.param-filter
        ctx.search("ou=people", "(uid=" + uid + ")", null);
    }
    public Object calc(ExpressionParser parser, String expr) {
        // expect: java.expression.param
        return parser.parseExpression(expr).getValue();
    }
}
