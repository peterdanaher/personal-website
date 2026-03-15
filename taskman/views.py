from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render
from django.views import View
from django.views.generic import ListView
from django.http import HttpResponse

from .models import TaskList, Task

# Create your views here.

class IndexView(LoginRequiredMixin, ListView):
    template_name = "taskman/index.html"
    context_object_name = "starred_tasks"

    def get_queryset(self):
        return Task.objects.filter(user=self.request.user, starred=True)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["user_task_lists"] = TaskList.objects.filter(user=self.request.user)
        return context
    
class IndexView2(View):
    pass