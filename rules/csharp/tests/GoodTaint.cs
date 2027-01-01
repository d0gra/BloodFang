public class UsersController : Controller
{
    public IActionResult Find()
    {
        string name = Request.Query["name"];
        var cmd = new SqlCommand("SELECT * FROM Users WHERE Name = @name", conn);
        cmd.Parameters.AddWithValue("@name", name);
        return View();
    }

    public IActionResult Download([FromQuery] string file)
    {
        var bytes = File.ReadAllBytes(Path.Combine("/srv/files", Path.GetFileName(file)));
        return Ok();
    }

    public IActionResult Back([FromQuery] string returnUrl)
    {
        return LocalRedirect(returnUrl);
    }

    public IActionResult Filter([FromQuery] string pattern)
    {
        var re = new Regex(Regex.Escape(pattern));
        return Ok();
    }
}
