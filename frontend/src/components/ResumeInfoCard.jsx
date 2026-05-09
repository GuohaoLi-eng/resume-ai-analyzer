function renderValue(value) {
  if (Array.isArray(value)) {
    if (value.length === 0) {
      return '未提取到';
    }

    return value.join('、');
  }

  return value || '未提取到';
}

function educationText(item) {
  const parts = [item.school, item.degree, item.major].filter(Boolean);
  return parts.length > 0 ? parts.join(' / ') : '未提取到';
}

function SectionPreview({ title, content }) {
  const text = content || '未提取到';
  const preview = text.length > 300 ? `${text.slice(0, 300)}...` : text;

  return (
    <details className="section-item">
      <summary>{title}</summary>
      <p>{preview}</p>
    </details>
  );
}

export default function ResumeInfoCard({ uploadResult }) {
  if (!uploadResult) {
    return (
      <section className="card empty-state">
        <h2>简历解析结果</h2>
        <p>上传 PDF 后，这里会展示简历摘要、关键信息和分段内容。</p>
      </section>
    );
  }

  const { filename, resume_id: resumeId, cache_hit: cacheHit, parse_result: parseResult, key_info: keyInfo } = uploadResult;
  const sections = parseResult?.sections || {};
  const skillList = keyInfo?.skills || [];
  const educationList = keyInfo?.education || [];

  return (
    <section className="card">
      <div className="card-header">
        <div>
          <h2>简历解析结果</h2>
          <p className="muted">已保存 resume_id，可继续进行岗位匹配。</p>
        </div>
        <span className={`badge ${cacheHit ? 'success' : 'info'}`}>
          {cacheHit ? '命中缓存' : '实时解析'}
        </span>
      </div>

      <div className="info-grid compact-grid">
        <div className="stat-card"><span>文件名</span><strong title={filename}>{filename}</strong></div>
        <div className="stat-card"><span>Resume ID</span><strong>{resumeId}</strong></div>
        <div className="stat-card"><span>页数</span><strong>{parseResult?.page_count ?? 0}</strong></div>
        <div className="stat-card"><span>原始文本长度</span><strong>{parseResult?.text_length ?? 0}</strong></div>
        <div className="stat-card"><span>清洗文本长度</span><strong>{parseResult?.cleaned_text_length ?? 0}</strong></div>
        <div className="stat-card"><span>解析器</span><strong>{parseResult?.parser || '未提取到'}</strong></div>
      </div>

      <div className="subsection">
        <h3>关键信息</h3>
        <div className="info-grid">
          <div><span className="field-label">姓名</span><p>{renderValue(keyInfo?.name)}</p></div>
          <div><span className="field-label">电话</span><p>{renderValue(keyInfo?.phone)}</p></div>
          <div><span className="field-label">邮箱</span><p>{renderValue(keyInfo?.email)}</p></div>
          <div><span className="field-label">地址</span><p>{renderValue(keyInfo?.address)}</p></div>
          <div><span className="field-label">求职意向</span><p>{renderValue(keyInfo?.job_intention)}</p></div>
          <div><span className="field-label">期望薪资</span><p>{renderValue(keyInfo?.expected_salary)}</p></div>
          <div><span className="field-label">工作年限</span><p>{renderValue(keyInfo?.years_of_experience)}</p></div>
          <div><span className="field-label">项目经历数量</span><p>{keyInfo?.projects?.length ?? 0}</p></div>
        </div>
      </div>

      <div className="subsection">
        <h3>学历背景</h3>
        {educationList.length > 0 ? (
          <div className="stack-list">
            {educationList.map((item, index) => (
              <div key={`${item.school || 'education'}-${index}`} className="list-card">
                {educationText(item)}
              </div>
            ))}
          </div>
        ) : (
          <div className="empty-inline">未提取到</div>
        )}
      </div>

      <div className="subsection">
        <h3>技能标签</h3>
        {skillList.length > 0 ? (
          <div className="tag-list">
            {skillList.map((skill, index) => (
              <span key={`${skill}-${index}`} className="tag">{skill}</span>
            ))}
          </div>
        ) : (
          <div className="empty-inline">未提取到</div>
        )}
      </div>

      <div className="subsection">
        <h3>简历分段</h3>
        <div className="section-list">
          <SectionPreview title="基本信息" content={sections.basic} />
          <SectionPreview title="教育经历" content={sections.education} />
          <SectionPreview title="工作经历" content={sections.work_experience} />
          <SectionPreview title="项目经历" content={sections.projects} />
          <SectionPreview title="专业技能" content={sections.skills} />
          <SectionPreview title="自我评价" content={sections.self_evaluation} />
          <SectionPreview title="其他" content={sections.others} />
        </div>
      </div>
    </section>
  );
}
