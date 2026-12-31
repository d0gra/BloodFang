public class Good {
    void run() throws Exception {
        URL u = new URL("https://api.example.com/data");
        HttpGet get = new HttpGet("http://localhost:8080/items");
        FTPSClient ftp = new FTPSClient();
        System.setProperty("https.protocols", "TLSv1.2");
    }
}
