from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('Category_Module', '0001_initial'),
    ]

    operations = [
        # Remove models from Django state only — tables are preserved
        # because Blog_Module now owns them with the same db_table.
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.RemoveField(model_name='post', name='author'),
                migrations.RemoveField(model_name='post', name='category'),
                migrations.RemoveField(model_name='post', name='tags'),
                migrations.RemoveField(model_name='comment', name='parent'),
                migrations.RemoveField(model_name='comment', name='post'),
                migrations.RemoveField(model_name='comment', name='user'),
                migrations.DeleteModel(name='Comment'),
                migrations.DeleteModel(name='Post'),
                migrations.DeleteModel(name='Tag'),
            ],
            database_operations=[],
        ),
    ]
