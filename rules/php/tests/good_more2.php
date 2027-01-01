<?php
$ext = strtolower(pathinfo($_FILES['file']['name'], PATHINFO_EXTENSION));
if (in_array($ext, array('jpg', 'png'))) {
    move_uploaded_file($_FILES['file']['tmp_name'], "uploads/" . bin2hex(random_bytes(8)) . "." . $ext);
}
$sid = bin2hex(random_bytes(16));
setcookie("session", $sid);
$id = intval($_GET['id']);
$q = "SELECT name FROM users WHERE id = '" . mysqli_real_escape_string($db, $_GET['id']) . "'";
$c = openssl_encrypt($data, 'aes-256-gcm', $key, 0, $iv, $tag);
$res = mysqli_query($db, $q);
while ($row = mysqli_fetch_assoc($res)) {
    echo "<div>" . htmlspecialchars($row['comment']) . "</div>";
    fputcsv($out, array_map(function ($v) { return ltrim($v, "=+-@"); }, $row));
}
