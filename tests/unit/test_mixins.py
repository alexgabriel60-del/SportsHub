from app.models._base import SoftDeleteMixin


def test_softdelete_sets_deleted_at():
    # Column descriptor only resolves on mapped models; set instance attr manually
    m = object.__new__(SoftDeleteMixin)
    m.deleted_at = None
    assert m.is_deleted is False
    m.soft_delete()
    assert m.deleted_at is not None
    assert m.is_deleted is True
