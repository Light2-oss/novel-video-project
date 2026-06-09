# 小说转视频 Web 应用

一个带有 Web 前端界面的小说转视频生成平台。

## 功能特性

- **Web 界面上传**: 通过浏览器上传小说文件，无需手动放置
- **可视化参数配置**: 滑动条、下拉菜单等可视化配置生成参数
- **多视频类型支持**: 短视频、抖音视频、长视频三种类型
- **实时进度显示**: 生成过程中实时显示进度
- **在线预览下载**: 生成完成后可直接在浏览器预览和下载

## 快速开始

### 方式一：一键启动（Windows）

双击运行 `start.bat` 即可自动安装依赖并启动前后端服务。

### 方式二：手动启动

#### 1. 安装后端依赖并启动

```bash
cd server
npm install
node index.js
```

#### 2. 安装前端依赖并启动（新开终端窗口）

```bash
cd frontend
npm install
npm run dev
```

### 3. 访问应用

打开浏览器访问: http://localhost:5173

## 项目结构

```
novel_video_project/
├── frontend/                    # React 前端
│   ├── src/
│   │   ├── components/         # 组件
│   │   ├── pages/              # 页面
│   │   ├── hooks/              # 自定义 Hook
│   │   ├── api/                # API 调用
│   │   └── App.jsx             # 应用入口
│   ├── index.html
│   └── vite.config.js
├── server/                      # Express 后端
│   ├── index.js                 # 服务器入口
│   └── package.json
├── modules/                     # Python 生成模块
├── source_novel/               # 上传的小说存储
├── output_videos/              # 生成的视频存储
└── config/                     # 配置文件
```

## 原始命令行版本

原始的命令行版本仍然保留，可以通过以下方式使用：

```bash
# 确保已安装 Python 依赖
pip install -r requirements.txt

# 处理单个小说
python main.py -f source_novel/sample_novel.txt

# 处理所有小说
python main.py --all
```

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + Vite + TailwindCSS + Framer Motion |
| 后端 | Express.js + Multer |
| 生成引擎 | Python |

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/upload | POST | 上传小说文件 |
| /api/tasks | GET | 获取任务列表 |
| /api/tasks | POST | 创建生成任务 |
| /api/tasks/:id | GET | 获取任务详情 |
| /api/tasks/:id | DELETE | 删除任务 |
| /api/download/:filename | GET | 下载视频文件 |

---

## 原始项目说明

自动将小说文本转换为短视频，支持抖音短文案、普通短视频文案和动态漫剧本三种类型。

### 安装依赖

```bash
pip install -r requirements.txt
```

### 安装 FFmpeg

**Windows:**
1. 下载 FFmpeg: https://ffmpeg.org/download.html
2. 解压到某个目录，如 `C:\ffmpeg`
3. 添加到系统环境变量 PATH: `C:\ffmpeg\bin`

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

## 许可证

MIT License
