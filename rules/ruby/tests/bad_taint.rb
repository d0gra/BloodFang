class UsersController < ApplicationController
  def search
    name = params[:name]
    # expect: ruby.injection.sql
    @users = User.where("name = '#{name}'")
  end

  def ping
    host = params[:host]
    # expect: ruby.injection.os-command
    system("ping -c 1 #{host}")
  end

  def run
    # expect: ruby.injection.code
    result = Calculator.send(params[:op], 1, 2)
  end

  def download
    # expect: ruby.path-traversal
    send_file "/srv/files/#{params[:file]}"
  end

  def fetch
    url = params[:url]
    # expect: ruby.ssrf
    body = Net::HTTP.get(URI(url))
  end

  def back
    # expect: ruby.open-redirect
    redirect_to params[:return_to]
  end

  def preview
    # expect: ruby.xss
    render inline: params[:template]
  end

  def restore
    data = cookies[:state]
    # expect: ruby.deserialization
    state = Marshal.load(Base64.decode64(data))
  end

  def filter
    # expect: ruby.regex.dos
    re = Regexp.new(params[:pattern])
  end

  def prefs
    # expect: ruby.session.tainted-key
    session[params[:key]] = true
  end

  def audit
    # expect: ruby.logging.params
    Rails.logger.info(params)
  end
end

def handler(event:, context:)
  # expect: ruby.injection.sql
  DB.run("DELETE FROM jobs WHERE id = #{event['id']}")
end
