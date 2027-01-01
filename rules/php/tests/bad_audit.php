<?php
// expect: php.exec.dynamic
eval($template);
// expect: php.exec.command
system("convert " . $src . " out.png");
// expect: php.file.non-literal
include($module);
// expect: php.unserialize
$obj = unserialize($cached);
// expect: php.crypto.weak-hash
$sig = md5($payload);
// expect: php.crypto.md5-password
$stored = md5($password);
// expect: php.crypto.mcrypt
$ct = mcrypt_encrypt(MCRYPT_RIJNDAEL_128, $key, $data, MCRYPT_MODE_CBC, $iv);
// expect: php.crypto.static-iv
$ct2 = openssl_encrypt($data, "aes-256-cbc", $key, 0, "1234567890123456");
// expect: php.crypto.decrypt-unchecked
openssl_decrypt($ct2, "aes-256-cbc", $key, 0, $iv);
// expect: php.crypto.loose-hash-compare
if (md5($given) == $expected) { login(); }
// expect: php.crypto.base-convert-precision
$token = base_convert(bin2hex(random_bytes(16)), 16, 36);
// expect: php.tls.curl-verify-off
curl_setopt($ch, CURLOPT_SSL_VERIFYPEER, false);
// expect: php.transport.ftp
$f = ftp_connect("files.example.com");
// expect: php.ldap.anonymous-bind
$ok = ldap_bind($conn, $dn);
// expect: php.info.phpinfo
phpinfo();
// expect: php.cors.permissive
header("Access-Control-Allow-Origin: *");
// expect: php.redirect.request-uri
header("Location: " . $_SERVER['REQUEST_URI']);
// expect: php.laravel.debug-on
putenv("APP_DEBUG=true");

class Post extends Model {
    // expect: php.laravel.mass-assignment
    protected $guarded = [];
}

// expect: php.symfony.csrf-disabled
$form = $this->createForm(TaskType::class, $task, ['csrf_protection' => false]);
// expect: php.redirect.non-literal
return $this->redirect($next);
// expect: php.wordpress.unauthenticated-ajax
add_action('wp_ajax_nopriv_export_users', 'export_users');
// expect: php.wordpress.weak-authorization
if (is_admin()) { delete_option('site_key'); }
// expect: php.wordpress.nonce-not-enforced
check_ajax_referer('save', 'nonce', false);
// expect: php.sql.string-built
$rows = $wpdb->get_results("SELECT * FROM wp_users WHERE ID = " . $uid);
// expect: php.exec.backtick
$listing = `ls -l $dir`;
