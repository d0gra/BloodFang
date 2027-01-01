package main

import (
	"database/sql"
	"fmt"
	"net/http"
	"os"
	"os/exec"
	"text/template"
)

func users(w http.ResponseWriter, r *http.Request) {
	name := r.URL.Query().Get("name")
	query := "SELECT * FROM users WHERE name = '" + name + "'"
	// expect: go.injection.sql
	rows, _ := db.Query(query)
	_ = rows

	host := r.FormValue("host")
	// expect: go.injection.os-command
	out, _ := exec.Command("sh", "-c", "ping -c 1 "+host).Output()
	_ = out

	file := r.FormValue("file")
	// expect: go.path-traversal
	data, _ := os.ReadFile("/srv/files/" + file)
	_ = data

	target := r.FormValue("url")
	// expect: go.ssrf
	resp, _ := http.Get(target)
	_ = resp

	q := r.FormValue("q")
	// expect: go.xss.response
	fmt.Fprintf(w, "<p>Results for %s</p>", q)

	next := r.URL.Query().Get("next")
	// expect: go.open-redirect
	http.Redirect(w, r, next, http.StatusFound)

	tpl := r.FormValue("tpl")
	// expect: go.template.ssti
	t, _ := template.New("x").Parse(tpl)
	_ = t

	m := r.FormValue("action")
	// expect: go.reflection.by-name
	reflect.ValueOf(api).MethodByName(m).Call(nil)
}

func ginHandler(c *gin.Context) {
	id := c.Query("id")
	// expect: go.injection.sql
	db.Raw("SELECT * FROM orders WHERE id = " + id).Scan(&order)
}
