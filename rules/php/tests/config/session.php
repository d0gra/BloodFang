<?php
return [
    'driver' => env('SESSION_DRIVER', 'file'),
    // expect: php.laravel.session-cookie-config
    'http_only' => false,
    // expect: php.laravel.session-cookie-config
    'secure' => env('SESSION_SECURE_COOKIE'),
];
