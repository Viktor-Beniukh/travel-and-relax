from django.core.cache import cache


class CacheService:
    FRONTEND = "frontend"
    CRM = "crm"

    @staticmethod
    def key(domain, entity, version, *args):
        return f"{domain}:{entity}:v{version}:{':'.join(map(str, args))}"

    @staticmethod
    def normalize(value):
        return value or "all"


def get_version(key: str):
    return cache.get(key, 1)


def bump_version(key: str):
    if cache.get(key) is None:
        cache.set(key, 1)
    else:
        cache.incr(key)
