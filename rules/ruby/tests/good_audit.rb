sig = OpenSSL::HMAC.hexdigest("SHA256", key, payload)
stored = BCrypt::Password.create(password)
key = OpenSSL::PKey::RSA.generate(3072)
http.verify_mode = OpenSSL::SSL::VERIFY_PEER
system("convert", src, "out.png")
obj = JSON.parse(blob)
token = JWT.encode({ user: u.id }, Rails.application.credentials.jwt_key, "HS256")
html = sanitize(comment.body)
user = User.new(user_params)
order = current_user.orders.find(params[:id])
validates :email, format: { with: /\A[a-z]+@example\.com\z/ }
link_to "Docs", docs_url, target: "_blank", rel: "noopener noreferrer"
ratio = total / count

class ApplicationController < ActionController::Base
  protect_from_forgery with: :exception
end
