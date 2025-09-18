# Table Tap Django 项目

这是一个基于 Django 开发的 Web 应用。

## 🚀 运行方法

1. 克隆仓库：
   git clone https://github.com/Lialiu828/Table_tab_coffee.git
   cd Table_tab_coffee

2. 创建虚拟环境并安装依赖：
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

3. 运行数据库迁移：
   python3 manage.py migrate

4. 启动开发服务器：
   python3 manage.py runserver

5. 浏览器访问：
   http://127.0.0.1:8000/

English Version

Clone the repository:

git clone https://github.com/Lialiu828/Table_tab_coffee.git
cd Table_tab_coffee


Create a virtual environment & install dependencies:

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt


Apply database migrations:

python3 manage.py migrate


Start the development server:

python3 manage.py runserver


Open in browser:

http://127.0.0.1:8000/

注意事项 | Notes

本项目仅用于学习与演示，不适合直接用于生产环境。

This project is for learning/demo purposes only, not for production use.

如需登录后台，请先创建超级用户：
To access the admin panel, create a superuser:

python3 manage.py createsuperuser
