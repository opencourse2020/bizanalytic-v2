from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("analytics", "0001_initial")]
    operations = [
        migrations.RunSQL(
            """
            CREATE FUNCTION analytics_guard_run() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF TG_OP = 'UPDATE' AND (
                    OLD.state = 'complete' OR
                    (NEW.workspace_id, NEW.actor_id, NEW.version_id, NEW.signature, NEW.context)
                    IS DISTINCT FROM
                    (OLD.workspace_id, OLD.actor_id, OLD.version_id, OLD.signature, OLD.context)
                ) THEN
                    RAISE EXCEPTION 'Immutable analytical evidence or request' USING ERRCODE = '23514';
                END IF;
                IF NOT EXISTS (
                    SELECT 1 FROM ingestion_datasetversion v
                    JOIN ingestion_dataset d ON d.id = v.dataset_id
                    JOIN workspaces_workspace w ON w.id = d.workspace_id
                    WHERE v.id = NEW.version_id AND d.workspace_id = NEW.workspace_id
                      AND w.owner_id = NEW.actor_id
                ) THEN
                    RAISE EXCEPTION 'Invalid analytical scope' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
            CREATE TRIGGER analytics_guard BEFORE INSERT OR UPDATE ON analytics_analyticalrun
            FOR EACH ROW EXECUTE FUNCTION analytics_guard_run();
            """,
            """
            DROP TRIGGER analytics_guard ON analytics_analyticalrun;
            DROP FUNCTION analytics_guard_run();
            """,
        ),
    ]
