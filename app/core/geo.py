from sqlalchemy import func


def haversine_km(col_lat, col_lng, lat: float, lng: float):
    return (
        6371.0 * func.acos(
            func.cos(func.radians(lat))
            * func.cos(func.radians(col_lat))
            * func.cos(func.radians(col_lng) - func.radians(lng))
            + func.sin(func.radians(lat)) * func.sin(func.radians(col_lat))
        )
    )
