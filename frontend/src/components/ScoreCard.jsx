function TagList({ title, items, tone = 'default' }) {
  return (
    <div className="subsection">
      <h3>{title}</h3>
      {items && items.length > 0 ? (
        <div className="tag-list">
          {items.map((item, index) => (
            <span key={`${item}-${index}`} className={`tag ${tone}`.trim()}>{item}</span>
          ))}
        </div>
      ) : (
        <div className="empty-inline">暂无数据</div>
      )}
    </div>
  );
}

export default function ScoreCard({ matchResult }) {
  if (!matchResult) {
    return (
      <section className="card empty-state">
        <h2>匹配结果</h2>
        <p>上传简历并输入岗位 JD 后，这里会展示匹配评分、关键词和建议。</p>
      </section>
    );
  }

  const score = matchResult?.match_result?.score || {};
  const jobAnalysis = matchResult?.job_analysis || {};
  const result = matchResult?.match_result || {};

  return (
    <section className="card">
      <div className="card-header">
        <div>
          <h2>匹配结果</h2>
          <p className="muted">简历与岗位需求的自动评估结果。</p>
        </div>
        <span className={`badge ${matchResult.cache_hit ? 'success' : 'info'}`}>
          {matchResult.cache_hit ? '命中缓存' : '实时匹配'}
        </span>
      </div>

      <div className="score-hero">
        <span>匹配总分</span>
        <strong>{score.total ?? 0}</strong>
      </div>

      <div className="score-grid">
        <div className="stat-card"><span>技能匹配率</span><strong>{score.skill_match ?? 0}</strong></div>
        <div className="stat-card"><span>经验相关性</span><strong>{score.experience_relevance ?? 0}</strong></div>
        <div className="stat-card"><span>学历匹配度</span><strong>{score.education_fit ?? 0}</strong></div>
        <div className="stat-card"><span>项目相关性</span><strong>{score.project_relevance ?? 0}</strong></div>
        <div className="stat-card"><span>AI 综合评分</span><strong>{score.ai_score ?? 0}</strong></div>
      </div>

      <TagList title="已匹配关键词" items={result.matched_keywords} tone="success" />
      <TagList title="缺失关键词" items={result.missing_keywords} tone="danger" />
      <TagList title="岗位必备技能" items={jobAnalysis.required_skills} />
      <TagList title="岗位加分技能" items={jobAnalysis.preferred_skills} />
      <TagList title="领域关键词" items={jobAnalysis.domain_keywords} />

      <div className="subsection">
        <h3>岗位要求摘要</h3>
        <div className="info-grid">
          <div>
            <span className="field-label">学历要求</span>
            <p>{jobAnalysis.education_requirement || '未提取到'}</p>
          </div>
          <div>
            <span className="field-label">经验要求</span>
            <p>{jobAnalysis.experience_requirement || '未提取到'}</p>
          </div>
        </div>
      </div>

      <div className="subsection">
        <h3>岗位职责</h3>
        {jobAnalysis.responsibilities?.length > 0 ? (
          <ul className="bullet-list">
            {jobAnalysis.responsibilities.map((item, index) => (
              <li key={`${item}-${index}`}>{item}</li>
            ))}
          </ul>
        ) : (
          <div className="empty-inline">暂无数据</div>
        )}
      </div>

      <div className="subsection">
        <h3>匹配理由</h3>
        <p className="paragraph-box">{result.reason || '暂无匹配理由'}</p>
      </div>

      <div className="subsection">
        <h3>面试建议</h3>
        {result.suggestions?.length > 0 ? (
          <ul className="bullet-list">
            {result.suggestions.map((item, index) => (
              <li key={`${item}-${index}`}>{item}</li>
            ))}
          </ul>
        ) : (
          <div className="empty-inline">暂无建议</div>
        )}
      </div>
    </section>
  );
}
