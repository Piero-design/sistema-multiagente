-- Base read grants come from 00_agent_roles.sql. Limit writes to the fields used by G4.
GRANT UPDATE (progress, status, closed_at) ON demo.core_auditactionplan TO agente_g4;
GRANT UPDATE (updated_at) ON demo.g4_action_context TO agente_g4;
GRANT INSERT ON demo.g4_action_history, demo.g4_notice_batch, demo.g4_notice TO agente_g4;
GRANT SELECT ON demo.g4_action_history, demo.g4_notice_batch, demo.g4_notice,
    demo.g4_audit_context, demo.g4_action_context, demo.g4_finding_context TO agente_g4;
GRANT USAGE ON SEQUENCE demo.g4_action_history_id_seq, demo.g4_notice_id_seq TO agente_g4;
