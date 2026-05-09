import { useMemo, useState } from 'react';
import { checkHealth, matchResume, uploadResume } from './api';
import ResumeUploader from './components/ResumeUploader';
import ResumeInfoCard from './components/ResumeInfoCard';
import JobMatchPanel from './components/JobMatchPanel';
import ScoreCard from './components/ScoreCard';
import LoadingButton from './components/LoadingButton';

const DEFAULT_BASE_URL = 'http://127.0.0.1:8000';

function App() {
  const [baseUrl, setBaseUrl] = useState(DEFAULT_BASE_URL);
  const [healthLoading, setHealthLoading] = useState(false);
  const [healthStatus, setHealthStatus] = useState({ type: 'idle', text: '尚未检查连接' });

  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadLoading, setUploadLoading] = useState(false);
  const [uploadError, setUploadError] = useState('');
  const [uploadSuccess, setUploadSuccess] = useState('');
  const [uploadResult, setUploadResult] = useState(null);

  const [jobDescription, setJobDescription] = useState('');
  const [matchLoading, setMatchLoading] = useState(false);
  const [matchError, setMatchError] = useState('');
  const [matchResult, setMatchResult] = useState(null);

  const resumeId = uploadResult?.resume_id || '';

  const connectionClassName = useMemo(() => {
    if (healthStatus.type === 'success') {
      return 'status success';
    }
    if (healthStatus.type === 'error') {
      return 'status error';
    }
    return 'status';
  }, [healthStatus.type]);

  async function handleCheckHealth() {
    setHealthLoading(true);
    setHealthStatus({ type: 'idle', text: '正在检查连接...' });

    try {
      const data = await checkHealth(baseUrl);
      if (data?.status === 'ok') {
        setHealthStatus({ type: 'success', text: '已连接' });
      } else {
        setHealthStatus({ type: 'error', text: '连接失败：健康检查结果异常' });
      }
    } catch (error) {
      setHealthStatus({ type: 'error', text: `连接失败：${error.message}` });
    } finally {
      setHealthLoading(false);
    }
  }

  function handleFileChange(event) {
    const file = event.target.files?.[0] || null;
    setUploadError('');
    setUploadSuccess('');

    if (!file) {
      setSelectedFile(null);
      return;
    }

    const isPdf = file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf');
    if (!isPdf) {
      setSelectedFile(null);
      setUploadError('仅支持上传 PDF 文件');
      return;
    }

    setSelectedFile(file);
  }

  async function handleUpload() {
    if (!selectedFile) {
      setUploadError('请选择 PDF 简历文件');
      return;
    }

    setUploadLoading(true);
    setUploadError('');
    setUploadSuccess('');
    setMatchResult(null);
    setMatchError('');

    try {
      const data = await uploadResume(baseUrl, selectedFile);
      setUploadResult(data);
      setUploadSuccess(`上传成功：${data.message || 'resume parsed successfully'}`);
    } catch (error) {
      setUploadResult(null);
      setUploadError(error.message);
    } finally {
      setUploadLoading(false);
    }
  }

  async function handleMatch() {
    if (!resumeId) {
      setMatchError('请先上传简历');
      return;
    }

    if (!jobDescription.trim()) {
      setMatchError('请输入岗位需求');
      return;
    }

    setMatchLoading(true);
    setMatchError('');

    try {
      const data = await matchResume(baseUrl, resumeId, jobDescription);
      setMatchResult(data);
    } catch (error) {
      setMatchResult(null);
      setMatchError(error.message);
    } finally {
      setMatchLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="page-header">
        <div>
          <p className="eyebrow">AI Resume Analyzer</p>
          <h1>AI 赋能的智能简历分析系统</h1>
          <p className="page-desc">
            支持上传 PDF 简历、展示解析结果、输入岗位 JD，并在线生成匹配评分，适合演示与验收。
          </p>
        </div>
      </header>

      <section className="card">
        <div className="card-header">
          <div>
            <h2>后端连接区</h2>
            <p className="muted">后端地址可配置，不要求与前端同域。</p>
          </div>
        </div>

        <div className="connection-row">
          <div className="input-group flex-grow">
            <label htmlFor="baseUrl">后端 API 地址</label>
            <input
              id="baseUrl"
              className="text-input"
              value={baseUrl}
              onChange={(event) => setBaseUrl(event.target.value)}
              placeholder="http://127.0.0.1:8000"
            />
          </div>

          <LoadingButton onClick={handleCheckHealth} loading={healthLoading}>
            检查连接
          </LoadingButton>
        </div>

        <div className={connectionClassName}>状态：{healthStatus.text}</div>
      </section>

      <div className="layout-grid">
        <div className="column column-main">
          <ResumeUploader
            selectedFile={selectedFile}
            onFileChange={handleFileChange}
            onUpload={handleUpload}
            uploadLoading={uploadLoading}
            uploadError={uploadError}
            uploadSuccess={uploadSuccess}
          />

          <JobMatchPanel
            jobDescription={jobDescription}
            onJobDescriptionChange={setJobDescription}
            onUseExample={setJobDescription}
            onMatch={handleMatch}
            matchLoading={matchLoading}
            matchError={matchError}
          />
        </div>

        <div className="column">
          <ResumeInfoCard uploadResult={uploadResult} />
        </div>

        <div className="column">
          <ScoreCard matchResult={matchResult} />
        </div>
      </div>
    </div>
  );
}

export default App;
