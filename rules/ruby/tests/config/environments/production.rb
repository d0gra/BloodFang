Rails.application.configure do
  # expect: ruby.rails.insecure-config
  config.consider_all_requests_local = true
  # expect: ruby.rails.insecure-config
  config.force_ssl = false
end
