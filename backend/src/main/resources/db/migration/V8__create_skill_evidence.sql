CREATE TABLE skill_evidence (
    id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    user_id BIGINT NOT NULL,
    role_code VARCHAR(15) NOT NULL,
    skill_name VARCHAR(120) NOT NULL,
    evidence_type VARCHAR(24) NOT NULL,
    title VARCHAR(160) NOT NULL,
    evidence_url VARCHAR(1200) NULL,
    notes VARCHAR(500) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_skill_evidence_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
CREATE INDEX idx_skill_evidence_owner_role_skill ON skill_evidence(user_id, role_code, skill_name, created_at);
