from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'user'
    user_id = db.Column(db.String(20), primary_key=True)
    user_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(256), nullable=False, default='')
    role = db.Column(db.String(20), nullable=False, default='user')

    items = db.relationship('Item', backref='seller', lazy=True)
    orders = db.relationship('Orders', backref='buyer', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        return self.role == 'admin'

    def __repr__(self):
        return f'<User {self.user_id} {self.user_name}>'


class Item(db.Model):
    __tablename__ = 'item'
    item_id = db.Column(db.String(20), primary_key=True)
    item_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Float, nullable=False)
    status = db.Column(db.Integer, default=0, nullable=False)
    seller_id = db.Column(db.String(20), db.ForeignKey('user.user_id'), nullable=False)

    def __repr__(self):
        return f'<Item {self.item_id} {self.item_name}>'


class Orders(db.Model):
    __tablename__ = 'orders'
    order_id = db.Column(db.String(20), primary_key=True)
    item_id = db.Column(db.String(20), db.ForeignKey('item.item_id'), nullable=False, unique=True)
    buyer_id = db.Column(db.String(20), db.ForeignKey('user.user_id'), nullable=False)
    order_date = db.Column(db.Date, nullable=False)

    item = db.relationship('Item', backref='order', lazy=True)

    def __repr__(self):
        return f'<Order {self.order_id}>'
