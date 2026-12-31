<?php
$host = escapeshellarg($_GET['host']);
$out = shell_exec("ping -c 1 " . $host);

$id = intval($_GET['id']);
$res = mysqli_query($conn, "SELECT * FROM users WHERE id = $id");

$stmt = $pdo->prepare("SELECT * FROM users WHERE email = ?");
$stmt->execute([$_POST['email']]);

$pages = ['home' => 'home.php', 'about' => 'about.php'];
include($pages['home']);

$name = basename($_GET['file']);
readfile("/var/www/files/" . $name);

$q = $_GET['q'];
echo "Results for " . htmlspecialchars($q, ENT_QUOTES, 'UTF-8');

header("Location: /dashboard");

$prefs = json_decode($_COOKIE['prefs'], true);

$_SESSION['user_id'] = $user->id;
