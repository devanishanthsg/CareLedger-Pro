"""${message}"""

from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade():
    ${upgrades if upgrades else "pass"}


def downgrade():
    if op.get_bind().exec_driver_sql("SELECT DATABASE()").scalar_one() != "careledger_pro_test":
        raise RuntimeError("Disposable schema required")
    ${downgrades if downgrades else "pass"}
