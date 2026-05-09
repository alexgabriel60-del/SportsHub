import math


def paginate_response(*, items, page: int, per_page: int, total: int) -> dict:
    pages = math.ceil(total / per_page) if per_page else 0
    return {
        "items": items,
        "page": page,
        "per_page": per_page,
        "total": total,
        "pages": pages,
    }


def parse_page_args(args, default_per_page: int = 20, max_per_page: int = 100):
    page = max(1, int(args.get("page", 1)))
    per_page = min(max_per_page, max(1, int(args.get("per_page", default_per_page))))
    return page, per_page
