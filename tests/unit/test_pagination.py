from app.core.pagination import paginate_response


def test_paginate_shape():
    items = [{"id": i} for i in range(1, 21)]
    out = paginate_response(items=items, page=2, per_page=20, total=137)
    assert out == {
        "items": items,
        "page": 2,
        "per_page": 20,
        "total": 137,
        "pages": 7,
    }
