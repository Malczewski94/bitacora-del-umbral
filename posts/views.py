from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from .forms import PostForm
from .models import Post


def post_list(request):
    """Filtro el queryset antes de paginar y conservo los filtros en el contexto."""
    posts = Post.objects.select_related("author").all()
    query = request.GET.get("q", "").strip()[:200]
    category = request.GET.get("categoria", "")
    if query:
        posts = posts.filter(Q(title__icontains=query) | Q(content__icontains=query))
    if category in dict(Post.Category.choices):
        posts = posts.filter(category=category)
    else:
        category = ""
    page = Paginator(posts, 6).get_page(request.GET.get("page"))
    return render(
        request,
        "posts/list.html",
        {
            "page_obj": page,
            "query": query,
            "category": category,
            "categories": Post.Category.choices,
        },
    )


def post_detail(request, slug):
    """Resuelvo el slug con su autor en una única consulta."""
    post = get_object_or_404(Post.objects.select_related("author"), slug=slug)
    return render(request, "posts/detail.html", {"post": post})


@login_required
def post_create(request):
    """Vinculo la publicación a la sesión; descarto cualquier autor enviado por el cliente."""
    form = PostForm(
        data=request.POST if request.method == "POST" else None,
        files=request.FILES if request.method == "POST" else None,
    )
    if request.method == "POST" and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Publiqué mi entrada correctamente.")
        return redirect(post)
    return render(
        request,
        "posts/form.html",
        {"form": form, "title": "Escribo una nueva historia"},
    )


@login_required
def post_update(request, slug):
    """Restrinjo la consulta al autor antes de construir el formulario de edición."""
    post = get_object_or_404(Post, slug=slug, author=request.user)
    form = PostForm(
        data=request.POST if request.method == "POST" else None,
        files=request.FILES if request.method == "POST" else None,
        instance=post,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Guardé los cambios de mi publicación.")
        return redirect(post)
    return render(
        request,
        "posts/form.html",
        {"form": form, "title": "Edito mi publicación", "post": post},
    )


@login_required
def post_delete(request, slug):
    """Muestro la confirmación por GET y ejecuto la baja únicamente por POST."""
    post = get_object_or_404(Post, slug=slug, author=request.user)
    if request.method == "POST":
        post.delete()
        messages.success(request, "Eliminé mi publicación.")
        return redirect("posts:list")
    return render(request, "posts/delete.html", {"post": post})


def about(request):
    """Renderizo la presentación editorial del blog."""
    return render(request, "posts/about.html")
