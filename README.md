# AI 赋能的智能简历分析系统

本项目是一个基于 AI 的智能简历分析系统，包含后端 RESTful API 与前端 React + Vite 页面。

当前项目已完成：

1. 后端 RESTful API
2. 前端 React + Vite 页面
3. 前端本地可以 `npm run dev`
4. 前端可以上传 PDF、展示简历解析结果、输入岗位 JD、展示匹配结果
5. 前端 `npm run build` 可以通过
6. 前端支持通过 GitHub Actions 自动部署到 GitHub Pages

## 项目结构

```text
resume-ai-analyzer/
├── backend/
├── frontend/
└── .github/workflows/
```

## 前端本地启动

进入前端目录：

```bash
cd frontend
```

安装依赖：

```bash
npm install
```

启动开发服务器：

```bash
npm run dev
```

生产构建：

```bash
npm run build
```

本地预览构建结果：

```bash
npm run preview
```

## GitHub Pages 部署

本项目前端部署目标为 GitHub Pages，典型线上地址如下：

- `https://GuohaoLi-eng.github.io/resume-ai-analyzer/`

如果你的实际仓库名不是 `resume-ai-analyzer`，请同步修改 `frontend/vite.config.js` 中的 `base`。

## Vite base 配置说明

当前配置位于 `frontend/vite.config.js`：

```js
base: '/resume-ai-analyzer/'
```

### 说明

1. 如果仓库名是 `resume-ai-analyzer`，应保持：

```js
base: '/resume-ai-analyzer/'
```

2. 如果仓库名变成别的名字，例如 `my-demo`，则应改为：

```js
base: '/my-demo/'
```

3. 如果部署到用户主页仓库 `<username>.github.io`，则应改为：

```js
base: '/'
```

不要把最终 GitHub Pages 项目部署配置固定为 `base: './'`，否则更容易导致页面空白或静态资源路径异常。

## GitHub Actions 自动部署

项目使用 GitHub 官方 Pages Actions 自动发布前端页面。

工作流文件：

- `.github/workflows/deploy-frontend.yml`

### 触发方式

1. push 到 `main` 分支时自动触发
2. 支持 `workflow_dispatch` 手动触发

### 工作流执行内容

1. 检出仓库代码
2. 配置 Node.js 环境
3. 在 `frontend` 目录安装依赖
4. 构建前端
5. 上传 `frontend/dist`
6. 部署到 GitHub Pages

## GitHub Pages 仓库设置步骤

首次启用 GitHub Pages 时，请按以下步骤操作：

1. 打开 GitHub 仓库
2. 点击 `Settings`
3. 点击 `Pages`
4. 在 `Build and deployment` 中，将 `Source` 设置为 `GitHub Actions`
5. push 代码到 `main` 分支
6. 进入 `Actions` 页面查看部署状态
7. 等待部署成功后获取页面地址

## 后端 API 地址配置说明

由于 GitHub Pages 只能托管静态前端，前端页面中的后端 API 地址需要由使用者手动填写。

### 本地测试时

后端地址填写：

- `http://127.0.0.1:8000`

### 线上演示时

后端地址应填写公网 API，例如：

- `https://xxxx.aliyuncs.com`

### 重要提醒

1. 如果后端没有部署到公网，面试官只能打开前端页面，但无法调用你的本地后端。
2. 如果线上前端是 `https://`，后端最好也使用 `https://`，否则浏览器可能因为 Mixed Content 阻止请求。
3. 不要把 API 地址、密钥或隐私信息硬编码进前端。

## 本地构建与部署前验证

在 push 到 GitHub 前，建议先完成以下检查：

1. `frontend` 目录下执行 `npm run build` 成功
2. `frontend` 目录下执行 `npm run preview` 可正常打开页面
3. 本地检查主要静态资源没有 404
4. 页面中的后端地址输入框可正常使用

## GitHub Actions 验证方法

push 到 `main` 后，请按以下方式验证部署：

1. 打开 GitHub 仓库的 `Actions`
2. 找到 `Deploy Frontend to GitHub Pages` 工作流
3. 检查 `Install dependencies`、`Build frontend`、`Upload artifact`、`Deploy to GitHub Pages` 步骤均成功
4. 打开部署结果中的 Pages 地址
5. 检查页面是否能正常渲染

## 线上验收标准

部署成功后，至少应满足以下标准：

1. GitHub Pages 页面可以打开
2. 页面加载时静态资源没有 404
3. 刷新页面不白屏
4. 后端地址输入框可用
5. 可以检查后端连接
6. 可以上传 PDF
7. 可以展示简历解析结果
8. 可以输入岗位 JD
9. 可以完成岗位匹配并展示结果
10. 不暴露 API Key、隐私信息或本地私有地址

## 常见问题

### 1. 页面空白

优先检查 `frontend/vite.config.js` 中的 `base` 是否为 `/仓库名/`。

### 2. 静态资源 404

检查 GitHub Pages 访问地址与 `base` 是否一致。

### 3. GitHub Actions 中 `npm ci` 失败

请检查是否已提交 `frontend/package-lock.json`。如果锁文件缺失或不同步：

1. 本地执行 `npm install`
2. 提交新的 `package-lock.json`
3. 重新 push

如果只是临时排查，也可暂时把工作流中的 `npm ci` 改成 `npm install`。

### 4. 后端连接失败

请检查：

1. 后端是否已启动
2. API 地址是否填写正确
3. 后端接口是否公网可访问

### 5. CORS 错误

请检查后端 `CORS_ORIGINS` 是否允许 GitHub Pages 域名。

### 6. Mixed Content 错误

如果前端是 `https://`，后端尽量不要使用 `http://` 公网地址，而应使用 `https://` 后端地址。

## 说明

本次部署仅负责前端公开部署模块，不修改后端业务逻辑，也不包含阿里云 Serverless 后端部署实现。