from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.db import IntegrityError, DatabaseError
from .forms import TaskForm
from .models import Task
from django.utils import timezone
from django.contrib.auth.decorators import login_required


def home(request):
    return render(request, "home.html")


def signup(request):
    if request.method == "GET":
        return render(request, "signup.html", {"form": UserCreationForm})

    username = request.POST.get("username", "").strip()
    password1 = request.POST.get("password1", "")
    password2 = request.POST.get("password2", "")

    if not username or not password1 or not password2:
        return render(
            request,
            "signup.html",
            {"form": UserCreationForm, "error": "Complete todos los campos."},
        )

    if password1 != password2:
        return render(
            request,
            "signup.html",
            {"form": UserCreationForm, "error": "Las contraseñas no coinciden."},
        )

    try:
        user = User.objects.create_user(username=username, password=password1)
        login(request, user)
        return redirect("tasks")
    except IntegrityError:
        return render(
            request,
            "signup.html",
            {"form": UserCreationForm, "error": "Ese nombre de usuario ya existe."},
        )
    except DatabaseError as exc:
        return render(
            request,
            "signup.html",
            {"form": UserCreationForm, "error": f"Error de base de datos: {exc}"},
        )


@login_required
def tasks(request):
    tasks_list = Task.objects.filter(user=request.user, datecompleted__isnull=True)
    return render(request, "tasks.html", {"tasks": tasks_list, "tipopagina": "Tareas Pendientes"})


@login_required
def tasks_completed(request):
    tasks_list = Task.objects.filter(user=request.user, datecompleted__isnull=False).order_by("-datecompleted")
    return render(request, "tasks.html", {"tasks": tasks_list, "tipopagina": "Tareas completadas"})


@login_required
def create_task(request):
    if request.method == "GET":
        return render(request, "create_task.html", {"form": TaskForm})

    form = TaskForm(request.POST)
    if form.is_valid():
        new_task = form.save(commit=False)
        new_task.user = request.user
        new_task.save()
        return redirect("tasks")

    return render(
        request,
        "create_task.html",
        {"form": form, "error": "Ingrese tipos de datos correctos."},
    )


@login_required
def task_detail(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    if request.method == "GET":
        form = TaskForm(instance=task)
        return render(request, "task_detail.html", {"task": task, "form": form})

    form = TaskForm(request.POST, instance=task)
    if form.is_valid():
        form.save()
        return redirect("tasks")

    return render(
        request,
        "task_detail.html",
        {"task": task, "form": form, "error": "Error al actualizar la tarea."},
    )


@login_required
def complete_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    if request.method == "POST":
        task.datecompleted = timezone.now()
        task.save()
        return redirect("tasks")
    return redirect("task_detail", task_id=task.id)


@login_required
def delete_task(request, task_id):
    task = get_object_or_404(Task, pk=task_id, user=request.user)
    if request.method == "POST":
        task.delete()
        return redirect("tasks")
    return redirect("task_detail", task_id=task.id)


def signout(request):
    logout(request)
    return redirect("home")


def signin(request):
    if request.method == "GET":
        return render(request, "signin.html", {"form": AuthenticationForm})

    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "")

    try:
        user = authenticate(request, username=username, password=password)
    except DatabaseError as exc:
        return render(
            request,
            "signin.html",
            {"form": AuthenticationForm, "error": f"Error de base de datos: {exc}"},
        )

    if user is None:
        return render(
            request,
            "signin.html",
            {"form": AuthenticationForm, "error": "Usuario o contraseña incorrectos."},
        )

    login(request, user)
    return redirect("tasks")