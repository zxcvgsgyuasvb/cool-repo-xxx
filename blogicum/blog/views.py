from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now
from django.views.decorators.http import require_POST

from core.constants import POSTS_BY_PAGE
from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post, User


def published_posts(posts):
    return posts.filter(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    )


def posts_page(request, posts):
    posts = posts.select_related('author', 'category', 'location')
    posts = posts.annotate(comment_count=Count('comments'))
    posts = posts.order_by('-pub_date', '-pk')
    paginator = Paginator(posts, POSTS_BY_PAGE)
    return paginator.get_page(request.GET.get('page'))


def index(request):
    posts = published_posts(Post.objects)
    return render(request, 'blog/index.html', {
        'page_obj': posts_page(request, posts),
    })


def category_posts(request, category_slug):
    if not category_slug:
        return redirect('blog:index')
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    posts = published_posts(category.posts)
    return render(request, 'blog/category.html', {
        'category': category,
        'page_obj': posts_page(request, posts),
    })


def profile(request, username):
    author = get_object_or_404(User, username=username)
    posts = author.posts.all()
    if request.user != author:
        posts = published_posts(posts)
    return render(request, 'blog/profile.html', {
        'profile': author,
        'page_obj': posts_page(request, posts),
    })


@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if form.is_valid():
        user = form.save()
        return redirect('blog:profile', username=user.username)
    return render(request, 'blog/user.html', {'form': form})


def post_detail(request, post_id, form=None):
    posts = Post.objects.select_related('author', 'category', 'location')
    available = published_posts(posts)
    if request.user.is_authenticated:
        available = available | posts.filter(author=request.user)
    post = get_object_or_404(available, pk=post_id)

    if form is None:
        form = CommentForm()
    elif form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', post_id=post_id)

    return render(request, 'blog/detail.html', {
        'post': post,
        'form': form,
        'comments': post.comments.select_related('author'),
    })


@login_required
@require_POST
def add_comment(request, post_id):
    return post_detail(request, post_id, CommentForm(request.POST))


@login_required
def create_post(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


def edit_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(
        request.POST or None, request.FILES or None, instance=post
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post.pk)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id, author=request.user)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    form = PostForm(instance=post)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_comment(request, post_id, comment_id):
    comment = get_object_or_404(
        Comment, pk=comment_id, post_id=post_id, author=request.user
    )
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {
        'comment': comment, 'form': form,
    })


@login_required
def delete_comment(request, post_id, comment_id):
    comment = get_object_or_404(
        Comment, pk=comment_id, post_id=post_id, author=request.user
    )
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
