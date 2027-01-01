package main

import (
	"crypto/rand"
	"crypto/sha256"
	"html/template"
)

func audit(w http.ResponseWriter, password string) {
	h := sha256.New()
	hash, _ := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
	key, _ := rsa.GenerateKey(rand.Reader, 3072)
	cfg := &tls.Config{MinVersion: tls.VersionTLS12}
	conn, _ := grpc.Dial("svc:443", grpc.WithTransportCredentials(credentials.NewTLS(cfg)))
	http.ListenAndServe("127.0.0.1:8080", nil)
	ck := &http.Cookie{Name: "sid", Value: sid, HttpOnly: true, Secure: true}
	out, _ := exec.Command("git", "--version").Output()
	rows, _ := db.Query("SELECT * FROM t WHERE id = $1", id)
	safe := template.HTML("<b>fixed</b>")
	f, _ := os.CreateTemp("", "report-*.txt")
}

func unzip(dst string, r *zip.Reader) {
	for _, f := range r.File {
		if !filepath.IsLocal(f.Name) {
			continue
		}
		target := filepath.Join(dst, f.Name)
		_ = target
	}
}

func gunzip(src io.Reader, dst io.Writer) {
	zr, _ := gzip.NewReader(src)
	io.Copy(dst, io.LimitReader(zr, 10<<20))
}
