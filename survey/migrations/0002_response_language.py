from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("survey", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="response",
            name="language",
            field=models.CharField(blank=True, default="", max_length=2,
                                   help_text="Language the survey was answered in: en, sn or nd"),
        ),
    ]
