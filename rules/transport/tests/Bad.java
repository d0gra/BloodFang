public class Bad {
    void run() throws Exception {
        // expect: java.transport.cleartext-http
        URL u = new URL("http://api.example.com/data");
        // expect: java.transport.cleartext-http
        HttpGet get = new HttpGet("http://api.example.com/items");
        // expect: java.transport.cleartext-protocol
        FTPClient ftp = new FTPClient();
        // expect: java.tls.unsafe-renegotiation
        System.setProperty("sun.security.ssl.allowUnsafeRenegotiation", "true");
    }
}
