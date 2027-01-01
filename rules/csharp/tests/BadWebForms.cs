using System;
using System.Data.SqlClient;
using System.Diagnostics;
using System.IO;
using System.Text.RegularExpressions;
using System.Web;
using System.Web.UI;
using System.Web.UI.WebControls;

public partial class Lookup : Page
{
    protected TextBox txtName;
    protected Label lblResult;
    protected FileUpload upload;

    protected void btnFind_Click(object sender, EventArgs e)
    {
        string name = txtName.Text;
        // expect: cs.webforms.injection.sql
        var cmd = new SqlCommand("SELECT * FROM Customers WHERE Name = '" + name + "'", conn);
        // expect: cs.webforms.xss
        lblResult.Text = "No customer called " + name;
        // expect: cs.webforms.regex.dos
        var ok = Regex.IsMatch(txtEmail.Text, txtPattern.Text);
        // expect: cs.webforms.injection.os-command
        Process.Start("cmd.exe", "/c ping " + txtHost.Text);
        // expect: cs.webforms.path-traversal
        var text = File.ReadAllText(Server.MapPath("~/docs/" + txtFile.Text));
        // expect: cs.header-injection
        Response.AddHeader("X-Customer", txtName.Text);
    }
}
