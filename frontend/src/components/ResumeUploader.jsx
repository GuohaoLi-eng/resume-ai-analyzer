import LoadingButton from './LoadingButton';

export default function ResumeUploader({
  selectedFile,
  onFileChange,
  onUpload,
  uploadLoading,
  uploadError,
  uploadSuccess,
}) {
  return (
    <section className="card">
      <div className="card-header">
        <div>
          <h2>简历上传</h2>
          <p className="muted">仅支持 PDF 文件，上传后将展示解析摘要与关键信息。</p>
        </div>
      </div>

      <div className="upload-panel">
        <label className="file-picker">
          <span>选择 PDF 简历</span>
          <input type="file" accept=".pdf,application/pdf" onChange={onFileChange} />
        </label>

        <div className="selected-file">
          当前文件：{selectedFile ? selectedFile.name : '未选择文件'}
        </div>

        <LoadingButton
          onClick={onUpload}
          loading={uploadLoading}
          disabled={!selectedFile}
        >
          上传并解析
        </LoadingButton>
      </div>

      {uploadError ? <div className="alert error">{uploadError}</div> : null}
      {uploadSuccess ? <div className="alert success">{uploadSuccess}</div> : null}
    </section>
  );
}
