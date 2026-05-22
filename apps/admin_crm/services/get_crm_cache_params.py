from urllib.parse import urlencode


def build_crm_cache_params(request):
    params = request.GET.dict()

    return urlencode(sorted(params.items()))
