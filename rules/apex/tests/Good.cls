public with sharing class AccountService {
    public AccountService() {
        records = new List<Account>();
    }

    public List<Account> find(String name) {
        return Database.query('SELECT Id FROM Account WHERE Name = \'' + String.escapeSingleQuotes(name) + '\'');
    }

    public void save(Account a) {
        insert as user a;
    }

    public Blob seal(Blob key, Blob data) {
        return Crypto.encryptWithManagedIV('AES128', key, data);
    }

    public void call() {
        HttpRequest req = new HttpRequest();
        req.setEndpoint('callout:Billing_API/v1');
    }
}
