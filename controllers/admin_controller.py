from flask import Blueprint, render_template
from flask_login import login_required, current_user

admin_bp = Blueprint('admin', __name__, url_prefix='/admin', template_folder='../templates')


def admin_required():
    if not current_user.is_authenticated or not current_user.is_admin:
        # Simple guard; templates/handlers assume LoginManager handles redirects
        from flask import abort
        abort(403)


@admin_bp.route('/')
@login_required
def index():
    admin_required()
    # You can expand this context with stats, quick links, etc.
    return render_template('admin/index.html')
