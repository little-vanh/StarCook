from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime
import json, os

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'recipes.json')

def load_recipes_data():
    with open(DATA_FILE, encoding='utf-8') as f:
        return json.load(f)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'starcook-secret-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///starcook.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Vui lòng đăng nhập để tiếp tục.'
login_manager.login_message_category = 'warning'

# ─── MODELS ───────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin      = db.Column(db.Boolean, default=False)
    bio           = db.Column(db.Text, default='')
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    recipes       = db.relationship('Recipe', backref='author', lazy=True, cascade='all, delete-orphan')

    def set_password(self, pw):   self.password_hash = generate_password_hash(pw)
    def check_password(self, pw): return check_password_hash(self.password_hash, pw)
    def to_dict(self):
        return {'id': self.id, 'username': self.username, 'email': self.email,
                'bio': self.bio, 'is_admin': self.is_admin,
                'created_at': self.created_at.isoformat()}


class Recipe(db.Model):
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(200), nullable=False)
    description   = db.Column(db.Text, default='')
    region        = db.Column(db.String(100), default='')
    country       = db.Column(db.String(50), default='')
    calories      = db.Column(db.Integer, default=0)
    time          = db.Column(db.String(50), default='')
    servings      = db.Column(db.String(50), default='')
    image         = db.Column(db.String(500), default='')
    video         = db.Column(db.String(300), default='')
    ingredients   = db.Column(db.Text, default='[]')
    steps         = db.Column(db.Text, default='[]')
    is_public     = db.Column(db.Boolean, default=True)
    status        = db.Column(db.String(20), default='approved')  # pending|approved|rejected
    reject_reason = db.Column(db.Text, default='')
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id       = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def get_ingredients(self):
        try: return json.loads(self.ingredients)
        except: return []

    def get_steps(self):
        try: return json.loads(self.steps)
        except: return []

    def to_dict(self, detail=False):
        d = {'id': self.id, 'name': self.name, 'description': self.description,
             'region': self.region, 'country': self.country, 'calories': self.calories,
             'time': self.time, 'servings': self.servings, 'image': self.image,
             'video': self.video, 'is_public': self.is_public, 'status': self.status,
             'author': self.author.username, 'created_at': self.created_at.isoformat()}
        if detail:
            d['ingredients'] = self.get_ingredients()
            d['steps']       = self.get_steps()
        return d


@login_manager.user_loader
def load_user(user_id): return User.query.get(int(user_id))


# ─── SEED ─────────────────────────────────────────────────────────────────────

def init_db():
    with app.app_context():
        db.create_all()
        if not User.query.first():
            admin = User(username='admin', email='admin@starcook.vn', is_admin=True, bio='Quản trị viên StarCook')
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.flush()
            data = load_recipes_data()
            print(f"Đọc {len(data)} món từ data/recipes.json")
            for r in data:
                recipe = Recipe(
                    name=r['name'], description=r['description'],
                    region=r.get('region',''), country=r['country'],
                    calories=r['calories'], time=r['time'], servings=r['servings'],
                    image=r['image'], video=r.get('video',''),
                    ingredients=json.dumps(r['ingredients'], ensure_ascii=False),
                    steps=json.dumps(r['steps'], ensure_ascii=False),
                    status='approved', user_id=admin.id
                )
                db.session.add(recipe)
            db.session.commit()
            print(f"Seeded {len(data)} recipes!")


# ─── HELPERS ──────────────────────────────────────────────────────────────────

