from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .empresa import Empresa
from .proyecto import Proyecto
from .tarea import Tarea
from .agenda import Agenda
from .git_integration import GitRepository, GitIssue