-- Object History table
CREATE TABLE ddl_audit_log (
    id BIGSERIAL PRIMARY KEY,
    event_time TIMESTAMP DEFAULT current_timestamp,
    username TEXT,
    command_tag TEXT,
    object_type TEXT,
    schema_name TEXT,
    object_name TEXT,
	client_ip inet,
	object_definition TEXT
);

-- Object Last Modified date
CREATE TABLE ddl_objects_last_modified (
    object_type TEXT,
    schema_name TEXT,
    object_name TEXT,
    last_modified TIMESTAMP,
    last_command TEXT,
    username TEXT,
	client_ip inet,
    PRIMARY KEY (object_type, schema_name, object_name)
);


CREATE OR REPLACE FUNCTION public.log_ddl_changes()
    RETURNS event_trigger
    LANGUAGE 'plpgsql'
    COST 100
    VOLATILE NOT LEAKPROOF
AS $BODY$
DECLARE 
	v_sql TEXT;
BEGIN
	SELECT query
	INTO v_sql
	FROM pg_stat_activity
	WHERE pid = pg_backend_pid();
	
    -- ✅ Insert history (audit)
    INSERT INTO ddl_audit_log (username, command_tag, object_type, schema_name, object_name, ddl_statement, client_ip)
    SELECT  session_user, tg_tag, t.object_type, COALESCE(t.schema_name, 'N/A'), t.object_identity, v_sql, inet_client_addr()
    FROM (
			SELECT object_type, schema_name, object_identity,
				ROW_NUMBER() OVER (PARTITION BY object_identity, tg_tag ORDER BY object_identity) rn
			FROM pg_event_trigger_ddl_commands()
			WHERE object_type IN ('table','function','procedure','view','type')
				AND NOT (schema_name LIKE 'pg_temp%'
					    OR object_identity LIKE 'pg_temp.%'
					    OR object_identity LIKE '%pg_temp%'
					)
				AND object_identity NOT LIKE 'public.log_ddl_changes(%'
				AND object_identity NOT LIKE 'public.get_object_definition(%'
				AND object_identity NOT LIKE 'public.pg_get_tabledef(%'
    ) t
    WHERE rn = 1;
 

    -- ✅ Upsert latest table (SSMS style)
    INSERT INTO ddl_objects_last_modified (object_type, schema_name, object_name, last_modified, last_command, ddl_statement, username, client_ip)
    SELECT t.object_type, COALESCE(t.schema_name, 'N/A'), t.object_identity, CURRENT_TIMESTAMP, tg_tag, v_sql, session_user, inet_client_addr()
    FROM (
			SELECT object_type, schema_name, object_identity,
				ROW_NUMBER() OVER (PARTITION BY object_identity, tg_tag ORDER BY object_identity) rn
			FROM pg_event_trigger_ddl_commands()
			WHERE object_type IN ('table','function','procedure','view','type')
				AND NOT (schema_name LIKE 'pg_temp%'
					    OR object_identity LIKE 'pg_temp.%'
					    OR object_identity LIKE '%pg_temp%'
					)
    ) t
    WHERE rn = 1
    ON CONFLICT (object_type, schema_name, object_name)
	DO UPDATE SET
	    last_modified = EXCLUDED.last_modified,
	    last_command  = EXCLUDED.last_command,
		ddl_statement = EXCLUDED.ddl_statement,
	    username      = EXCLUDED.username,
		client_ip     = EXCLUDED.client_ip;
END;
$BODY$;


-- trigger to update objects track
CREATE EVENT TRIGGER ddl_audit_trigger
ON ddl_command_end
EXECUTE FUNCTION log_ddl_changes();


-- DROP TABLE public.ddl_audit_log;
-- DROP TABLE public.ddl_objects_last_modified;
-- DROP EVENT TRIGGER ddl_audit_trigger;
-- DROP FUNCTION log_ddl_changes() CASCADE;

-- SELECT evtname FROM pg_event_trigger;

SELECT schema_name
FROM information_schema.schemata
WHERE schema_name NOT IN ('pg_catalog', 'information_schema')
  AND schema_name NOT LIKE 'pg_toast%'
  AND schema_name NOT LIKE 'pg_temp%'
ORDER BY schema_name;

-- Ip address
ALTER TABLE ddl_audit_log
ADD COLUMN ddl_statement TEXT;

ALTER TABLE ddl_objects_last_modified
ADD COLUMN ddl_statement TEXT;
