from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("reports", "0001_initial"),
        ("interpretation", "0002_protect_generation"),
    ]
    operations = [
        migrations.RunSQL(
            """
            CREATE FUNCTION reports_guard_snapshot() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF TG_OP = 'UPDATE' THEN
                    RAISE EXCEPTION 'Report snapshots are immutable' USING ERRCODE = '23514';
                END IF;
                IF NOT EXISTS (
                    SELECT 1 FROM analytics_analyticalrun a
                    JOIN ingestion_datasetversion v ON v.id = a.version_id
                    JOIN ingestion_dataset d ON d.id = v.dataset_id
                    WHERE a.id = NEW.analysis_id AND a.workspace_id = NEW.workspace_id
                    AND d.workspace_id = NEW.workspace_id AND a.actor_id = NEW.actor_id
                    AND a.state = 'complete' AND v.state = 'ready'
                ) OR (
                    NEW.interpretation_id IS NOT NULL AND NOT EXISTS (
                        SELECT 1 FROM interpretation_interpretation i
                        WHERE i.id = NEW.interpretation_id AND i.workspace_id = NEW.workspace_id
                        AND i.actor_id = NEW.actor_id AND i.analysis_id = NEW.analysis_id
                        AND i.state = 'complete'
                    )
                ) THEN
                    RAISE EXCEPTION 'Invalid report source' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
            CREATE TRIGGER reports_snapshot BEFORE INSERT OR UPDATE ON reports_report
            FOR EACH ROW EXECUTE FUNCTION reports_guard_snapshot();
            """,
            """
            DROP TRIGGER reports_snapshot ON reports_report;
            DROP FUNCTION reports_guard_snapshot();
            """,
        ),
    ]
