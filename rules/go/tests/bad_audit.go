package main

import (
	"crypto/md5"
	// expect: go.crypto.math-rand
	"math/rand"
	// expect: go.http.pprof-exposed
	_ "net/http/pprof"
	// expect: go.http.cgi
	"net/http/cgi"
	// expect: go.template.unescaped
	"text/template"
)

func audit(w http.ResponseWriter, password string) {
	// expect: go.crypto.weak
	h := md5.New()
	// expect: go.crypto.md5-password
	sum := md5.Sum([]byte(password))
	// expect: go.crypto.weak-rsa-key
	key, _ := rsa.GenerateKey(rand.Reader, 1024)
	// expect: go.tls.insecure
	cfg := &tls.Config{InsecureSkipVerify: true, MinVersion: tls.VersionTLS12}
	// expect: go.tls.missing-min-version
	c2 := &tls.Config{ServerName: "api.example.com"}
	// expect: go.grpc.insecure
	conn, _ := grpc.Dial("svc:443", grpc.WithInsecure())
	// expect: go.http.no-tls
	http.ListenAndServe(":8080", nil)
	// expect: go.net.bind-all
	ln, _ := net.Listen("tcp", "0.0.0.0:9000")
	// expect: go.cookie.insecure
	ck := &http.Cookie{Name: "sid", Value: sid, HttpOnly: false}
	up := websocket.Upgrader{
		// expect: go.websocket.any-origin
		CheckOrigin: func(r *http.Request) bool { return true },
	}
	// expect: go.exec.dynamic
	out, _ := exec.Command(tool, "--version").Output()
	// expect: go.sql.string-built
	rows, _ := db.Query(fmt.Sprintf("SELECT * FROM t WHERE id = %s", id))
	// expect: go.http.direct-write
	fmt.Fprintf(w, "<h1>%s</h1>", title)
	// expect: go.http.directory-listing
	fs := http.FileServer(http.Dir("./public"))
	// expect: go.http.reverseproxy-director
	proxy.Director = rewrite
	// expect: go.tmp-file
	f, _ := os.Create("/tmp/report.txt")
	// expect: go.unsafe
	p := unsafe.Pointer(&x)
	// expect: go.jwt.insecure
	tok := jwt.NewWithClaims(jwt.SigningMethodNone, claims)
	// expect: go.xxe.libxml2
	pr := parser.New(parser.XMLParseNoEnt)
}

func unzip(dst string, r *zip.Reader) {
	for _, f := range r.File {
		// expect: go.zip.slip
		target := filepath.Join(dst, f.Name)
		_ = target
	}
}

func gunzip(src io.Reader, dst io.Writer) {
	zr, _ := gzip.NewReader(src)
	// expect: go.decompression-bomb
	io.Copy(dst, zr)
}

func lookup(db *sql.DB, customerID string) {
	// expect: go.sql.string-built
	query := "SELECT number FROM cards WHERE customer = " + customerID
	db.Exec(query)
}
