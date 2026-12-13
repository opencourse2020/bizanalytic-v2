from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("optimization", "0001_initial")]
    operations = [
        migrations.RunSQL(
            """
            CREATE FUNCTION optimization_guard_scenario() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF TG_OP = 'UPDATE' OR NOT EXISTS (
                    SELECT 1 FROM analytics_analyticalrun a
                    JOIN ingestion_datasetversion v ON v.id = a.version_id
                    JOIN ingestion_dataset d ON d.id = v.dataset_id
                    WHERE a.id = NEW.analysis_id AND a.workspace_id = NEW.workspace_id
                      AND d.workspace_id = NEW.workspace_id AND a.actor_id = NEW.actor_id
                      AND a.state = 'complete' AND v.state = 'ready'
                ) THEN
                    RAISE EXCEPTION 'Invalid scenario scope or mutation' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
            CREATE TRIGGER optimization_pin BEFORE INSERT OR UPDATE ON optimization_scenario
            FOR EACH ROW EXECUTE FUNCTION optimization_guard_scenario();
            CREATE FUNCTION optimization_guard_execution() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF OLD.state = 'complete' OR OLD.scenario_id <> NEW.scenario_id THEN
                    RAISE EXCEPTION 'Immutable optimization evidence' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
            CREATE TRIGGER optimization_guard BEFORE UPDATE ON optimization_execution
            FOR EACH ROW EXECUTE FUNCTION optimization_guard_execution();
            """,
            """
            DROP TRIGGER optimization_guard ON optimization_execution;
            DROP FUNCTION optimization_guard_execution();
            DROP TRIGGER optimization_pin ON optimization_scenario;
            DROP FUNCTION optimization_guard_scenario();
            """,
        ),
    ]
