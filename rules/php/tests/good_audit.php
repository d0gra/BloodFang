<?php
require_once __DIR__ . "/vendor/autoload.php";
$obj = json_decode($cached, true);
$sig = hash_hmac('sha256', $payload, $key);
$hash = password_hash($password, PASSWORD_DEFAULT);
$iv = random_bytes(16);
$ct2 = openssl_encrypt($data, "aes-256-gcm", $key, 0, $iv, $tag);
$pt = openssl_decrypt($ct2, "aes-256-gcm", $key, 0, $iv, $tag);
if (hash_equals($expected, hash_hmac('sha256', $given, $key))) { login(); }
$token = bin2hex(random_bytes(16));
curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, true);
$ok = ldap_bind($conn, $dn, $password);
header("Access-Control-Allow-Origin: https://app.example.com");

class Post extends Model {
    protected $fillable = ['title', 'body'];
}

return $this->redirect($this->generateUrl('home'));
add_action('wp_ajax_export_users', 'export_users');
if (current_user_can('manage_options')) { delete_option('site_key'); }
check_ajax_referer('save', 'nonce');
$rows = $wpdb->get_results($wpdb->prepare("SELECT * FROM wp_users WHERE ID = %d", $uid));
$query = "SELECT * FROM `users` WHERE user = '$user'";
$greeting = "<pre>Hello {$name}</pre>";
