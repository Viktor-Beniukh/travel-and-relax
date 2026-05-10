import json


def normalize_stripe_object(obj):
    if isinstance(obj, dict):
        return obj
    return json.loads(json.dumps(obj, default=str))
