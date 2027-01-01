response = HTTParty.get("https://api.example.com/data")
uri = URI("https://api.example.com/items")
ftp = Net::FTP.new("ftp.example.com", ssl: true)