COUNTRY_NAMES = {
    'afghanistan':'🇦🇫 Afghanistan','albania':'🇦🇱 Albania','algeria':'🇩🇿 Algeria',
    'andorra':'🇦🇩 Andorra','angola':'🇦🇴 Angola','argentina':'🇦🇷 Argentina',
    'armenia':'🇦🇲 Armenia','australia':'🇦🇺 Australia','austria':'🇦🇹 Austria',
    'bangladesh':'🇧🇩 Bangladesh','belarus':'🇧🇾 Belarus','belgium':'🇧🇪 Belgium',
    'bolivia':'🇧🇴 Bolivia','bosnia':'🇧🇦 Bosnia','botswana':'🇧🇼 Botswana',
    'brazil':'🇧🇷 Brazil','brunei':'🇧🇳 Brunei','bulgaria':'🇧🇬 Bulgaria',
    'cambodia':'🇰🇭 Cambodia','canada':'🇨🇦 Canada','chile':'🇨🇱 Chile',
    'china':'🇨🇳 Trung Quốc','france':'🇫🇷 Pháp','india':'🇮🇳 Ấn Độ',
    'italy':'🇮🇹 Ý','japan':'🇯🇵 Nhật Bản','korea':'🇰🇷 Hàn Quốc',
    'mexico':'🇲🇽 Mexico','singapore':'🇸🇬 Singapore','spain':'🇪🇸 Tây Ban Nha',
    'thailand':'🇹🇭 Thái Lan','turkey':'🇹🇷 Thổ Nhĩ Kỳ','vietnam':'🇻🇳 Việt Nam',
}
COUNTRY_FLAG = {k: v.split()[0] for k, v in COUNTRY_NAMES.items()}


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Bạn không có quyền truy cập trang này.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated


# ─── WEB ROUTES ───────────────────────────────────────────────────────────────

@app.route('/')
def index():
    q       = request.args.get('q', '')
    country = request.args.get('country', '')
    cal_min = request.args.get('cal_min', type=int)
    cal_max = request.args.get('cal_max', type=int)
    quick   = request.args.get('quick', '')

    query = Recipe.query.filter_by(is_public=True, status='approved')
    if q:       query = query.filter(Recipe.name.ilike(f'%{q}%'))
    if country: query = query.filter_by(country=country)
    if cal_min is not None: query = query.filter(Recipe.calories >= cal_min)
    if cal_max is not None: query = query.filter(Recipe.calories <= cal_max)
    if quick == 'low-calorie': query = query.filter(Recipe.calories < 300)
    elif quick == 'healthy':   query = query.filter(Recipe.calories <= 350)

    recipes   = query.order_by(Recipe.created_at.desc()).all()
    total_all = Recipe.query.filter_by(is_public=True, status='approved').count()

    from sqlalchemy import func as sqlfunc
    db_countries = db.session.query(Recipe.country, sqlfunc.count(Recipe.id))\
        .filter_by(is_public=True, status='approved').group_by(Recipe.country)\
        .order_by(Recipe.country).all()
    country_list = [(c, f"{COUNTRY_NAMES.get(c, c.title())} ({n})") for c, n in db_countries if c]

    return render_template('index.html',
        recipes=recipes, total=len(recipes), total_all=total_all,
        country_list=country_list, country_flag=COUNTRY_FLAG,
        q=q, country=country, cal_min=cal_min or '', cal_max=cal_max or '', quick=quick)


@app.route('/recipe/<int:id>')
def recipe_detail(id):
    recipe = Recipe.query.get_or_404(id)
    if recipe.status != 'approved':
        if not current_user.is_authenticated or \
           (current_user.id != recipe.user_id and not current_user.is_admin):
            flash('Công thức này chưa được duyệt hoặc đã bị từ chối.', 'warning')
            return redirect(url_for('index'))
    related = Recipe.query.filter(
        Recipe.country == recipe.country, Recipe.id != recipe.id,
        Recipe.is_public == True, Recipe.status == 'approved').limit(4).all()
    return render_template('recipe/detail.html', recipe=recipe, related=related)


