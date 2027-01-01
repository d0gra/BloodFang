<?php
$host = $_GET['host'];
// expect: php.injection.os-command
$out = shell_exec("ping -c 1 " . $host);

$code = $_POST['code'];
// expect: php.injection.code
eval($code);

$cls = $_GET['type'];
// expect: php.injection.object-instantiation
$obj = new $cls();

$id = $_GET['id'];
// expect: php.injection.sql
$res = mysqli_query($conn, "SELECT * FROM users WHERE id = '$id'");

$page = $_GET['page'];
// expect: php.file-inclusion
include($page . ".php");

$name = $_GET['file'];
// expect: php.path-traversal
readfile("/var/www/files/" . $name);

$url = $_POST['url'];
$ch = curl_init();
// expect: php.ssrf
curl_setopt($ch, CURLOPT_URL, $url);

$q = $_GET['q'];
// expect: php.xss.reflected
echo "Results for " . $q;

$next = $_GET['next'];
// expect: php.open-redirect
header("Location: " . $next);

$data = $_COOKIE['prefs'];
// expect: php.deserialization
$prefs = unserialize($data);

// expect: php.extract-user-data
extract($_POST);

$key = $_GET['k'];
// expect: php.session.tainted-key
$_SESSION[$key] = true;

Route::get('/ping/{target}', function ($target) {
    // expect: php.injection.os-command
    system("ping -c 1 " . $target);
});
