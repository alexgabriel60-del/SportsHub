from sqlalchemy.orm import Query


def active_only(query: Query, model):
    return query.filter(model.deleted_at.is_(None))
