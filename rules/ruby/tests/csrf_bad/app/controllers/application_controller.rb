# expect: ruby.rails.csrf-protection-missing
class ApplicationController < ActionController::Base
  before_action :authenticated
end