@app.route('/recipe/new', methods=['GET', 'POST'])
@login_required
def recipe_new():
    if request.method == 'POST':
        name = request.form.get('name','').strip()
        if not name:
            flash('Tên món ăn không được để trống.', 'danger')
            return render_template('recipe/form.html', recipe=None)
        ings  = [i.strip() for i in request.form.getlist('ingredients[]') if i.strip()]
        steps = [s.strip() for s in request.form.getlist('steps[]') if s.strip()]
        status = 'approved' if current_user.is_admin else 'pending'
        recipe = Recipe(
            name=name, description=request.form.get('description',''),
            region=request.form.get('region',''),
            country=request.form.get('country','').lower().strip(),
            calories=int(request.form.get('calories') or 0),
            time=request.form.get('time',''), servings=request.form.get('servings',''),
            image=request.form.get('image',''), video=request.form.get('video',''),
            ingredients=json.dumps(ings, ensure_ascii=False),
            steps=json.dumps(steps, ensure_ascii=False),
            is_public=True, status=status, user_id=current_user.id
        )
        db.session.add(recipe)
        db.session.commit()
        if status == 'pending':
            flash('📬 Công thức đã gửi và đang chờ admin duyệt!', 'info')
            return redirect(url_for('profile'))
        flash('🎉 Đã thêm công thức thành công!', 'success')
        return redirect(url_for('recipe_detail', id=recipe.id))
    return render_template('recipe/form.html', recipe=None)


