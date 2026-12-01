
import os
from functools import wraps

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash,abort
)

from dotenv import load_dotenv
from models import db, User,Ticket
from ai_service import summarize_ticket as generate_ticket_summary
from ai_service import suggest_ticket_category
from ai_service import suggest_ticket_priority
from ai_service import generate_support_response

load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is missing from .env")

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///flodesk.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


# Get currently logged-in user
def get_current_user():
    user_id = session.get("user_id")

    if user_id is None:
        return None

    return db.session.get(User, user_id)


# Protect pages that require login
def login_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if get_current_user() is None:
            flash("Please log in first.", "error")
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper

# Protect administrator-only pages

def admin_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        user = get_current_user()

        if user is None:
            flash("Please log in first.", "error")
            return redirect(url_for("login"))

        if user.role != "admin":
            flash("You are not authorized to access this page.", "error")
            return redirect(url_for("dashboard"))

        return route_function(*args, **kwargs)

    return wrapper



@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return {
        "application": "FloDesk",
        "status": "running"
    }


# Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("This email is already registered.", "error")
            return redirect(url_for("register"))

        new_user = User(
            name=name,
            email=email,
            role="customer"
        )

        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash("Account created successfully! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


# Login

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):

            session.clear()
            session["user_id"] = user.id

            if user.role == "admin":
                return redirect(url_for("admin_dashboard"))

            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "error")

    return render_template("login.html")


# Customer dashboard

@app.route("/dashboard")
@login_required
def dashboard():

    user = get_current_user()

    tickets = Ticket.query.filter_by(
        user_id=user.id
    ).order_by(Ticket.created_at.desc()).all()

    total_tickets = len(tickets)

    open_tickets = sum(
        1 for ticket in tickets
        if ticket.status == "Open"
    )

    resolved_tickets = sum(
        1 for ticket in tickets
        if ticket.status == "Resolved"
    )

    return render_template(
        "customer_dashboard.html",
        user=user,
        tickets=tickets,
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        resolved_tickets=resolved_tickets
    )

@app.route("/tickets/new", methods=["GET", "POST"])
@login_required
def create_ticket():

    user = get_current_user()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "Medium")

        allowed_categories = [
            "Payment",
            "Account",
            "Technical",
            "Delivery",
            "Other"
        ]

        allowed_priorities = ["Low", "Medium", "High"]

        if not title or not description:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("create_ticket"))

        if len(title) > 150 or len(description) > 5000:
            flash("Your title or description is too long.", "error")
            return redirect(url_for("create_ticket"))

        if category not in allowed_categories:
            flash("Please select a valid category.", "error")
            return redirect(url_for("create_ticket"))

        if priority not in allowed_priorities:
            flash("Please select a valid priority.", "error")
            return redirect(url_for("create_ticket"))

        ticket = Ticket(
            title=title,
            category=category,
            description=description,
            priority=priority,
            user_id=user.id
        )

        db.session.add(ticket)
        db.session.commit()

        flash(
            f"Ticket {ticket.ticket_number} created successfully!",
            "success"
        )

        return redirect(url_for("dashboard"))

    return render_template("create_ticket.html")

# View individual ticket details

@app.route("/tickets/<int:ticket_id>")
@login_required
def ticket_details(ticket_id):

    user = get_current_user()

    ticket = Ticket.query.filter_by(
        id=ticket_id,
        user_id=user.id
    ).first_or_404()

    return render_template(
        "ticket_details.html",
        ticket=ticket
    )


# AI TICKET SUMMARIZATION

@app.route("/admin/tickets/<int:ticket_id>/summarize", methods=["POST"])
@admin_required
def summarize_ticket_route(ticket_id):

    ticket = Ticket.query.get_or_404(ticket_id)

    try:
        summary = generate_ticket_summary(ticket.description)

        return render_template(
            "ai_summary.html",
            ticket=ticket,
            summary=summary
        )

    except Exception as error:
        app.logger.exception("AI ticket summarization failed")

        return render_template(
            "ai_summary.html",
            ticket=ticket,
            summary=None,
            error="Unable to generate a summary right now. Please try again."
        )

# AI TICKET CATEGORY RECOMMENDATION

@app.route("/admin/tickets/<int:ticket_id>/categorize", methods=["POST"])
@admin_required
def categorize_ticket_route(ticket_id):

    ticket = Ticket.query.get_or_404(ticket_id)

    try:
        category = suggest_ticket_category(ticket.description)

        return render_template(
            "ai_category.html",
            ticket=ticket,
            category=category
        )

    except Exception:
        app.logger.exception("AI category recommendation failed")

        return render_template(
            "ai_category.html",
            ticket=ticket,
            category=None,
            error="Unable to recommend a category right now."
        )

