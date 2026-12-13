from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("ingestion", "0001_initial")]

    operations = [
        migrations.RunSQL(
            "ALTER TABLE ingestion_datasetversion "
            "ADD CONSTRAINT ingestion_version_source_scope FOREIGN KEY (source_id, dataset_id) "
            "REFERENCES ingestion_sourcefile (id, dataset_id)",
            reverse_sql="ALTER TABLE ingestion_datasetversion DROP CONSTRAINT ingestion_version_source_scope",
        ),
    ]
