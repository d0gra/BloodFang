public class Repo
{
    public void Find(string name)
    {
        // expect: cs.param.injection.sql
        var cmd = new SqlCommand($"SELECT * FROM Users WHERE Name = '{name}'", conn);
    }
    public void Run(string args)
    {
        // expect: cs.param.injection.os-command
        Process.Start("tool.exe", args);
    }
    public void Who(string uid)
    {
        // expect: cs.param.injection.ldap
        searcher.Filter = "(uid=" + uid + ")";
    }
    public void Node(string id)
    {
        // expect: cs.param.injection.xpath
        doc.SelectNodes("//user[@id='" + id + "']");
    }
    public byte[] Read(string file)
    {
        // expect: cs.param.path-traversal
        return File.ReadAllBytes(file);
    }
    public void Fetch(string url)
    {
        // expect: cs.param.ssrf
        var r = WebRequest.Create(url);
    }
    public IActionResult Back(string url)
    {
        // expect: cs.param.open-redirect
        return Redirect(url);
    }
    public bool Check(string pattern, string text)
    {
        // expect: cs.param.regex.dos
        return new Regex(pattern).IsMatch(text);
    }
    public string Render(string tpl)
    {
        // expect: cs.param.injection.razor-template
        return Razor.Parse(tpl);
    }
}
