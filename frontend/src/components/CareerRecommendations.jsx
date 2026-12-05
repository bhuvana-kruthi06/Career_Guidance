import { useState } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext.jsx';
import { authApi } from '../api/auth.js';
import { Badge, Button, Card, CardHeading } from './ui/Primitives.jsx';

export default function CareerRecommendations({ roles = [], targetRole, onSelect, onStartAssessment, savingCode }) {
  const { enabled, accessToken } = useAuth();
  const [marketByRole, setMarketByRole] = useState({});
  const [marketLoading, setMarketLoading] = useState('');
  const [marketError, setMarketError] = useState('');

  async function checkMarket(role) {
    if (!enabled || !accessToken) return;
    const code = role.onet_soc_code;
    setMarketLoading(code); setMarketError('');
    try {
      const result = await authApi.account(`/jobs/search?roleCode=${encodeURIComponent(code)}`, accessToken);
      setMarketByRole((current) => ({ ...current, [code]: result }));
    } catch (error) {
      setMarketError(error.message || 'Live job listings could not be loaded.');
    } finally {
      setMarketLoading('');
    }
  }

  if (!roles.length) return <Card className="recommendations-empty"><CardHeading eyebrow="PERSONALIZED ROLE MATCHES" title="Your recommendations appear here" /><p>Complete your profile and career assessment to compare roles against your skills and interests.</p><Button size="sm" onClick={onStartAssessment}>Start assessment</Button></Card>;
  return <section className="recommended-careers" aria-label="Recommended career roles"><div className="recommended-careers-heading"><div><p className="card-eyebrow">CAREER INTELLIGENCE / O*NET</p><h2>Recommended for your profile</h2><p>Scores show profile similarity, not hiring probability. Role guidance uses the local O*NET catalog.</p></div><Badge tone="cyan">{roles.length} MATCHES</Badge></div>
    <div className="recommended-career-grid">{roles.slice(0,6).map((role,index)=>{const chosen=targetRole?.code===role.onet_soc_code;return <Card className="recommended-career-card" key={role.onet_soc_code}>
      <div className="recommended-career-title"><span className="role-rank">{String(index+1).padStart(2,'0')}</span><div><h3>{role.occupation_title}</h3><small>{role.onet_soc_code} · {role.job_zone?`Job zone ${role.job_zone}`:'O*NET occupation'}</small></div><strong>{Math.round(role.match_score)}<small>%</small></strong></div>
      <p>{role.why_this_fits||role.description}</p><div className="coverage-line"><span>Current skill coverage</span><strong>{role.current_skill_coverage?.assessed??role.skills_assessed??0} / {role.current_skill_coverage?.required??role.skills_total??0}</strong></div>
      <div className="score-breakdown"><div><span>Scoring method</span><strong>{role.score_method || 'O*NET + RIASEC'}</strong></div><div><span>O*NET skill coverage</span><strong>{Number(role.base_score||0).toFixed(1)}%</strong></div>{role.semantic_score!=null&&<div><span>SBERT semantic similarity</span><strong>{Number(role.semantic_score).toFixed(1)}%</strong></div>}<div><span>RIASEC interest bonus</span><strong>+{Number(role.riasec_bonus||0).toFixed(1)}</strong></div></div>
      <div className="career-tag-cloud">{(role.required_skills||[]).slice(0,7).map((skill)=><span className="ui-tag" key={skill.name}>{skill.name}</span>)}</div>
      {!!role.missing_skills?.length&&<details><summary>Skills to grow <span>{role.missing_skills.length}</span></summary><div className="career-tag-cloud">{role.missing_skills.slice(0,6).map((skill)=><span className="ui-tag ui-tag--warning" key={skill.element_name}>{skill.element_name}</span>)}</div></details>}
      <details><summary>Career path, projects and learning</summary><p className="career-growth-path">{(role.career_progression_path||[]).join(' → ')}</p><small className="growth-path-note">{role.growth_path_basis}</small>{role.knowledge_graph_explanation&&<p className="growth-path-note">Knowledge graph: {role.knowledge_graph_explanation}</p>}{role.knowledge_graph?.relatedRoles?.length>0&&<div className="career-resource-list">{role.knowledge_graph.relatedRoles.map((related)=><span key={related.onetSocCode}>{related.title} · {related.similarityPercent}% shared-signal link</span>)}</div>}<ul className="career-project-list">{(role.recommended_projects||[]).map((project)=><li key={project.title}><strong>{project.title}</strong><small>{project.description}</small></li>)}</ul>{(role.learning_resources||[]).length>0?<div className="career-resource-list">{role.learning_resources.map((resource)=><a key={resource.skill} href={resource.url} target="_blank" rel="noreferrer">{resource.skill} · {resource.provider}</a>)}</div>:<p className="mock-note">No curated resource is currently mapped to these skill gaps.</p>}<p className="example-job-title">Example job title: {(role.example_job_titles||[role.occupation_title]).join(', ')}</p></details>
      {enabled ? accessToken ? <div className="role-market-check"><Button type="button" variant="ghost" size="sm" disabled={Boolean(marketLoading)} onClick={()=>checkMarket(role)}>{marketLoading===role.onet_soc_code?'Checking listings…':marketByRole[role.onet_soc_code]?'Refresh live listings':'Check live openings'}</Button>
        {marketError && marketLoading!==role.onet_soc_code ? <p role="alert" className="analysis-note">{marketError}</p> : null}
        {marketByRole[role.onet_soc_code] && <div className="role-market-result" aria-live="polite">{marketByRole[role.onet_soc_code].configured ? <><strong>{marketByRole[role.onet_soc_code].total || 0} live listings found</strong><small>{marketByRole[role.onet_soc_code].provider} listings for {marketByRole[role.onet_soc_code].location || 'all locations'} · this does not affect your O*NET match score</small>{marketByRole[role.onet_soc_code].items?.slice(0,3).map((job)=><a key={job.id} href={job.url} target="_blank" rel="noreferrer">{job.title} · {job.company}{job.location?` · ${job.location}`:''} ↗</a>)}</> : <p>{marketByRole[role.onet_soc_code].message || 'Live job search is not configured.'}</p>}</div>}</div> : <Link className="text-link" to="/login">Sign in to check live openings</Link> : <p className="mock-note">Sign-in and a live jobs provider setup are needed for listings.</p>}
      <Button type="button" variant={chosen?'primary':'secondary'} size="sm" disabled={savingCode===role.onet_soc_code} aria-busy={savingCode===role.onet_soc_code} onClick={()=>onSelect?.(role)}>{savingCode===role.onet_soc_code?'Saving…':chosen?'✓ Target role selected':'Choose as target role'}</Button>
    </Card>;})}</div>
  </section>;
}
