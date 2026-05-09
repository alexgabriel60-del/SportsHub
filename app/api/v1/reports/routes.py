from apiflask import APIBlueprint, Schema
from apiflask.fields import Integer, String
from apiflask.validators import Length, OneOf, Range
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.core.errors import NotFoundError
from app.core.pagination import paginate_response
from app.core.security import require_roles
from app.extensions import db
from app.models.report import Report

bp = APIBlueprint("reports", __name__, tag="Reports")


class ReportCreateSchema(Schema):
    target_type = String(required=True, validate=OneOf(["user", "venue", "team"]))
    target_id = String(required=True)
    reason = String(required=True, validate=Length(min=5, max=255))
    description = String(validate=Length(max=2000))


class ReportResolveSchema(Schema):
    status = String(required=True, validate=OneOf(["reviewing", "resolved", "dismissed"]))
    resolution_notes = String(validate=Length(max=2000))


class ReportQuerySchema(Schema):
    status = String(load_default=None)
    page = Integer(load_default=1)
    per_page = Integer(load_default=20, validate=Range(min=1, max=100))


def _pub(r):
    return {
        "id": str(r.id), "reporter_id": str(r.reporter_id),
        "target_type": r.target_type, "target_id": str(r.target_id),
        "reason": r.reason, "description": r.description,
        "status": r.status, "resolution_notes": r.resolution_notes,
        "created_at": r.created_at.isoformat() if r.created_at else None,
    }


@bp.post("")
@bp.input(ReportCreateSchema)
@jwt_required()
@bp.doc(summary="Submit a report")
def create_report(json_data):
    import uuid
    user_id = get_jwt_identity()
    r = Report(
        reporter_id=user_id,
        target_type=json_data["target_type"],
        target_id=uuid.UUID(json_data["target_id"]),
        reason=json_data["reason"],
        description=json_data.get("description"),
        created_by_id=user_id,
    )
    db.session.add(r)
    db.session.commit()
    return _pub(r), 201


@bp.get("")
@bp.input(ReportQuerySchema, location="query")
@jwt_required()
@require_roles("admin")
@bp.doc(summary="List reports (admin only)")
def list_reports(query_data):
    q = db.session.query(Report)
    if query_data.get("status"):
        q = q.filter(Report.status == query_data["status"])
    total = q.count()
    page = query_data["page"]
    per_page = query_data["per_page"]
    items = q.order_by(Report.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
    return paginate_response(items=[_pub(r) for r in items], page=page, per_page=per_page, total=total)


@bp.patch("/<uuid:report_id>")
@bp.input(ReportResolveSchema)
@jwt_required()
@require_roles("admin")
@bp.doc(summary="Resolve or update a report (admin only)")
def resolve_report(report_id, json_data):
    r = db.session.get(Report, report_id)
    if not r:
        raise NotFoundError("Report not found")
    r.status = json_data["status"]
    if json_data.get("resolution_notes"):
        r.resolution_notes = json_data["resolution_notes"]
    db.session.commit()
    return _pub(r)
