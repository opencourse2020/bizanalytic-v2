from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("commerce", "0005_reconciliation")]

    operations = [
        migrations.RunSQL(
            """
            CREATE FUNCTION commerce_delivery_guard() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF (TG_OP = 'UPDATE' AND (
                    NEW.analysis_id <> OLD.analysis_id OR NEW.kind <> OLD.kind OR
                    (OLD.state = 'complete' AND NEW IS DISTINCT FROM OLD)))
                OR (NEW.report_id IS NOT NULL AND NOT EXISTS (
                    SELECT 1 FROM reports_report r
                    WHERE r.id = NEW.report_id AND r.analysis_id = NEW.analysis_id
                    AND r.kind = NEW.kind AND (
                        EXISTS (SELECT 1 FROM commerce_purchase p
                                WHERE p.report_id = r.id AND p.paid_intent IS NOT NULL)
                        OR EXISTS (SELECT 1 FROM commerce_diagnosticuse d
                                   WHERE d.report_id = r.id))))
                THEN
                    RAISE EXCEPTION 'Inconsistent commercial delivery' USING ERRCODE='23514';
                END IF;
                RETURN NEW;
            END $$;
            CREATE TRIGGER commerce_delivery_guard BEFORE INSERT OR UPDATE ON commerce_delivery
            FOR EACH ROW EXECUTE FUNCTION commerce_delivery_guard();
            """,
            """
            DROP TRIGGER commerce_delivery_guard ON commerce_delivery;
            DROP FUNCTION commerce_delivery_guard();
            """,
        ),
    ]
