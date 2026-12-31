// expect: apex.sharing-not-declared
public class AccountService {
    public AccountService() {
        // expect: apex.dml-in-constructor, apex.dml-without-access-check
        insert new Log__c();
    }

    public List<Account> find(String name) {
        // expect: apex.soql-injection
        return Database.query('SELECT Id FROM Account WHERE Name = \'' + name + '\'');
    }

    public void search() {
        String q = ApexPages.currentPage().getParameters().get('q');
        // expect: apex.soql-injection
        Database.query('SELECT Id FROM Contact WHERE Name = ' + q);
    }

    public Blob seal(Blob key, Blob data) {
        // expect: apex.static-iv
        Blob iv = Blob.valueOf('0123456789abcdef'); return Crypto.encrypt('AES128', key, iv, data);
    }

    public void call() {
        HttpRequest req = new HttpRequest();
        // expect: apex.http-endpoint
        req.setEndpoint('http://api.example.com/v1');
        // expect: apex.hardcoded-authorization
        req.setHeader('Authorization', 'Basic ' + creds);
        // expect: apex.debug-logging
        System.debug(req);
    }
}
