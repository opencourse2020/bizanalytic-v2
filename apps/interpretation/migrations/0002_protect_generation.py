from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("interpretation", "0001_initial")]
    operations = [
        migrations.RunSQL(
            """
            CREATE FUNCTION interpretation_guard_generation() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF TG_OP = 'UPDATE' AND (OLD.state = 'complete' OR
                    (OLD.workspace_id, OLD.actor_id, OLD.analysis_id, OLD.pins, OLD.signature)
                    IS DISTINCT FROM
                    (NEW.workspace_id, NEW.actor_id, NEW.analysis_id, NEW.pins, NEW.signature)) THEN
                    RAISE EXCEPTION 'Immutable opportunity request' USING ERRCODE = '23514';
                END IF;
                IF NOT EXISTS (
                    SELECT 1 FROM analytics_analyticalrun a
                    JOIN ingestion_datasetversion v ON v.id = a.version_id
                    JOIN ingestion_dataset d ON d.id = v.dataset_id
                    WHERE a.id = NEW.analysis_id AND a.workspace_id = NEW.workspace_id
                      AND d.workspace_id = NEW.workspace_id AND a.actor_id = NEW.actor_id
                      AND a.state = 'complete' AND v.state = 'ready'
                ) THEN
                    RAISE EXCEPTION 'Invalid analytical authority' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
            CREATE TRIGGER interpretation_pin BEFORE INSERT OR UPDATE ON interpretation_interpretation
            FOR EACH ROW EXECUTE FUNCTION interpretation_guard_generation();
            """,
            """
            DROP TRIGGER interpretation_pin ON interpretation_interpretation;
            DROP FUNCTION interpretation_guard_generation();
            """,
        ),
    ]
