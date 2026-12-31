use std::env;
use reqwest::header::{self, HeaderMap, HeaderValue};

fn main() {
    // expect: rust.untrusted-process-input
    let me = std::env::current_exe().unwrap();
    // expect: rust.untrusted-process-input
    let dir = env::temp_dir();
    // expect: rust.weak-hash
    let digest = md5::compute(b"data");
    // expect: rust.weak-hash
    let mut h = sha1::Sha1::new();
    let client = reqwest::Client::builder()
        // expect: rust.tls-verification-off
        .danger_accept_invalid_certs(true)
        .build();
    // expect: rust.tls-verification-off
    builder.set_verify(SslVerifyMode::NONE);
    let mut headers = HeaderMap::new();
    let token = HeaderValue::from_str("Bearer abc").unwrap();
    // expect: rust.secret-header-not-sensitive
    headers.insert(header::AUTHORIZATION, token);
    // expect: rust.unsafe-block
    let n = unsafe { *ptr };
}
