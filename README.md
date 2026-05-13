# 办公室人脸考勤系统

本项目依据开题报告与《[系统开发设计指南](./系统开发设计指南.md)》实现，包含：

1. `frontend`：Vue 3 管理后台与打卡终端
2. `backend`：FastAPI 业务服务、鉴权、员工管理、考勤规则与报表接口
3. `ai-service`：OpenCV YuNet + SFace 人脸检测与特征提取服务

## 已实现功能

1. 管理员登录
2. 部门管理
3. 员工管理
4. 人脸注册
5. 实时识别预览
6. 正式打卡与考勤记录写入
7. 当日统计与月度报表
8. 系统参数配置

## 默认账号

1. 用户名：`admin`
2. 密码：`admin123`

## 运行前说明

项目默认使用：

1. 前端：`http://127.0.0.1:5173`
2. 后端：`http://127.0.0.1:8000`
3. AI 服务：`http://127.0.0.1:8001`

后端默认使用 SQLite，数据库文件位于 `backend/attendance.db`。

AI 模型默认优先读取环境变量 `ATTENDANCE_MODEL_DIR`，未设置时默认使用 `C:/Users/Public/office-attendance-models`。
这样做是为了绕开 Windows 下 OpenCV 读取中文路径 ONNX 文件时可能出现的问题。
`.\scripts\start-all.ps1` 会优先把项目自带模型复制到这个目录，通常不需要手动处理。

## 分享给别人

最简单的方式是直接生成一个精简压缩包：

```powershell
.\scripts\package-share.ps1
```

脚本会自动排除 `.venv`、`node_modules`、缓存、日志等无关内容，并在 `output/share` 下生成 zip。

对方收到压缩包后，推荐按下面顺序操作：

```powershell
.\scripts\setup.ps1
.\scripts\start-all.ps1
```

说明：

1. `setup.ps1` 会创建 `.venv`、安装 Python 依赖和前端依赖
2. `start-all.ps1` 会启动 AI 服务、后端和前端
3. 对方电脑需要提前安装 Python 3.11+ 和 Node.js

## 一键启动

推荐直接运行：

```powershell
.\scripts\setup.ps1
.\scripts\start-all.ps1
```

该脚本会：

1. 自动设置 `npm` 与 `pip` 的缓存、临时目录到项目目录
2. 启动 AI 服务
3. 启动后端服务
4. 启动前端开发服务器

## 手动启动

### 1. 前端

```powershell
cd frontend
npm install
npm run dev
```

### 2. 后端

```powershell
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 3. AI 服务

```powershell
cd ai-service
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

## 前端页面

1. 管理后台登录页：`/login`
2. 公开打卡终端页：`/terminal`

## 核心目录

```text
frontend/src/views/        前端页面
backend/app/api/routes/    后端接口
backend/app/services/      业务逻辑
ai-service/app/            人脸识别服务
ai-service/models/         YuNet 与 SFace ONNX 模型
scripts/                   启动脚本
```

## GitHub 仓库说明

仓库保留项目运行需要的主要源码、配置示例、启动脚本和 AI 模型文件。
本地虚拟环境、前端依赖、构建产物、运行数据库、日志、论文输出、临时修改稿和重复模型副本已通过 `.gitignore` 排除。

## 已完成验证

当前已经完成以下本地验证：

1. 前端 `npm run build` 成功
2. 后端 `/health` 正常
3. AI 服务 `/health` 正常
4. 管理员登录成功
5. 员工创建成功
6. 人脸注册成功
7. 人脸识别成功
8. 打卡记录写入成功
9. 月报统计接口返回成功
