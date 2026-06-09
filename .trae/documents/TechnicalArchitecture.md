# 小说转视频Web应用 技术架构

## 1. 架构设计

```mermaid
graph LR
    A[前端 React] --> B[后端 Express]
    B --> C[Python生成服务]
    C --> D[文件系统]
    D --> E[source_novel]
    D --> F[output_videos]
    A --> B
```

### 分层说明
- **前端层**：React + Vite 单页应用，提供上传、配置、任务列表界面
- **后端层**：Express.js API服务，处理文件上传、任务管理、进程调用
- **生成层**：Python脚本，执行实际的视频生成逻辑

## 2. 技术选型

| 层级 | 技术 | 说明 |
|------|------|------|
| 前端 | React@18 + Vite | 现代化构建工具，快速热更新 |
| 前端UI | TailwindCSS@3 | 原子化CSS框架 |
| 前端动画 | Framer Motion | 流畅页面过渡和微交互 |
| 后端 | Express@4 | 轻量级Node.js框架 |
| 通信 | REST API | 前后端JSON交互 |
| 生成引擎 | Python | 调用现有modules |

## 3. 路由定义

| 路由 | 方法 | 用途 |
|------|------|------|
| /api/upload | POST | 上传小说txt文件 |
| /api/tasks | GET | 获取所有任务列表 |
| /api/tasks | POST | 创建新生成任务 |
| /api/tasks/:id | GET | 获取单个任务详情 |
| /api/tasks/:id | DELETE | 删除任务 |
| /api/tasks/:id/status | GET | 获取任务实时状态 |
| /api/download/:filename | GET | 下载生成的视频文件 |

## 4. API 定义

### 4.1 上传文件
```typescript
// POST /api/upload
// Request: multipart/form-data { file: File }
// Response: { success: true, filename: string, path: string }
```

### 4.2 创建任务
```typescript
// POST /api/tasks
// Request: {
    novelFile: string,
    videoType: "short" | "douyin" | "long",
    params: {
        segmentLength: number,
        imageStyle: string,
        voiceType: string,
        speed: number,
        bgMusic: string,
        volume: number,
        resolution: string
    }
}
// Response: { taskId: string, status: "pending" }
```

### 4.3 任务列表
```typescript
// GET /api/tasks
// Response: {
    tasks: Array<{
        id: string,
        filename: string,
        videoType: string,
        status: "pending" | "processing" | "completed" | "failed",
        progress: number,
        createdAt: string,
        outputPath?: string,
        thumbnail?: string
    }>
}
```

## 5. 数据模型

### 5.1 任务状态模型
```typescript
interface Task {
    id: string;
    filename: string;
    novelPath: string;
    videoType: "short" | "douyin" | "long";
    params: GenerationParams;
    status: "pending" | "processing" | "completed" | "failed";
    progress: number; // 0-100
    outputPath?: string;
    thumbnail?: string;
    error?: string;
    createdAt: Date;
    updatedAt: Date;
}
```

## 6. 项目目录结构

```
novel_video_project/
├── frontend/                    # React前端
│   ├── src/
│   │   ├── components/         # 组件
│   │   ├── pages/              # 页面
│   │   ├── hooks/              # 自定义Hook
│   │   ├── api/                # API调用
│   │   └── App.tsx
│   ├── index.html
│   └── vite.config.ts
├── server/                     # Express后端
│   ├── routes/                 # 路由
│   ├── services/               # 业务逻辑
│   ├── tasks/                  # 任务存储
│   └── index.js
├── modules/                    # 现有Python模块(保持不变)
├── source_novel/               # 上传的小说存储
├── output_videos/              # 生成的视频存储
├── config/
├── main.py
└── run.bat
```

## 7. 后端服务架构

```mermaid
graph TD
    A[Express Server] --> B[Upload Router]
    A --> C[Task Router]
    B --> D[File Service]
    C --> E[Task Service]
    E --> F[Python Process Manager]
    F --> G[Python Generator]
    G --> H[FS: output_videos]
```

## 8. 任务状态流转

```mermaid
graph LR
    A[pending] --> B[processing]
    B --> C[completed]
    B --> D[failed]
    C --> E[deleted]
    D --> E
```

## 9. 前端状态管理

使用React Context + useReducer管理：
- 任务列表状态
- 当前上传进度
- 任务生成状态
