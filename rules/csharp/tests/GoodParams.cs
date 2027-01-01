public class Repo
{
    public void Find(string name)
    {
        var cmd = new SqlCommand("SELECT * FROM Users WHERE Name = @name", conn);
        cmd.Parameters.AddWithValue("@name", name);
    }
    public byte[] Read(string file)
    {
        return File.ReadAllBytes(Path.Combine("/srv", Path.GetFileName(file)));
    }
}
