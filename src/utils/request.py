from flask import request


def get_json_data() -> dict:
    return request.get_json() or {}
