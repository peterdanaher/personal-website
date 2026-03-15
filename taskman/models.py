from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

class TaskList(models.Model):
    title = models.CharField("List Title", max_length=100)
    desc = models.TextField("List Description", blank=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="task_lists",
    )

    class Meta:
        unique_together = ("user", "title")
        ordering = ["title"]

    def __str__(self):
        return self.title

class Task(models.Model):
    title = models.CharField("Task Title", max_length=100)
    desc = models.TextField("Task Description", blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    completed = models.BooleanField(default=False)
    archived = models.BooleanField(default=False)
    starred = models.BooleanField(default=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks",
    )
    task_list = models.ForeignKey(
        TaskList,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="tasks",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subtasks"
    )

    class Meta:
        ordering = ["-starred", "completed", "due_date", "title"]

    @property
    def effective_task_list(self):
        if self.parent is not None:
            return self.parent.effective_task_list()
        return self.task_list

    def __str__(self):
        return self.title

    def clean(self):
        ancestor = self.parent
        while ancestor is not None:
            if ancestor == self:
                raise ValidationError("A task cannot be an ancestor of itself")
            ancestor = ancestor.parent
        
        if self.parent and self.parent.user != self.user:
            raise ValidationError("A subtask must belong to the same user as its parent")
        
        if self.parent and self.task_list is not None:
            raise ValidationError("A subtask cannot directly belong to a list")
        
        if self.task_list and self.task_list.user != self.user:
            raise ValidationError("The selected task list does not belong to this user.")

    def save(self, *args, **kwargs):
        if self.parent is None and self.task_list is None:
            self.task_list = TaskList.objects.get(user=self.user, title="My Tasks")
        self.full_clean()
        super().save(*args, **kwargs)