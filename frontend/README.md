# AI 智能简历分析系统前端

这是“AI 赋能的智能简历分析系统”的前端页面，基于 React + Vite 构建，支持本地开发、静态构建，以及通过 GitHub Actions 自动部署到 GitHub Pages。

## 功能说明

- 配置后端 API 地址
- 检查后端健康状态
- 上传 PDF 简历并展示解析结果
- 展示关键信息与简历分段摘要
- 输入岗位 JD 并发起匹配
- 展示匹配总分、分项评分、关键词、理由和建议
- 支持 GitHub Pages 静态部署

## 前端本地启动

### 1. 安装依赖

```bash
npm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

启动后在浏览器打开终端中显示的地址，通常为：

- [http://localhost:5173](http://localhost:5173)

## 前端构建

### 1. 生产构建

```bash
npm run build
```

### 2. 本地预览构建结果

```bash
npm run preview
```

建议在执行 GitHub Pages 部署前，先确认：

1. `npm run build` 本地成功
2. `npm run preview` 本地预览正常
3. 页面静态资源加载正常，没有明显 404

## Vite base 配置说明

当前 `frontend/vite.config.js` 已配置：

```js
base: '/resume-ai-analyzer/'
```

这适用于仓库名为 `resume-ai-analyzer` 的普通项目仓库 GitHub Pages 部署场景，对应访问地址通常为：

- `https://GuohaoLi-eng.github.io/resume-ai-analyzer/`

### 什么时候要改 `base`

1. 如果仓库名就是 `resume-ai-analyzer`，保持：

```js
base: '/resume-ai-analyzer/'
```

2. 如果你的实际仓库名不是 `resume-ai-analyzer`，请改成：

```js
base: '/你的实际仓库名/'
```

3. 如果你部署到用户主页仓库 `<username>.github.io`，则应改为：

```js
base: '/'
```

不建议把最终 GitHub Pages 项目部署配置写成 `base: './'`，否则在某些资源路径和刷新场景下更容易出现异常。

## 后端 API 地址配置说明

前端不会把后端 API 地址写死，页面顶部提供“后端 API 地址”输入框，可手动填写。

### 本地联调

本地测试时，后端地址填写：

- `http://127.0.0.1:8000`

### 线上演示

线上演示时，后端地址应填写部署后的公网 API，例如：

- `https://xxxx.aliyuncs.com`

### 重要说明

1. 如果后端没有部署到公网，面试官只能打开前端页面，但无法调用你的本地后端。
2. 如果线上前端使用的是 `https://`，后端最好也使用 `https://`，否则浏览器可能因为 Mixed Content 阻止请求。
3. 不要把 API Key、隐私信息或固定私有地址写进前端代码。

## GitHub Pages 部署

本项目使用 GitHub Actions 自动构建并发布 `frontend/dist` 到 GitHub Pages。

### 自动部署触发条件

- push 到 `main` 分支时自动触发
- 也支持在 GitHub Actions 页面手动触发 `workflow_dispatch`

### 部署工作流文件

工作流文件位置：

- `.github/workflows/deploy-frontend.yml`

### GitHub 仓库 Pages 设置步骤

1. 打开 GitHub 仓库
2. 进入 `Settings`
3. 点击 `Pages`
4. 在 `Build and deployment` 中，将 `Source` 选择为 `GitHub Actions`
5. push 代码到 `main` 分支
6. 打开仓库的 `Actions` 页面查看部署状态
7. 部署成功后，在 Pages 页面或 Actions 部署结果中获取页面地址

## GitHub Actions 自动部署说明

工作流会完成以下步骤：

1. 检出仓库代码
2. 安装 Node.js
3. 在 `frontend` 目录执行 `npm ci`
4. 执行 `npm run build`
5. 上传 `frontend/dist`
6. 部署到 GitHub Pages

### 关于 `npm ci`

当前前端目录已包含 `package-lock.json`，因此工作流使用：

```bash
npm ci
```

如果未来 `package-lock.json` 丢失或与 `package.json` 不一致，Actions 中可能失败。此时需要：

1. 先在本地执行 `npm install`
2. 提交更新后的 `package-lock.json`
3. 再重新 push

如果只是临时排查，也可以把工作流中的 `npm ci` 改成 `npm install`。

## 部署后验证方法

部署完成后，建议按以下顺序验证：

1. `npm run build` 本地成功
2. `npm run preview` 本地预览正常
3. GitHub Actions workflow 显示成功
4. GitHub Pages 页面可以正常打开
5. 浏览器开发者工具中静态资源没有 404
6. 刷新页面后不白屏
7. 后端地址输入框可正常编辑
8. 点击“检查连接”可以检查后端连接
9. 可以上传 PDF
10. 可以完成岗位匹配并看到结果

## 常见问题

### 1. 页面空白

检查 `vite.config.js` 中的 `base` 是否与仓库名一致。

例如仓库名为 `resume-ai-analyzer` 时，应为：

```js
base: '/resume-ai-analyzer/'
```

### 2. 静态资源 404

请检查：

1. GitHub Pages 实际访问地址是否为 `https://<用户名>.github.io/仓库名/`
2. `vite.config.js` 的 `base` 是否与仓库名一致
3. 部署上传的是否是 `frontend/dist`

### 3. 后端连接失败

请检查：

1. 后端是否已启动
2. 页面中填写的 API 地址是否正确
3. 后端接口是否公网可访问
4. 健康检查接口是否可访问，例如：
   - `http://127.0.0.1:8000/health`

### 4. CORS 错误

如果浏览器控制台提示跨域错误，请检查后端 `CORS_ORIGINS` 是否允许你的 GitHub Pages 域名，例如：

- `https://GuohaoLi-eng.github.io`

或对应的项目页面来源。

### 5. Mixed Content 错误

如果前端页面是 `https://`，后端不要使用 `http://` 的公网地址，尽量使用 `https://` 后端地址。

### 6. GitHub Actions 中 `npm ci` 失败

请检查：

1. 是否已提交 `package-lock.json`
2. `package-lock.json` 是否与 `package.json` 一致
3. 是否需要先本地执行一次 `npm install` 后再提交锁文件

## 推荐验收流程

1. 本地执行 `npm install`
2. 本地执行 `npm run build`
3. 本地执行 `npm run preview`
4. 确认页面功能正常
5. 提交并 push 到 GitHub `main`
6. 在 `Actions` 页面确认部署成功
7. 打开 GitHub Pages 地址进行线上验证
8. 填写公网后端地址后测试连接、上传 PDF 和岗位匹配
