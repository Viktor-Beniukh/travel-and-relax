from django.shortcuts import render


def custom_404(request, exception=None):
    context = {
        "title": "Travel & Relax - Not Found(404)",
        "page_name": "Not Found(404)",
    }
    return render(
        request=request,
        template_name="404.html",
        status=404,
        context=context
    )


def custom_500(request, exception=None):
    context = {
        "title": "Travel & Relax - Server Error(500)",
        "page_name": "Server Error(500)",
    }
    return render(
        request=request,
        template_name="500.html",
        status=500,
        context=context
    )
