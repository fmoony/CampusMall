"""一键启动：自动初始化数据库并启动 Web 服务。

    python run.py          # 正常启动（首次自动建表并插入初始数据）
    python run.py --reset  # 清空数据库重新初始化后启动
"""
import sys
import os
from app import app
from config import Config


def ensure_mysql_database():
    """如果使用 MySQL，自动创建数据库（如果不存在）"""
    uri = Config.SQLALCHEMY_DATABASE_URI
    if 'mysql' not in uri and 'pymysql' not in uri:
        return  # SQLite，无需创建数据库

    import pymysql
    # 从连接串中解析参数: mysql+pymysql://user:pass@host:port/dbname
    # 简化为去掉 +pymysql 部分
    clean = uri.split('+pymysql://', 1)
    if len(clean) != 2:
        return
    user_pass, rest = clean[1].split('@', 1)
    user, pwd = user_pass.split(':') if ':' in user_pass else (user_pass, '')
    host_port, db_name = rest.rsplit('/', 1)
    host = host_port.split(':')[0] if ':' in host_port else host_port

    conn = pymysql.connect(host=host, user=user, password=pwd, charset='utf8mb4')
    try:
        with conn.cursor() as c:
            c.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4")
        print(f"MySQL database '{db_name}' ready.")
    finally:
        conn.close()


if __name__ == '__main__':
    ensure_mysql_database()

    from init_db import init_all, reset_db
    if '--reset' in sys.argv:
        print("Resetting database...")
        reset_db()
    else:
        init_all()

    print("Starting web server...")
    print("Visit http://127.0.0.1:5000")
    app.run(debug=True)
