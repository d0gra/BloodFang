class UsersController < ApplicationController
  def search
    @users = User.where(name: params[:name])
    @more = User.where("name = ?", params[:name])
  end

  def ping
    system("ping", "-c", "1", params[:host].to_s)
  end

  def show
    @user = User.find(params[:id].to_i)
  end

  def download
    send_file File.join("/srv/files", File.basename(params[:file]))
  end

  def back
    redirect_to root_path
  end

  def restore
    state = JSON.parse(cookies[:state])
  end

  def filter
    re = Regexp.new(Regexp.escape(params[:pattern]))
  end
end
