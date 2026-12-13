from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("opportunities", "0001_initial")]
    operations = [
        migrations.RunSQL(
            """
            CREATE FUNCTION opportunities_guard_generation() RETURNS trigger LANGUAGE plpgsql AS $$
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
            CREATE TRIGGER opportunities_pin BEFORE INSERT OR UPDATE ON opportunities_generation
            FOR EACH ROW EXECUTE FUNCTION opportunities_guard_generation();
            CREATE FUNCTION opportunities_guard_review() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF TG_OP = 'UPDATE' OR NEW.status NOT IN ('new', 'reviewed', 'dismissed')
                    OR NOT EXISTS (
                        SELECT 1 FROM opportunities_generation g
                        WHERE g.id = NEW.generation_id AND g.actor_id = NEW.actor_id
                          AND g.state = 'complete' AND g.evidence->'findings'
                            @> jsonb_build_array(jsonb_build_object('id', NEW.finding))
                    ) THEN
                    RAISE EXCEPTION 'Invalid finding review' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
            CREATE TRIGGER opportunities_review_log BEFORE INSERT OR UPDATE ON opportunities_review
            FOR EACH ROW EXECUTE FUNCTION opportunities_guard_review();
            """,
            """
            DROP TRIGGER opportunities_review_log ON opportunities_review;
            DROP FUNCTION opportunities_guard_review();
            DROP TRIGGER opportunities_pin ON opportunities_generation;
            DROP FUNCTION opportunities_guard_generation();
            """,
        ),
    ]
