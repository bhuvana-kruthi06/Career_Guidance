ALTER TABLE career_tool_records
    DROP CHECK chk_career_tool_type;

ALTER TABLE career_tool_records
    ADD CONSTRAINT chk_career_tool_type
    CHECK (record_type IN ('ROADMAP','PROJECT','MENTOR','INTERVIEW','JOB_DESCRIPTION','CAREER_FUSION'));
