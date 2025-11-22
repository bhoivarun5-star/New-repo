from django.db import models

class ATSCheck(models.Model):
    resume_text = models.TextField()
    job_description = models.TextField()
    score = models.IntegerField()
    feedback = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Score: {self.score}% at {self.created_at}"
