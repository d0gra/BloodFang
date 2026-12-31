public class Startup
{
    public void Configure(IApplicationBuilder app, IWebHostEnvironment env)
    {
        if (env.IsDevelopment()) { app.UseDeveloperExceptionPage(); }
        app.UseHsts();
        app.UseHttpsRedirection();
    }
}

public class Crypto
{
    public void Run()
    {
        var aes = Aes.Create();
        var opts = new TokenValidationParameters { ValidateLifetime = true };
        var settings = new XmlReaderSettings { DtdProcessing = DtdProcessing.Prohibit };
        var re = new Regex(p, RegexOptions.None, TimeSpan.FromSeconds(1));
        listener.Prefixes.Add("http://api.example.com:8080/");
        var cmd = new SqlCommand("DELETE FROM Jobs WHERE Id = @id", conn);
    }
}

[Authorize]
public class AdminController : Controller
{
    [ValidateAntiForgeryToken]
    [HttpPost]
    public IActionResult Delete(int id) { return Ok(); }
}
