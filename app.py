from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
from config import Config
from models import db, User, Item, Orders
from sqlalchemy import text, func
from datetime import date

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# ── Auth decorators ─────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('权限不足：仅管理员可执行此操作', 'danger')
            return redirect(request.referrer or url_for('index'))
        return f(*args, **kwargs)
    return decorated

# Inject current_user into all templates
@app.context_processor
def inject_user():
    if 'user_id' in session:
        return {'current_user': {'user_id': session['user_id'],
                                 'user_name': session['user_name'],
                                 'role': session['role']}}
    return {'current_user': None}

# ── Auth routes ─────────────────────────────────────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user_id = request.form['user_id']
        password = request.form['password']
        user = User.query.get(user_id)
        if user and user.check_password(password):
            session['user_id'] = user.user_id
            session['user_name'] = user.user_name
            session['role'] = user.role
            flash(f'欢迎回来，{user.user_name}！', 'success')
            return redirect(url_for('index'))
        flash('用户名或密码错误', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('index'))

# ── Home ──────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    total_items = Item.query.count()
    avg_price = db.session.query(func.avg(Item.price)).scalar() or 0
    category_stats = db.session.query(
        Item.category, func.count(Item.item_id)
    ).group_by(Item.category).all()
    top_seller = db.session.query(
        User.user_name, func.count(Item.item_id)
    ).join(Item, Item.seller_id == User.user_id).group_by(User.user_id).order_by(
        func.count(Item.item_id).desc()
    ).first()
    return render_template('index.html',
        total_items=total_items,
        avg_price=round(avg_price, 2),
        category_stats=category_stats,
        top_seller=top_seller)

# ── Items ─────────────────────────────────────────────────────────────────

@app.route('/items')
def items():
    query_type = request.args.get('q', '')
    results = None
    if query_type == 'unsold':
        results = Item.query.filter_by(status=0).all()
    elif query_type == 'price_gt_30':
        results = Item.query.filter(Item.price > 30).all()
    elif query_type == 'category_life':
        results = Item.query.filter_by(category='生活用品').all()
    elif query_type == 'seller_u001':
        results = Item.query.filter_by(seller_id='u001').all()
    all_items = Item.query.all()
    all_users = User.query.all()
    return render_template('items.html',
        items=all_items, users=all_users,
        query_type=query_type, results=results)

@app.route('/items/add', methods=['POST'])
@admin_required
def add_item():
    item_id = request.form['item_id']
    item_name = request.form['item_name']
    category = request.form['category']
    price = float(request.form['price'])
    seller_id = request.form['seller_id']
    db.session.add(Item(item_id=item_id, item_name=item_name,
        category=category, price=price, status=0, seller_id=seller_id))
    db.session.commit()
    flash('商品添加成功', 'success')
    return redirect(url_for('items'))

@app.route('/items/<item_id>/edit-price', methods=['POST'])
@admin_required
def edit_price(item_id):
    new_price = float(request.form['new_price'])
    item = Item.query.get_or_404(item_id)
    item.price = new_price
    db.session.commit()
    flash(f'商品 {item_id} 价格已修改为 {new_price} 元', 'success')
    return redirect(url_for('items'))

@app.route('/items/<item_id>/delete', methods=['POST'])
@admin_required
def delete_item(item_id):
    item = Item.query.get_or_404(item_id)
    if item.status == 1:
        flash('已售出商品不可删除', 'danger')
    else:
        db.session.delete(item)
        db.session.commit()
        flash(f'商品 {item_id} 已删除', 'success')
    return redirect(url_for('items'))

# ── Users ─────────────────────────────────────────────────────────────────

@app.route('/users')
def users():
    all_users = User.query.all()
    post_counts = db.session.query(
        User.user_name, func.count(Item.item_id)
    ).join(Item, Item.seller_id == User.user_id).group_by(User.user_id).all()
    return render_template('users.html', users=all_users, post_counts=post_counts)

# ── Orders ────────────────────────────────────────────────────────────────

@app.route('/orders')
def orders():
    all_orders = Orders.query.all()
    sold_items = db.session.query(
        Item.item_name, User.user_name
    ).join(Orders, Orders.item_id == Item.item_id).join(
        User, User.user_id == Orders.buyer_id
    ).filter(Item.status == 1).all()
    order_details = db.session.query(
        Item.item_name, User.user_name, Orders.order_date
    ).join(Orders, Orders.item_id == Item.item_id).join(
        User, User.user_id == Orders.buyer_id
    ).all()
    u001_sold = db.session.query(
        Item.item_name, Orders.order_id
    ).join(Orders, Orders.item_id == Item.item_id).filter(
        Item.seller_id == 'u001'
    ).all()
    return render_template('orders.html',
        orders=all_orders, sold_items=sold_items,
        order_details=order_details, u001_sold=u001_sold,
        users=User.query.all(), items=Item.query.filter_by(status=0).all())

# ── Purchase (atomic transaction) ─────────────────────────────────────────

@app.route('/purchase', methods=['POST'])
@login_required
def purchase():
    order_id = request.form['order_id']
    item_id = request.form['item_id']
    buyer_id = request.form['buyer_id']

    # Regular users can only purchase as themselves
    if session.get('role') != 'admin' and buyer_id != session['user_id']:
        flash('您只能以自己的身份购买商品', 'danger')
        return redirect(url_for('orders'))

    item = Item.query.get_or_404(item_id)
    if item.status == 1:
        flash('该商品已售出，无法再次购买', 'danger')
        return redirect(url_for('orders'))

    if item.seller_id == buyer_id:
        flash('不能购买自己发布的商品', 'danger')
        return redirect(url_for('orders'))

    try:
        db.session.execute(text(
            "INSERT INTO orders (order_id, item_id, buyer_id, order_date) "
            "VALUES (:oid, :iid, :bid, :dt)"
        ), {'oid': order_id, 'iid': item_id, 'bid': buyer_id, 'dt': date.today()})
        db.session.execute(text(
            "UPDATE item SET status = 1 WHERE item_id = :iid"
        ), {'iid': item_id})
        db.session.commit()
        flash(f'购买成功，订单号：{order_id}', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'购买失败：{e}', 'danger')

    return redirect(url_for('orders'))

# ── Views ─────────────────────────────────────────────────────────────────

@app.route('/views/sold')
def view_sold():
    results = db.session.execute(text("SELECT * FROM sold_items_view")).fetchall()
    return render_template('views.html', title='已售商品视图', results=results,
        columns=['商品ID', '商品名', '买家ID'])

@app.route('/views/unsold')
def view_unsold():
    results = db.session.execute(text("SELECT * FROM unsold_items_view")).fetchall()
    return render_template('views.html', title='未售商品视图', results=results,
        columns=['商品ID', '商品名', '分类', '价格', '卖家ID'])

# ── Run ───────────────────────────────────────────────────────────────────

application = app  # for WSGI servers (PythonAnywhere, etc.)

if __name__ == '__main__':
    app.run(debug=True)
