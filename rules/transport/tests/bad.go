package main

func main() {
	// expect: go.transport.cleartext-http
	resp, err := http.Get("http://api.example.com/data")
	// expect: go.transport.cleartext-http
	req, err := http.NewRequest("GET", "http://api.example.com/items", nil)
	// expect: go.transport.cleartext-protocol
	c, err := ftp.Dial("ftp.example.com:21")
}
