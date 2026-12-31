import javax.crypto.*;
import java.security.*;

public class GoodAudit {
    void crypto() throws Exception {
        Cipher c = Cipher.getInstance("AES/GCM/NoPadding");
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("RSA");
        kpg.initialize(3072);
        byte[] nonce = new byte[12];
        new SecureRandom().nextBytes(nonce);
        GCMParameterSpec spec = new GCMParameterSpec(128, nonce);
        String hex = HexFormat.of().formatHex(digest);
    }

    void net() throws Exception {
        SSLContext ctx = SSLContext.getInstance("TLSv1.3");
        DocumentBuilderFactory dbf = DocumentBuilderFactory.newInstance();
        dbf.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true);
        Yaml yaml = new Yaml(new SafeConstructor(new LoaderOptions()));
        new ProcessBuilder("tar", "xf", archive).start();
        PreparedStatement ps = conn.prepareStatement("SELECT * FROM t WHERE name = ?");
        cookie.setSecure(true);
        cookie.setHttpOnly(true);
        response.setHeader("Access-Control-Allow-Origin", "https://app.example.com");
        DecodedJWT jwt = JWT.require(Algorithm.HMAC256(config.secret())).build().verify(token);
        Files.setPosixFilePermissions(p, PosixFilePermissions.fromString("rw-------"));
        Class<?> k = Class.forName("org.postgresql.Driver");
    }

    @GetMapping("/transfer")
    public String transfer(Model m) { return "done"; }

    @RequestMapping(value = "/pay", method = RequestMethod.POST)
    public String pay(Model m) { return "done"; }
}

interface Store extends Remote { void put(int value) throws RemoteException; }
