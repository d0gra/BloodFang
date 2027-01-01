# expect: ruby.rails.csrf-protection-missing
class ApplicationController < ActionController::Base
  before_action :authenticated
  # protect_from_forgery with: :exception
end
