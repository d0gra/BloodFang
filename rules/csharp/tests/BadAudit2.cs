using System;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Web.UI;
using System.Web.UI.WebControls;

public partial class Upload : Page
{
    // expect: cs.crypto.static-salt
    private static readonly byte[] Salt = Encoding.ASCII.GetBytes("fixed-demo-salt");

    protected FileUpload FileUpload1;

    protected void Page_Load(object sender, EventArgs e)
    {
        // expect: cs.aspnet.trace-enabled
        Trace.IsEnabled = true;
        var kdf = new Rfc2898DeriveBytes("pw", Salt);
    }

    protected void btnUpload_Click(object sender, EventArgs e)
    {
        // expect: cs.upload.unrestricted
        FileUpload1.SaveAs(Server.MapPath("~/uploads/") + FileUpload1.FileName);
    }

    unsafe void Copy(char[] src, char[] dst)
    {
        // expect: cs.unsafe.fixed-buffer-write
        fixed (char* p = dst)
        {
            for (int i = 0; i < src.Length; i++) p[i] = src[i];
        }
    }
}
