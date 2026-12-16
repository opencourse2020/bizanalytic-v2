from django.db import migrations

# Commercial identity and ownership must survive ORM bulk updates and support inspection.
SQL = """
CREATE FUNCTION commerce_purchase_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF NOT EXISTS (SELECT 1 FROM analytics_analyticalrun a
   JOIN ingestion_datasetversion v ON v.id=a.version_id
   JOIN ingestion_dataset d ON d.id=v.dataset_id
   WHERE a.id=NEW.analysis_id AND v.id=NEW.version_id AND
   d.workspace_id=NEW.workspace_id AND a.workspace_id=NEW.workspace_id)
 OR (NEW.report_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM reports_report r WHERE
     r.id=NEW.report_id AND r.analysis_id=NEW.analysis_id AND r.workspace_id=NEW.workspace_id AND r.kind='advanced'))
 OR (TG_OP='UPDATE' AND (
   ROW(NEW.workspace_id,NEW.version_id,NEW.analysis_id,NEW.price,NEW.currency,NEW.minor_units)
   IS DISTINCT FROM ROW(OLD.workspace_id,OLD.version_id,OLD.analysis_id,OLD.price,OLD.currency,OLD.minor_units)
   OR (OLD.paid_intent IS NOT NULL AND NEW.paid_intent IS DISTINCT FROM OLD.paid_intent)
   OR (OLD.report_id IS NOT NULL AND NEW.report_id IS DISTINCT FROM OLD.report_id))) THEN
 RAISE EXCEPTION 'Invalid commercial identity or transition' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER commerce_purchase_guard BEFORE INSERT OR UPDATE ON commerce_purchase
FOR EACH ROW EXECUTE FUNCTION commerce_purchase_guard();
CREATE FUNCTION commerce_usage_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP='UPDATE' OR NOT EXISTS (SELECT 1 FROM reports_report r
 JOIN analytics_analyticalrun a ON a.id=r.analysis_id
 WHERE r.id=NEW.report_id AND r.kind='diagnostic' AND r.workspace_id=NEW.workspace_id
 AND a.workspace_id=NEW.workspace_id AND a.version_id=NEW.version_id) THEN
 RAISE EXCEPTION 'Invalid diagnostic scope' USING ERRCODE='23514';
 END IF;
 RETURN NEW;
END $$;
CREATE TRIGGER commerce_usage_guard BEFORE INSERT OR UPDATE ON commerce_diagnosticuse
FOR EACH ROW EXECUTE FUNCTION commerce_usage_guard();
"""


class Migration(migrations.Migration):
    dependencies=[("commerce","0001_initial")]
    operations=[migrations.RunSQL(SQL, """
        DROP TRIGGER commerce_usage_guard ON commerce_diagnosticuse;
        DROP FUNCTION commerce_usage_guard();
        DROP TRIGGER commerce_purchase_guard ON commerce_purchase;
        DROP FUNCTION commerce_purchase_guard();
    """)]
