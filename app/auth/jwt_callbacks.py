from app.auth.repository import is_jti_blocklisted


def register(jwt):
    @jwt.token_in_blocklist_loader
    def check_blocklist(jwt_header, jwt_payload):
        return is_jti_blocklisted(jwt_payload["jti"])