# AI TICKET PRIORITY RECOMMENDATION

@app.route("/admin/tickets/<int:ticket_id>/prioritize", methods=["POST"])
@admin_required
def prioritize_ticket_route(ticket_id):

    ticket = Ticket.query.get_or_404(ticket_id)

    try:
        priority = suggest_ticket_priority(ticket.description)

        return render_template(
            "ai_priority.html",
            ticket=ticket,
            priority=priority
        )

    except Exception:
        app.logger.exception("AI priority recommendation failed")

        return render_template(
            "ai_priority.html",
            ticket=ticket,
            priority=None,
            error="Unable to recommend a priority right now."
        )
# AI SUPPORT RESPONSE DRAFTING

@app.route("/admin/tickets/<int:ticket_id>/draft-response", methods=["POST"])
@admin_required
def draft_response_route(ticket_id):

    ticket = Ticket.query.get_or_404(ticket_id)

    try:
        draft = generate_support_response(
            ticket.title,
            ticket.description,
            ticket.category,
            ticket.priority
        )

        return render_template(
            "ai_response.html",
            ticket=ticket,
            draft=draft
        )

    except Exception:
        app.logger.exception("AI response generation failed")

        return render_template(
            "ai_response.html",
            ticket=ticket,
            draft=None,
            error="Unable to generate a response right now. Please try again."
        )


# ADMIN DASHBOARD

@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():

    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip()

    query = Ticket.query.join(User)

    if search:
        term = f"%{search}%"

        query = query.filter(
            db.or_(
                Ticket.title.ilike(term),
                Ticket.description.ilike(term),
                User.name.ilike(term),
                User.email.ilike(term)
            )
        )

    allowed_statuses = [
        "Open",
        "In Progress",
        "Resolved"
    ]

    if status_filter in allowed_statuses:
        query = query.filter(
            Ticket.status == status_filter
        )

    tickets = query.order_by(
        Ticket.created_at.desc()
    ).all()

    all_tickets = Ticket.query.all()

    total_tickets = len(all_tickets)

    open_tickets = sum(
        1 for ticket in all_tickets
        if ticket.status == "Open"
    )

    in_progress_tickets = sum(
        1 for ticket in all_tickets
        if ticket.status == "In Progress"
    )

    resolved_tickets = sum(
        1 for ticket in all_tickets
        if ticket.status == "Resolved"
    )

    return render_template(
        "admin_dashboard.html",
        tickets=tickets,
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        in_progress_tickets=in_progress_tickets,
        resolved_tickets=resolved_tickets,
        search=search,
        status_filter=status_filter
    )


# UPDATE TICKET STATUS AND PRIORITY

@app.route("/admin/tickets/<int:ticket_id>/update", methods=["POST"])
@admin_required
def update_ticket(ticket_id):

    ticket = db.session.get(Ticket, ticket_id)

    if ticket is None:
        abort(404)

    new_status = request.form.get("status", "")
    new_priority = request.form.get("priority", "")

    allowed_statuses = [
        "Open",
        "In Progress",
        "Resolved"
    ]

    allowed_priorities = [
        "Low",
        "Medium",
        "High"
    ]

    if (
        new_status not in allowed_statuses
        or new_priority not in allowed_priorities
    ):
        flash("Invalid ticket status or priority.", "error")
        return redirect(url_for("admin_dashboard"))

    ticket.status = new_status
    ticket.priority = new_priority

    db.session.commit()

    flash(
        f"{ticket.ticket_number} updated successfully.",
        "success"
    )

    return redirect(url_for("admin_dashboard"))



# Logout
@app.route("/logout")
@login_required
def logout():

    session.clear()

    flash("You have logged out successfully.", "success")

    return redirect(url_for("login"))


# Create database tables
# Create database tables and bootstrap admin
with app.app_context():
    db.create_all()

    admin_name = os.getenv("ADMIN_NAME", "").strip()
    admin_email = os.getenv("ADMIN_EMAIL", "").strip().lower()
    admin_password = os.getenv("ADMIN_PASSWORD", "")

    if admin_name and admin_email and admin_password:

        if len(admin_password) < 12:
            raise RuntimeError("Admin password must be at least 12 characters.")

        existing_admin = User.query.filter_by(email=admin_email).first()

        if existing_admin is None:
            admin = User(
                name=admin_name,
                email=admin_email,
                role="admin"
            )
            admin.set_password(admin_password)

            db.session.add(admin)
            db.session.commit()

            app.logger.info("Initial admin account created.")

        elif existing_admin.role != "admin":
            raise RuntimeError(
                "Admin email already belongs to a customer account."
            )


if __name__ == "__main__":
    from waitress import serve

    port = int(os.environ.get("PORT", 5000))
    serve(app, host="0.0.0.0", port=port)