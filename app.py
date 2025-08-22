from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret"  # replace for production
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///maktaba.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# init extensions
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def seed_users():
    """Create demo users on first run."""
    if User.query.count() == 0:
        pw_hash = generate_password_hash("password123")
        demo_users = [
            User(username="aee_reader",   password=pw_hash, role="Reader"),
            User(username="bee_librarian",password=pw_hash, role="Librarian"),
            User(username="cee_admin",    password=pw_hash, role="Admin"),
        ]
        db.session.add_all(demo_users)
        db.session.commit()

@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for(f"{current_user.role.lower()}_dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for(f"{user.role.lower()}_dashboard"))
        flash("Invalid username or password", "error")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out.")
    return redirect(url_for("login"))

# ---- Simple role guard ----
def role_required(role):
    from functools import wraps
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated or current_user.role != role:
                flash("Unauthorized.", "error")
                return redirect(url_for("login"))
            return fn(*args, **kwargs)
        return wrapper
    return decorator

# ---- Dashboards (role-specific) ----
@app.route("/reader")
@login_required
@role_required("Reader")
def reader_dashboard():
    return render_template("dashboard_reader.html")

@app.route("/librarian")
@login_required
@role_required("Librarian")
def librarian_dashboard():
    return render_template("dashboard_librarian.html")

@app.route("/admin")
@login_required
@role_required("Admin")
def admin_dashboard():
    return render_template("dashboard_admin.html")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_users()
    app.run(debug=True)
