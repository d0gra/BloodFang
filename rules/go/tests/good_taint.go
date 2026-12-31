package main

import (
	"html"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
)

func users(w http.ResponseWriter, r *http.Request) {
	name := r.URL.Query().Get("name")
	rows, _ := db.Query("SELECT * FROM users WHERE name = $1", name)
	_ = rows

	host := r.FormValue("host")
	if !validHost(host) {
		return
	}
	out, _ := exec.Command("ping", "-c", "1", "localhost").Output()
	_ = out

	file := filepath.Base(r.FormValue("file"))
	data, _ := os.ReadFile(filepath.Join("/srv/files", file))
	_ = data

	q := r.FormValue("q")
	fmt.Fprintf(w, "<p>Results for %s</p>", html.EscapeString(q))

	http.Redirect(w, r, "/home", http.StatusFound)
}
