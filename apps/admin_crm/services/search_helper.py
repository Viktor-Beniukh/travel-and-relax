def get_search_query(request, param="search"):
    return request.GET.get(param, "")
