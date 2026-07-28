"""Pipeline stages for the monthly support report.

Each module is a small, independently testable, side-effect-free function
(except ``email_sender``, whose side effect — sending an email — is the
point). ``monthly_support.orchestrator.ReportPipeline`` composes them into
the full flow; nothing here duplicates logic found elsewhere.
"""
