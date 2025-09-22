from django.db import models

class DailyData(models.Model):
    group_key = models.IntegerField()
    data_key = models.IntegerField()  # <-- Nouveau champ
    valeur1 = models.IntegerField()
    valeur2 = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Groupe {self.group_key} - Data {self.data_key}"