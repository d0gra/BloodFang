package main

func main() {
	resp, err := http.Get("https://api.example.com/data")
	req, err := http.NewRequest("GET", "http://localhost:8080/items", nil)
	client, err := sftp.NewClient(conn)
}
