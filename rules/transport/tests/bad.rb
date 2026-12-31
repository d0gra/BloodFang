# expect: ruby.transport.cleartext-http
response = HTTParty.get("http://api.example.com/data")
# expect: ruby.transport.cleartext-http
uri = URI("http://api.example.com/items")
# expect: ruby.transport.cleartext-protocol
ftp = Net::FTP.new("ftp.example.com")
