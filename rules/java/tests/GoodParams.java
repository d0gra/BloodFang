public class GoodParams {
    public void find(JdbcTemplate jdbc, String name) {
        jdbc.query("select * from users where name = ?", mapper, name);
    }
    public boolean check(String pattern, String text) {
        return Pattern.matches(Pattern.quote(pattern), text);
    }
    public void go(HttpServletResponse res, String url) throws Exception {
        res.sendRedirect("/home");
    }
}