@app.route('/recipe/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def recipe_edit(id):
    recipe = Recipe.query.get_or_404(id)
    if recipe.user_id != current_user.id and not current_user.is_admin:
        flash('Bạn không có quyền chỉnh sửa.', 'danger')
        return redirect(url_for('recipe_detail', id=id))
    if request.method == 'POST':
        recipe.name        = request.form.get('name','').strip()
        recipe.description = request.form.get('description','')
        recipe.region      = request.form.get('region','')
        recipe.country     = request.form.get('country','').lower().strip()
        recipe.calories    = int(request.form.get('calories') or 0)
        recipe.time        = request.form.get('time','')
        recipe.servings    = request.form.get('servings','')
        recipe.image       = request.form.get('image','')
        recipe.video       = request.form.get('video','')
        recipe.ingredients = json.dumps([i.strip() for i in request.form.getlist('ingredients[]') if i.strip()], ensure_ascii=False)
        recipe.steps       = json.dumps([s.strip() for s in request.form.getlist('steps[]') if s.strip()], ensure_ascii=False)
        recipe.updated_at  = datetime.utcnow()
        if not current_user.is_admin and recipe.status == 'rejected':
            recipe.status = 'pending'
            recipe.reject_reason = ''
        db.session.commit()
        flash('✅ Đã cập nhật công thức!', 'success')
        return redirect(url_for('recipe_detail', id=recipe.id))
    return render_template('recipe/form.html', recipe=recipe)


@app.route('/recipe/<int:id>/delete', methods=['POST'])
@login_required
def recipe_delete(id):
    recipe = Recipe.query.get_or_404(id)
    if recipe.user_id != current_user.id and not current_user.is_admin:
        flash('Bạn không có quyền xóa.', 'danger')
        return redirect(url_for('recipe_detail', id=id))
    db.session.delete(recipe)
    db.session.commit()
    flash('🗑️ Đã xóa công thức.', 'info')
    return redirect(url_for('profile'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username','').strip()
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(request.form.get('password','')):
            login_user(user, remember=request.form.get('remember')=='on')
            flash(f'👋 Chào mừng trở lại, {user.username}!', 'success')
            return redirect(request.args.get('next') or url_for('index'))
        flash('Tên đăng nhập hoặc mật khẩu không đúng.', 'danger')
    return render_template('auth/login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username','').strip()
        email    = request.form.get('email','').strip()
        password = request.form.get('password','')
        if password != request.form.get('confirm',''):
            flash('Mật khẩu xác nhận không khớp.', 'danger')
            return render_template('auth/register.html')
        if User.query.filter_by(username=username).first():
            flash('Tên đăng nhập đã tồn tại.', 'danger')
            return render_template('auth/register.html')
        if User.query.filter_by(email=email).first():
            flash('Email đã được sử dụng.', 'danger')
            return render_template('auth/register.html')
        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('🎉 Đăng ký thành công!', 'success')
        return redirect(url_for('index'))
    return render_template('auth/register.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Đã đăng xuất.', 'info')
    return redirect(url_for('index'))


@app.route('/profile')
@login_required
def profile():
    recipes = Recipe.query.filter_by(user_id=current_user.id).order_by(Recipe.created_at.desc()).all()
    return render_template('profile.html', recipes=recipes)


# ─── ADMIN ROUTES ─────────────────────────────────────────────────────────────

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    pending  = Recipe.query.filter_by(status='pending').order_by(Recipe.created_at.asc()).all()
    stats = {
        'approved': Recipe.query.filter_by(status='approved').count(),
        'pending':  len(pending),
        'rejected': Recipe.query.filter_by(status='rejected').count(),
        'users':    User.query.count(),
    }
    return render_template('admin/dashboard.html', pending=pending, stats=stats)


@app.route('/admin/recipe/<int:id>/approve', methods=['POST'])
@login_required
@admin_required
def admin_approve(id):
    recipe = Recipe.query.get_or_404(id)
    recipe.status = 'approved'
    recipe.reject_reason = ''
    db.session.commit()
    flash(f'✅ Đã duyệt: "{recipe.name}"', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/recipe/<int:id>/reject', methods=['POST'])
@login_required
@admin_required
def admin_reject(id):
    recipe = Recipe.query.get_or_404(id)
    recipe.status        = 'rejected'
    recipe.reject_reason = request.form.get('reason','').strip()
    db.session.commit()
    flash(f'❌ Đã từ chối: "{recipe.name}"', 'info')
    return redirect(url_for('admin_dashboard'))


@app.route('/api-docs')
def api_docs():
    return render_template('api_docs.html')


# ─── REST API ─────────────────────────────────────────────────────────────────

@app.route('/api/recipes', methods=['GET'])
def api_recipes():
    page    = request.args.get('page', 1, type=int)
    limit   = request.args.get('limit', 10, type=int)
    q       = request.args.get('q', '')
    country = request.args.get('country', '')
    cal_min = request.args.get('cal_min', type=int)
    cal_max = request.args.get('cal_max', type=int)

    query = Recipe.query.filter_by(is_public=True, status='approved')
    if q:       query = query.filter(Recipe.name.ilike(f'%{q}%'))
    if country: query = query.filter_by(country=country)
    if cal_min is not None: query = query.filter(Recipe.calories >= cal_min)
    if cal_max is not None: query = query.filter(Recipe.calories <= cal_max)

    total = query.count()
    items = query.order_by(Recipe.id).offset((page-1)*limit).limit(limit).all()
    return jsonify({'data': [r.to_dict() for r in items],
                    'pagination': {'page': page, 'limit': limit, 'total': total,
                                   'pages': (total+limit-1)//limit}})


@app.route('/api/recipes/<int:id>', methods=['GET'])
def api_recipe_get(id):
    return jsonify(Recipe.query.get_or_404(id).to_dict(detail=True))


@app.route('/api/recipes', methods=['POST'])
@login_required
def api_recipe_create():
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'error': 'Tên món ăn là bắt buộc'}), 400
    status = 'approved' if current_user.is_admin else 'pending'
    recipe = Recipe(
        name=data['name'], description=data.get('description',''),
        region=data.get('region',''), country=data.get('country','').lower(),
        calories=data.get('calories',0), time=data.get('time',''),
        servings=data.get('servings',''), image=data.get('image',''),
        video=data.get('video',''),
        ingredients=json.dumps(data.get('ingredients',[]), ensure_ascii=False),
        steps=json.dumps(data.get('steps',[]), ensure_ascii=False),
        is_public=True, status=status, user_id=current_user.id
    )
    db.session.add(recipe)
    db.session.commit()
    msg = 'Đã tạo công thức' if status == 'approved' else 'Đang chờ admin duyệt'
    return jsonify({'message': msg, 'recipe': recipe.to_dict(detail=True)}), 201


@app.route('/api/recipes/<int:id>', methods=['PUT'])
@login_required
def api_recipe_update(id):
    recipe = Recipe.query.get_or_404(id)
    if recipe.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': 'Không có quyền'}), 403
    data = request.get_json()
    for field in ['name','description','region','country','calories','time','servings','image','video','is_public']:
        if field in data: setattr(recipe, field, data[field])
    if 'ingredients' in data: recipe.ingredients = json.dumps(data['ingredients'], ensure_ascii=False)
    if 'steps' in data:       recipe.steps = json.dumps(data['steps'], ensure_ascii=False)
    if current_user.is_admin and 'status' in data: recipe.status = data['status']
    recipe.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify(recipe.to_dict(detail=True))


@app.route('/api/recipes/<int:id>', methods=['DELETE'])
@login_required
def api_recipe_delete(id):
    recipe = Recipe.query.get_or_404(id)
    if recipe.user_id != current_user.id and not current_user.is_admin:
        return jsonify({'error': 'Không có quyền'}), 403
    db.session.delete(recipe)
    db.session.commit()
    return jsonify({'message': f'Đã xóa "{recipe.name}"'})


@app.route('/api/admin/pending', methods=['GET'])
@login_required
def api_admin_pending():
    if not current_user.is_admin: return jsonify({'error': 'Không có quyền'}), 403
    recipes = Recipe.query.filter_by(status='pending').order_by(Recipe.created_at.asc()).all()
    return jsonify({'data': [r.to_dict() for r in recipes], 'total': len(recipes)})


@app.route('/api/admin/recipes/<int:id>/approve', methods=['POST'])
@login_required
def api_admin_approve(id):
    if not current_user.is_admin: return jsonify({'error': 'Không có quyền'}), 403
    recipe = Recipe.query.get_or_404(id)
    recipe.status = 'approved'; recipe.reject_reason = ''
    db.session.commit()
    return jsonify({'message': f'Đã duyệt "{recipe.name}"', 'recipe': recipe.to_dict()})


@app.route('/api/admin/recipes/<int:id>/reject', methods=['POST'])
@login_required
def api_admin_reject(id):
    if not current_user.is_admin: return jsonify({'error': 'Không có quyền'}), 403
    recipe = Recipe.query.get_or_404(id)
    data = request.get_json() or {}
    recipe.status = 'rejected'; recipe.reject_reason = data.get('reason','')
    db.session.commit()
    return jsonify({'message': f'Đã từ chối "{recipe.name}"', 'recipe': recipe.to_dict()})


@app.route('/api/auth/login', methods=['POST'])
def api_login():
    data = request.get_json()
    user = User.query.filter_by(username=data.get('username','')).first()
    if user and user.check_password(data.get('password','')):
        login_user(user)
        return jsonify({'message': 'Đăng nhập thành công', 'user': user.to_dict()})
    return jsonify({'error': 'Sai tên đăng nhập hoặc mật khẩu'}), 401


@app.route('/api/auth/register', methods=['POST'])
def api_register():
    data = request.get_json()
    username = data.get('username','').strip()
    email    = data.get('email','').strip()
    password = data.get('password','')
    if not username or not email or not password:
        return jsonify({'error': 'Thiếu thông tin bắt buộc'}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'Tên đăng nhập đã tồn tại'}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email đã được sử dụng'}), 409
    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user); db.session.commit()
    return jsonify({'message': 'Đăng ký thành công', 'user': user.to_dict()}), 201


@app.route('/api/auth/logout', methods=['POST'])
@login_required
def api_logout():
    logout_user()
    return jsonify({'message': 'Đã đăng xuất'})


@app.route('/api/me', methods=['GET'])
@login_required
def api_me():
    return jsonify(current_user.to_dict())


@app.route('/api/stats', methods=['GET'])
def api_stats():
    return jsonify({
        'total_recipes': Recipe.query.filter_by(status='approved').count(),
        'pending':       Recipe.query.filter_by(status='pending').count(),
        'total_users':   User.query.count(),
        'countries':     db.session.query(Recipe.country).filter_by(status='approved').distinct().count()
    })


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
