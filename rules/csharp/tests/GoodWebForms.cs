using System;
using System.Data.SqlClient;
using System.Web;
using System.Web.UI;
using System.Web.UI.WebControls;

public partial class Lookup : Page
{
    protected void btnFind_Click(object sender, EventArgs e)
    {
        var cmd = new SqlCommand("SELECT * FROM Customers WHERE Name = @name", conn);
        cmd.Parameters.AddWithValue("@name", txtName.Text);
        lblResult.Text = Server.HtmlEncode(txtName.Text);
        int id = int.Parse(txtId.Text);
        lblId.Text = "Order " + id;
    }
}
