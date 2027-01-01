# expect: ruby.crypto.weak-hash
sig = Digest::MD5.hexdigest(payload)
# expect: ruby.crypto.md5-password
stored = Digest::SHA1.hexdigest(password)
# expect: ruby.crypto.rsa-key
key = OpenSSL::PKey::RSA.generate(1024)
# expect: ruby.tls.verify-none
http.verify_mode = OpenSSL::SSL::VERIFY_NONE
# expect: ruby.exec.dynamic
out = `convert #{src} out.png`
# expect: ruby.deserialization.unsafe-load
obj = Marshal.load(blob)
# expect: ruby.jwt.insecure
token = JWT.encode(payload, "secret", "HS256")
# expect: ruby.jwt.payload-secret
token2 = JWT.encode({ user: u.id, password: u.password }, key, "HS256")
# expect: ruby.xss.unescaped
html = comment.body.html_safe
# expect: ruby.rails.mass-assignment
user = User.new(params[:user])
# expect: ruby.rails.unscoped-find
order = Order.find(params[:id])
# expect: ruby.rails.filter-gaps
validates :email, format: { with: /^[a-z]+@example\.com$/ }
# expect: ruby.rails.reverse-tabnabbing
link_to "Docs", docs_url, target: "_blank"
# expect: ruby.divide-by-zero
ratio = total / 0

class AdminController < ApplicationController
  # expect: ruby.rails.csrf-off
  skip_forgery_protection
end

def email_ok(email)
  # expect: ruby.redos
  pattern = /^([a-z0-9_.-]+)@(([a-z0-9-]+\.)+)[a-z]{2,4}$/
  email =~ pattern
end
