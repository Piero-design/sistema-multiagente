-- Base read grants come from 00_agent_roles.sql. Limit writes to the fields used by G4.
-- Apply after 003_g4_audits_actions.sql and 004_g4_programa_responsables_envio.sql.
GRANT UPDATE (progress, status, closed_at) ON demo.core_auditactionplan TO agente_g4;
GRANT UPDATE (updated_at) ON demo.g4_action_context TO agente_g4;
GRANT INSERT ON demo.g4_action_history, demo.g4_notice_batch, demo.g4_notice TO agente_g4;
GRANT UPDATE (status, sent_at, error) ON demo.g4_notice TO agente_g4;
GRANT SELECT ON demo.g4_action_history, demo.g4_notice_batch, demo.g4_notice,
    demo.g4_audit_context, demo.g4_action_context, demo.g4_finding_context,
    demo.g4_audit_program, demo.g4_responsible TO agente_g4;
GRANT USAGE ON SEQUENCE demo.g4_action_history_id_seq, demo.g4_notice_id_seq TO agente_g4;
-- Other Group B agents may read the G4 history (dashboards/indicators), never write it.
GRANT SELECT ON demo.g4_audit_program, demo.g4_responsible, demo.g4_audit_context,
    demo.g4_finding_context, demo.g4_action_context, demo.g4_action_history
    TO agente_g1, agente_g2, agente_g3, agente_g7, agente_g8;
