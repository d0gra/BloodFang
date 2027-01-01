const http = require('http');
// expect: js.transport.cleartext-protocol
const Client = require('ftp');
// expect: js.transport.cleartext-http
http.get("http://api.example.com/data", (res) => {});
// expect: js.transport.cleartext-http
axios.post("http://api.example.com/items", body);
// expect: js.transport.cleartext-protocol
http.createServer(app).listen(80);
