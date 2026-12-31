using System.Data.SqlClient;
using Microsoft.AspNetCore.Mvc;

public class UsersController : Controller
{
    public IActionResult Find()
    {
        string name = Request.Query["name"];
        // expect: cs.injection.sql
        var cmd = new SqlCommand("SELECT * FROM Users WHERE Name = '" + name + "'", conn);
        return View();
    }

    public IActionResult Ping([FromQuery] string host)
    {
        // expect: cs.injection.os-command
        Process.Start("ping", "-n 1 " + host);
        return Ok();
    }

    public IActionResult Who([FromQuery] string uid)
    {
        // expect: cs.injection.ldap
        searcher.Filter = "(uid=" + uid + ")";
        return Ok();
    }

    public IActionResult Node([FromQuery] string id)
    {
        // expect: cs.injection.xpath
        var n = doc.SelectSingleNode("/users/user[@id='" + id + "']");
        return Ok();
    }

    public IActionResult Download([FromQuery] string file)
    {
        // expect: cs.path-traversal
        var bytes = File.ReadAllBytes(Path.Combine("/srv/files", file));
        return Ok();
    }

    public async Task<IActionResult> Fetch([FromQuery] string url)
    {
        // expect: cs.ssrf
        var body = await client.GetStringAsync(url);
        return Ok();
    }

    public IActionResult Back([FromQuery] string returnUrl)
    {
        // expect: cs.open-redirect
        return Redirect(returnUrl);
    }

    public IActionResult Filter([FromQuery] string pattern)
    {
        // expect: cs.regex.dos
        var re = new Regex(pattern);
        return Ok();
    }

    public IActionResult Preview([FromForm] string template)
    {
        // expect: cs.injection.razor-template
        var html = Razor.Parse(template);
        return Content(html);
    }
}
