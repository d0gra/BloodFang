using System;
using System.IO;
using System.Security.Cryptography;
using System.Web.UI.WebControls;

public partial class Upload : System.Web.UI.Page
{
    protected FileUpload FileUpload1;

    protected void btnUpload_Click(object sender, EventArgs e)
    {
        var ext = Path.GetExtension(FileUpload1.FileName);
        if (ext != ".png") return;
        FileUpload1.SaveAs(Server.MapPath("~/uploads/") + Guid.NewGuid() + ext);
        var salt = new byte[16];
        RandomNumberGenerator.Fill(salt);
        var kdf = new Rfc2898DeriveBytes("pw", salt, 100000);
    }
}
