public class Startup
{
    public void Configure(IApplicationBuilder app)
    {
        // expect: cs.aspnet.error-details
        app.UseDeveloperExceptionPage();
        // expect: cs.aspnet.no-hsts
        app.UseHttpsRedirection();
    }
}

public class Crypto
{
    public void Run()
    {
        // expect: cs.deserialization.unsafe-formatter
        var bf = new BinaryFormatter();
        // expect: cs.crypto.weak
        var des = DES.Create();
        var opts = new TokenValidationParameters
        {
            // expect: cs.auth.weak-settings
            ValidateLifetime = false,
        };
        var settings = new XmlReaderSettings();
        // expect: cs.xxe.parser
        settings.DtdProcessing = DtdProcessing.Parse;
        // expect: cs.regex.no-timeout
        var re = new Regex(p, RegexOptions.None, TimeSpan.InfiniteMatchTimeout);
        // expect: cs.http-listener.wildcard
        listener.Prefixes.Add("http://*:8080/");
        // expect: cs.x509.weak-checks
        handler.ServerCertificateCustomValidationCallback = (a, b, c, d) => true;
        // expect: cs.memory.create-span
        var s = MemoryMarshal.CreateSpan(ref first, 100);
        // expect: cs.sql.string-built
        var cmd = new SqlCommand("DELETE FROM Jobs WHERE Id = " + id, conn);
    }
}

// expect: cs.aspnet.controller-no-authorize
public class AdminController : Controller
{

    // expect: cs.aspnet.antiforgery-missing
    [HttpPost]
    public IActionResult Delete(int id) { return Ok(); }
}
