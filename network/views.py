from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponse, HttpResponseRedirect,JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from .models import User,Post
from django.core.paginator import Paginator


def index(request):
    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        if not content:
            return redirect("index")
        Post.objects.create(
            author=request.user,
            content=content
        )
        return redirect("index")
    posts = Post.objects.all().order_by("-created_at")
    paginator = Paginator(posts, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "network/index.html", {
    "posts": page_obj,
    "page_obj": page_obj
    })

def login_view(request):
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")
    

def profile(request, user_name):
    profile_user = get_object_or_404(User, username=user_name)
    posts = Post.objects.filter(author=profile_user).order_by("-created_at")
    if request.user.is_authenticated:
        is_following = profile_user in request.user.following.all()
    else:
        is_following= False
    return render(request,"network/profile.html",{
        "profile_user": profile_user,
        "posts": posts,
        "is_following": is_following})

def follow(request, user_name):
    if not request.user.is_authenticated:
        return redirect("login")
    if request.method == "POST":
        profile_user = get_object_or_404(User, username=user_name)
        if profile_user != request.user:
            if profile_user in request.user.following.all():
                request.user.following.remove(profile_user)
            else:
                request.user.following.add(profile_user)
    return redirect("profile", user_name=user_name)

def following(request):
    if not request.user.is_authenticated:
        return redirect("login")
    following_users = request.user.following.all()
    posts = Post.objects.filter(author__in=following_users).order_by("-created_at")
    return render(request, "network/following.html", {
        "posts": posts
    })

def like(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=403)
    post = get_object_or_404(Post, id=post_id)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return JsonResponse({
    "likes": post.likes.count(),
    "is_liked": request.user in post.likes.all()
    })

def edit_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.user != post.author:
        return JsonResponse({"error": "Not allowed"}, status=403)
    if request.method == "POST":
        content = request.POST.get("content", "").strip()
        if not content:
            return JsonResponse({"error": "Content cannot be empty"}, status=400)
        post.content = content
        post.save()
        return JsonResponse({
            "content": post.content
        })
    return JsonResponse({
        "content": post.content
    })