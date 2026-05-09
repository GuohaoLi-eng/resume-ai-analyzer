const DEFAULT_ERROR = '请求失败，请稍后重试';

function normalizeBaseUrl(baseUrl) {
  if (!baseUrl || !baseUrl.trim()) {
    throw new Error('请输入后端 API 地址');
  }

  return baseUrl.trim().replace(/\/+$/, '');
}

async function parseResponse(response) {
  const contentType = response.headers.get('content-type') || '';
  const isJson = contentType.includes('application/json');
  const data = isJson ? await response.json() : await response.text();

  if (!response.ok) {
    const detail = typeof data === 'string' ? data : data?.detail;
    const detailText = Array.isArray(detail)
      ? detail.map((item) => item?.msg || JSON.stringify(item)).join('；')
      : detail;

    throw new Error(detailText || `请求失败：${response.status} ${response.statusText}` || DEFAULT_ERROR);
  }

  return data;
}

async function request(path, options = {}) {
  const { baseUrl, ...restOptions } = options;
  const normalizedBaseUrl = normalizeBaseUrl(baseUrl);
  const targetUrl = `${normalizedBaseUrl}${path}`;

  let response;
  try {
    response = await fetch(targetUrl, {
      mode: 'cors',
      ...restOptions,
    });
  } catch (error) {
    throw new Error(`无法连接后端服务：${error.message}`);
  }

  return parseResponse(response);
}

export async function checkHealth(baseUrl) {
  return request('/health', {
    baseUrl,
    method: 'GET',
  });
}

export async function uploadResume(baseUrl, file) {
  if (!file) {
    throw new Error('请选择 PDF 简历文件');
  }

  const formData = new FormData();
  formData.append('file', file);

  return request('/api/resumes/upload', {
    baseUrl,
    method: 'POST',
    body: formData,
  });
}

export async function matchResume(baseUrl, resumeId, jobDescription) {
  if (!resumeId) {
    throw new Error('请先上传简历');
  }

  if (!jobDescription || !jobDescription.trim()) {
    throw new Error('请输入岗位需求');
  }

  return request(`/api/resumes/${resumeId}/match`, {
    baseUrl,
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      job_description: jobDescription.trim(),
    }),
  });
}
