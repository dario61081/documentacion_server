from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .empresa import Empresa
from .proyecto import Proyecto
from .tarea import Tarea
from .agenda import Agenda
from .git_integration import GitRepository, GitIssue
from .facturacion import Factura, ItemFactura
from .usuario import Usuario, Rol, Permiso
from .documentacion import Documento, CategoriaDocumento, Tag, VersionDocumento, ComentarioDocumento