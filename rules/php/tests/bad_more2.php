<?php
$user = $_GET['user'];
$doc = new DOMDocument();
$doc->load('users.xml');
$xp = new DOMXPath($doc);
// expect: php.injection.xpath
$rows = $xp->query("//user[name='" . $user . "']");

$loader = new Twig_Loader_String();
$twig = new Twig_Environment($loader);
// expect: php.ssti.twig
echo $twig->render($_POST['tpl'], array());

// expect: php.crypto.ecb-mode
$c = openssl_encrypt($data, 'aes-128-ecb', $key);

// expect: php.crypto.constant-key-or-iv
define('ENC_KEY', 'fixed-demo-key-1234');

$id = mysqli_real_escape_string($db, $_GET['id']);
// expect: php.sql.escaped-but-unquoted
$q = "SELECT name FROM users WHERE id = $id;";
$res = mysqli_query($db, $q);
while ($row = mysqli_fetch_assoc($res)) {
    // expect: php.xss.stored-rows
    echo "<div>" . $row['comment'] . "</div>";
}
