const express = require('express');
const cors = require('cors');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');
const { v4: uuidv4 } = require('uuid');

// 处理中文文件名编码问题
function decodeFilename(filename) {
    try {
        // 尝试从 GBK 解码（Windows 系统常见）
        const buffer = Buffer.from(filename, 'binary');
        return buffer.toString('utf-8');
    } catch (e) {
        try {
            // 尝试 URL 解码
            return decodeURIComponent(filename);
        } catch (e2) {
            // 返回原始文件名
            return filename;
        }
    }
}

const app = express();
const PORT = 3001;

// Middleware
app.use(cors());
app.use(express.json());
app.use('/output_videos', express.static(path.join(__dirname, '..', 'output_videos')));

// Ensure directories exist
const sourceNovelDir = path.join(__dirname, '..', 'source_novel');
const outputVideosDir = path.join(__dirname, '..', 'output_videos');
const tasksDir = __dirname;

[tasksDir, sourceNovelDir, outputVideosDir].forEach(dir => {
    if (!fs.existsSync(dir)) {
        fs.mkdirSync(dir, { recursive: true });
    }
});

// File upload configuration
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        cb(null, sourceNovelDir);
    },
    filename: (req, file, cb) => {
        // 解码中文文件名，处理各种编码问题
        const originalName = decodeFilename(file.originalname);
        const uniqueName = `${Date.now()}-${originalName}`;
        cb(null, uniqueName);
    }
});

const upload = multer({
    storage,
    fileFilter: (req, file, cb) => {
        if (path.extname(file.originalname).toLowerCase() === '.txt') {
            cb(null, true);
        } else {
            cb(new Error('只支持 txt 文件'));
        }
    },
    limits: { fileSize: 10 * 1024 * 1024 }
});

// Tasks storage
const tasksFile = path.join(tasksDir, 'tasks', 'tasks.json');

function loadTasks() {
    try {
        if (fs.existsSync(tasksFile)) {
            return JSON.parse(fs.readFileSync(tasksFile, 'utf-8'));
        }
    } catch (e) {
        console.error('Failed to load tasks:', e);
    }
    return [];
}

function saveTasks(tasks) {
    const tasksDir = path.join(__dirname, 'tasks');
    if (!fs.existsSync(tasksDir)) {
        fs.mkdirSync(tasksDir, { recursive: true });
    }
    fs.writeFileSync(tasksFile, JSON.stringify(tasks, null, 2));
}

// API Routes

