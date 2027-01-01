use sha2::{Digest, Sha256};
use reqwest::header::{self, HeaderMap, HeaderValue};

fn main() {
    let name = "report";
    let mut h = Sha256::new();
    let client = reqwest::Client::builder()
        .danger_accept_invalid_certs(false)
        .build();
    builder.set_verify(SslVerifyMode::PEER);
    let mut headers = HeaderMap::new();
    let mut token = HeaderValue::from_str("Bearer abc").unwrap();
    token.set_sensitive(true);
    headers.insert(header::AUTHORIZATION, token);
    let unsafe_name = "not a block";
}
