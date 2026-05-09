import LoadingButton from './LoadingButton';

const EXAMPLE_JD = '招聘 Java 后端开发工程师，要求熟悉 Spring Boot、MySQL、Redis，了解 Vue 优先，本科及以上学历，3年以上开发经验。';

export default function JobMatchPanel({
  jobDescription,
  onJobDescriptionChange,
  onUseExample,
  onMatch,
  matchLoading,
  matchError,
}) {
  return (
    <section className="card">
      <div className="card-header">
        <div>
          <h2>岗位 JD 输入</h2>
          <p className="muted">输入岗位需求后，可直接对已上传简历进行匹配评分。</p>
        </div>
      </div>

      <textarea
        className="textarea"
        placeholder="请输入岗位需求，例如：招聘 Python / Java 后端开发工程师..."
        value={jobDescription}
        onChange={(event) => onJobDescriptionChange(event.target.value)}
        rows={8}
      />

      <div className="button-row">
        <button type="button" className="button button-secondary" onClick={() => onUseExample(EXAMPLE_JD)}>
          填入示例 JD
        </button>
        <LoadingButton onClick={onMatch} loading={matchLoading}>
          开始匹配
        </LoadingButton>
      </div>

      {matchError ? <div className="alert error">{matchError}</div> : null}
    </section>
  );
}
