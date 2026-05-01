"""Initialize database: create tables, insert initial data, create views."""
from app import app
from models import db, User, Item, Orders
from datetime import date

INITIAL_USERS = [
    {'user_id': 'u001', 'user_name': '张三', 'phone': '13800138001', 'password': 'admin123', 'role': 'admin'},
    {'user_id': 'u002', 'user_name': '李四', 'phone': '13800138002', 'password': 'user123', 'role': 'user'},
    {'user_id': 'u003', 'user_name': '王五', 'phone': '13800138003', 'password': 'user123', 'role': 'user'},
    {'user_id': 'u004', 'user_name': '赵六', 'phone': '13800138004', 'password': 'user123', 'role': 'user'},
    {'user_id': 'u005', 'user_name': '孙七', 'phone': None, 'password': 'user123', 'role': 'user'},
]

INITIAL_ITEMS = [
    {'item_id': 'i001', 'item_name': 'Python编程书', 'category': '图书', 'price': 25.0, 'status': 1, 'seller_id': 'u001'},
    {'item_id': 'i002', 'item_name': '台灯', 'category': '生活用品', 'price': 35.0, 'status': 1, 'seller_id': 'u002'},
    {'item_id': 'i003', 'item_name': '篮球', 'category': '体育用品', 'price': 45.0, 'status': 0, 'seller_id': 'u001'},
    {'item_id': 'i004', 'item_name': '计算器', 'category': '电子产品', 'price': 30.0, 'status': 0, 'seller_id': 'u003'},
    {'item_id': 'i005', 'item_name': '收纳盒', 'category': '生活用品', 'price': 15.0, 'status': 0, 'seller_id': 'u004'},
    {'item_id': 'i006', 'item_name': '数学分析教材', 'category': '图书', 'price': 20.0, 'status': 0, 'seller_id': 'u002'},
    {'item_id': 'i007', 'item_name': '充电宝', 'category': '电子产品', 'price': 55.0, 'status': 0, 'seller_id': 'u001'},
    {'item_id': 'i008', 'item_name': '瑜伽垫', 'category': '体育用品', 'price': 28.0, 'status': 0, 'seller_id': 'u005'},
    {'item_id': 'i009', 'item_name': '水杯', 'category': '生活用品', 'price': 18.0, 'status': 0, 'seller_id': 'u003'},
]

INITIAL_ORDERS = [
    {'order_id': 'od001', 'item_id': 'i001', 'buyer_id': 'u002', 'order_date': date(2024, 1, 15)},
    {'order_id': 'od002', 'item_id': 'i002', 'buyer_id': 'u003', 'order_date': date(2024, 2, 20)},
]

VIEWS_SQL = [
    """
    DROP VIEW IF EXISTS sold_items_view
    """,
    """
    CREATE VIEW sold_items_view AS
    SELECT i.item_id, i.item_name AS item_name, o.buyer_id
    FROM item i
    JOIN orders o ON i.item_id = o.item_id
    WHERE i.status = 1
    """,
    """
    DROP VIEW IF EXISTS unsold_items_view
    """,
    """
    CREATE VIEW unsold_items_view AS
    SELECT item_id, item_name, category, price, seller_id
    FROM item
    WHERE status = 0
    """,
]


def init_all():
    with app.app_context():
        db.create_all()  # 仅在表不存在时创建

        if User.query.first() is not None:
            print("Database already initialized, skip seeding.")
            print(f"  Users: {User.query.count()}")
            print(f"  Items: {Item.query.count()}")
            print(f"  Orders: {Orders.query.count()}")
            return

        for u in INITIAL_USERS:
            password = u.pop('password')
            role = u.pop('role')
            user = User(**u)
            user.set_password(password)
            user.role = role
            db.session.add(user)
        for i in INITIAL_ITEMS:
            db.session.add(Item(**i))
        for o in INITIAL_ORDERS:
            db.session.add(Orders(**o))
        db.session.commit()

        for sql in VIEWS_SQL:
            db.session.execute(db.text(sql))
        db.session.commit()

        print("Database initialized successfully.")
        print(f"  Users: {User.query.count()}")
        print(f"  Items: {Item.query.count()}")
        print(f"  Orders: {Orders.query.count()}")


def reset_db():
    """重置数据库（清空所有数据并重新初始化）"""
    from sqlalchemy import text as sa_text
    with app.app_context():
        db.drop_all()
        db.create_all()

        for u in INITIAL_USERS:
            password = u.pop('password')
            role = u.pop('role')
            user = User(**u)
            user.set_password(password)
            user.role = role
            db.session.add(user)
        for i in INITIAL_ITEMS:
            db.session.add(Item(**i))
        for o in INITIAL_ORDERS:
            db.session.add(Orders(**o))
        db.session.commit()

        for sql in VIEWS_SQL:
            db.session.execute(db.text(sql))
        db.session.commit()

        print("Database reset successfully.")
        print(f"  Users: {User.query.count()}")
        print(f"  Items: {Item.query.count()}")
        print(f"  Orders: {Orders.query.count()}")


if __name__ == '__main__':
    init_all()
