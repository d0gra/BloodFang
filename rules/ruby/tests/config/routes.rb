Rails.application.routes.draw do
  # expect: ruby.rails.routes
  match ':controller(/:action(/:id(.:format)))', via: :all
end