// Upload file
app.post('/api/upload', upload.single('file'), (req, res) => {
    try {
        if (!req.file) {
            return res.status(400).json({ error: '请上传文件' });
        }
        // 解码原始文件名用于前端显示
        const decodedOriginalName = decodeFilename(req.file.originalname);
        res.json({
            success: true,
            filename: req.file.filename,
            originalName: decodedOriginalName,
            path: req.file.path
        });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Get all tasks
app.get('/api/tasks', (req, res) => {
    try {
        const tasks = loadTasks();
        res.json({ tasks });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Create task
app.post('/api/tasks', (req, res) => {
    try {
        const { novelFile, videoType, params } = req.body;

        if (!novelFile) {
            return res.status(400).json({ error: '请选择小说文件' });
        }

        const task = {
            id: uuidv4(),
            filename: novelFile,
            novelPath: path.join(sourceNovelDir, novelFile),
            videoType: videoType || 'short',
            params: {
                segmentLength: params?.segmentLength || 150,
                imageStyle: params?.imageStyle || '唯美插画',
                voiceType: params?.voiceType || '女声温柔',
                speed: params?.speed || 1.0,
                bgMusic: params?.bgMusic || '轻音乐',
                volume: params?.volume || 80,
                resolution: params?.resolution || '1080p'
            },
            status: 'pending',
            progress: 0,
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString()
        };

        const tasks = loadTasks();
        tasks.unshift(task);
        saveTasks(tasks);

        // Start generation process
        startGeneration(task);

        res.json({ taskId: task.id, status: task.status });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Get task status
app.get('/api/tasks/:id/status', (req, res) => {
    try {
        const tasks = loadTasks();
        const task = tasks.find(t => t.id === req.params.id);
        if (!task) {
            return res.status(404).json({ error: '任务不存在' });
        }
        res.json({ status: task.status, progress: task.progress });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Get single task
app.get('/api/tasks/:id', (req, res) => {
    try {
        const tasks = loadTasks();
        const task = tasks.find(t => t.id === req.params.id);
        if (!task) {
            return res.status(404).json({ error: '任务不存在' });
        }
        res.json({ task });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Delete task
app.delete('/api/tasks/:id', (req, res) => {
    try {
        let tasks = loadTasks();
        const taskIndex = tasks.findIndex(t => t.id === req.params.id);
        if (taskIndex === -1) {
            return res.status(404).json({ error: '任务不存在' });
        }

        const task = tasks[taskIndex];

        // Delete output file if exists
        if (task.outputPath && fs.existsSync(task.outputPath)) {
            fs.unlinkSync(task.outputPath);
        }

        tasks.splice(taskIndex, 1);
        saveTasks(tasks);

        res.json({ success: true });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Download video
app.get('/api/download/:filename', (req, res) => {
    try {
        const filename = req.params.filename;
        const filePath = path.join(outputVideosDir, filename);

        if (!fs.existsSync(filePath)) {
            return res.status(404).json({ error: '文件不存在' });
        }

        res.download(filePath, filename);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Generation process
function startGeneration(task) {
    const tasks = loadTasks();
    const taskIndex = tasks.findIndex(t => t.id === task.id);
    if (taskIndex === -1) return;

    tasks[taskIndex].status = 'processing';
    tasks[taskIndex].progress = 10;
    saveTasks(tasks);

    const outputFilename = `video_${task.id}.mp4`;
    const outputPath = path.join(outputVideosDir, outputFilename);

    // 映射 videoType 到 main.py 期望的类型
    const videoTypeMap = {
        'short': 'short_video',
        'douyin': 'douyin',
        'long': 'comic'
    };

    // Prepare generation script
    const mainPyPath = path.join(__dirname, '..', 'main.py');

    // For Windows, use python command
    const pythonProcess = spawn('python', [
        mainPyPath,
        '--novel', task.novelPath,
        '--output', outputPath,
        '--video-type', videoTypeMap[task.videoType] || 'short_video',
        '--segment-length', task.params.segmentLength.toString(),
        '--image-style', task.params.imageStyle,
        '--voice-type', task.params.voiceType,
        '--speed', task.params.speed.toString(),
        '--bg-music', task.params.bgMusic,
        '--volume', task.params.volume.toString(),
        '--resolution', task.params.resolution
    ]);

    let stdoutData = '';
    let stderrData = '';

    pythonProcess.stdout.on('data', (data) => {
        stdoutData += data.toString();
        // Update progress based on output
        const progressMatch = stdoutData.match(/progress:\s*(\d+)/);
        if (progressMatch) {
            const tasks = loadTasks();
            const idx = tasks.findIndex(t => t.id === task.id);
            if (idx !== -1) {
                tasks[idx].progress = parseInt(progressMatch[1]);
                tasks[idx].updatedAt = new Date().toISOString();
                saveTasks(tasks);
            }
        }
    });

    pythonProcess.stderr.on('data', (data) => {
        stderrData += data.toString();
    });

    pythonProcess.on('close', (code) => {
        const tasks = loadTasks();
        const idx = tasks.findIndex(t => t.id === task.id);
        if (idx !== -1) {
            if (code === 0 && fs.existsSync(outputPath)) {
                tasks[idx].status = 'completed';
                tasks[idx].progress = 100;
                tasks[idx].outputPath = outputPath;
                tasks[idx].outputFilename = outputFilename;
            } else {
                tasks[idx].status = 'failed';
                tasks[idx].error = stderrData || '生成失败';
            }
            tasks[idx].updatedAt = new Date().toISOString();
            saveTasks(tasks);
        }
    });

    pythonProcess.on('error', (err) => {
        const tasks = loadTasks();
        const idx = tasks.findIndex(t => t.id === task.id);
        if (idx !== -1) {
            tasks[idx].status = 'failed';
            tasks[idx].error = err.message;
            tasks[idx].updatedAt = new Date().toISOString();
            saveTasks(tasks);
        }
    });
}

// Error handler
app.use((err, req, res, next) => {
    if (err instanceof multer.MulterError) {
        res.status(400).json({ error: err.message });
    } else if (err) {
        res.status(400).json({ error: err.message });
    } else {
        next();
    }
});

app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
});
