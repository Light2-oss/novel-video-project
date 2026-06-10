const express = require('express');
const cors = require('cors');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { spawn } = require('child_process');
const { v4: uuidv4 } = require('uuid');
const { pool, testConnection, initDatabase } = require('./db');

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
// 静态文件服务 - 支持子文件夹中的视频
app.use('/output_videos', express.static(path.join(__dirname, '..', 'output_videos')));

// 添加一个路由来处理子文件夹中的视频
app.get('/output_videos/:type/:filename', (req, res) => {
    const { type, filename } = req.params;
    const filePath = path.join(outputVideosDir, type, filename);
    
    if (!fs.existsSync(filePath)) {
        return res.status(404).json({ error: '文件不存在' });
    }
    
    res.sendFile(filePath);
});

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

// 数据库操作函数
async function createTask(taskData) {
    const {
        id, filename, novelPath, videoType, params,
        status, progress
    } = taskData;
    
    const [result] = await pool.execute(
        `INSERT INTO tasks (id, filename, novel_path, video_type, segment_length, image_style, 
         voice_type, speed, bg_music, volume, resolution, status, progress) 
         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
        [
            id, filename, novelPath, videoType || 'short',
            params?.segmentLength || 150,
            params?.imageStyle || '唯美插画',
            params?.voiceType || '女声温柔',
            params?.speed || 1.0,
            params?.bgMusic || '轻音乐',
            params?.volume || 80,
            params?.resolution || '1080p',
            status || 'pending',
            progress || 0
        ]
    );
    return result;
}

async function getAllTasks() {
    const [rows] = await pool.execute(
        `SELECT * FROM tasks ORDER BY created_at DESC`
    );
    return rows.map(row => ({
        id: row.id,
        filename: row.filename,
        novelPath: row.novel_path,
        videoType: row.video_type,
        params: {
            segmentLength: row.segment_length,
            imageStyle: row.image_style,
            voiceType: row.voice_type,
            speed: row.speed,
            bgMusic: row.bg_music,
            volume: row.volume,
            resolution: row.resolution
        },
        status: row.status,
        progress: row.progress,
        outputPath: row.output_path,
        outputFilename: row.output_filename,
        error: row.error,
        createdAt: row.created_at,
        updatedAt: row.updated_at
    }));
}

async function getTaskById(id) {
    const [rows] = await pool.execute(
        `SELECT * FROM tasks WHERE id = ?`,
        [id]
    );
    if (rows.length === 0) return null;
    
    const row = rows[0];
    return {
        id: row.id,
        filename: row.filename,
        novelPath: row.novel_path,
        videoType: row.video_type,
        params: {
            segmentLength: row.segment_length,
            imageStyle: row.image_style,
            voiceType: row.voice_type,
            speed: row.speed,
            bgMusic: row.bg_music,
            volume: row.volume,
            resolution: row.resolution
        },
        status: row.status,
        progress: row.progress,
        outputPath: row.output_path,
        outputFilename: row.output_filename,
        error: row.error,
        createdAt: row.created_at,
        updatedAt: row.updated_at
    };
}

async function updateTaskStatus(id, updates) {
    const fields = [];
    const values = [];
    
    if (updates.status !== undefined) {
        fields.push('status = ?');
        values.push(updates.status);
    }
    if (updates.progress !== undefined) {
        fields.push('progress = ?');
        values.push(updates.progress);
    }
    if (updates.outputPath !== undefined) {
        fields.push('output_path = ?');
        values.push(updates.outputPath);
    }
    if (updates.outputFilename !== undefined) {
        fields.push('output_filename = ?');
        values.push(updates.outputFilename);
    }
    if (updates.error !== undefined) {
        fields.push('error = ?');
        values.push(updates.error);
    }
    
    if (fields.length === 0) return;
    
    values.push(id);
    const [result] = await pool.execute(
        `UPDATE tasks SET ${fields.join(', ')} WHERE id = ?`,
        values
    );
    return result;
}

async function deleteTask(id) {
    const [result] = await pool.execute(
        `DELETE FROM tasks WHERE id = ?`,
        [id]
    );
    return result;
}

async function saveVideoRecord(videoInfo) {
    const [result] = await pool.execute(
        `INSERT INTO videos (task_id, video_type, file_path, file_size, duration, resolution) 
         VALUES (?, ?, ?, ?, ?, ?)`,
        [
            videoInfo.taskId,
            videoInfo.videoType,
            videoInfo.filePath,
            videoInfo.fileSize,
            videoInfo.duration,
            videoInfo.resolution
        ]
    );
    return result;
}

async function saveNovelFile(fileInfo) {
    const [result] = await pool.execute(
        `INSERT INTO novels (filename, original_name, file_path, file_size) 
         VALUES (?, ?, ?, ?)
         ON DUPLICATE KEY UPDATE 
         original_name = VALUES(original_name),
         file_path = VALUES(file_path),
         file_size = VALUES(file_size)`,
        [fileInfo.filename, fileInfo.originalName, fileInfo.path, fileInfo.size]
    );
    return result;
}

// API Routes

// Upload file
app.post('/api/upload', upload.single('file'), async (req, res) => {
    try {
        if (!req.file) {
            return res.status(400).json({ error: '请上传文件' });
        }
        // 解码原始文件名用于前端显示
        const decodedOriginalName = decodeFilename(req.file.originalname);
        
        // 保存到数据库
        await saveNovelFile({
            filename: req.file.filename,
            originalName: decodedOriginalName,
            path: req.file.path,
            size: req.file.size
        });
        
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
app.get('/api/tasks', async (req, res) => {
    try {
        const tasks = await getAllTasks();
        res.json({ tasks });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Create task
app.post('/api/tasks', async (req, res) => {
    try {
        const { novelFile, videoType, params } = req.body;

        if (!novelFile) {
            return res.status(400).json({ error: '请选择小说文件' });
        }

        const task = {
            id: uuidv4(),
            filename: novelFile,
            novelPath: path.join(sourceNovelDir, novelFile),
            videoType: videoType || 'douyin',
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

        await createTask(task);

        // Start generation process
        startGeneration(task);

        res.json({ taskId: task.id, status: task.status });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Get task status
app.get('/api/tasks/:id/status', async (req, res) => {
    try {
        const task = await getTaskById(req.params.id);
        if (!task) {
            return res.status(404).json({ error: '任务不存在' });
        }
        res.json({ status: task.status, progress: task.progress });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Get single task
app.get('/api/tasks/:id', async (req, res) => {
    try {
        const task = await getTaskById(req.params.id);
        if (!task) {
            return res.status(404).json({ error: '任务不存在' });
        }
        res.json({ task });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Delete task
app.delete('/api/tasks/:id', async (req, res) => {
    try {
        const task = await getTaskById(req.params.id);
        if (!task) {
            return res.status(404).json({ error: '任务不存在' });
        }

        // Delete output file if exists
        if (task.outputPath && fs.existsSync(task.outputPath)) {
            fs.unlinkSync(task.outputPath);
        }

        await deleteTask(req.params.id);

        res.json({ success: true });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Download video
app.get('/api/download/:filename', (req, res) => {
    try {
        const filename = req.params.filename;
        
        // 先在子文件夹中查找
        const videoTypes = ['douyin', 'fanqie_ai', 'anime'];
        let filePath = null;
        
        for (const type of videoTypes) {
            const typeDir = path.join(outputVideosDir, type);
            const possiblePath = path.join(typeDir, filename);
            if (fs.existsSync(possiblePath)) {
                filePath = possiblePath;
                break;
            }
        }
        
        // 如果没找到，再检查根目录（兼容旧文件）
        if (!filePath) {
            const rootPath = path.join(outputVideosDir, filename);
            if (fs.existsSync(rootPath)) {
                filePath = rootPath;
            }
        }

        if (!filePath) {
            return res.status(404).json({ error: '文件不存在' });
        }

        res.download(filePath, filename);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Generation process
async function startGeneration(task) {
    await updateTaskStatus(task.id, { status: 'processing', progress: 10 });

    // 根据视频类型创建子文件夹
    const videoTypeDir = path.join(outputVideosDir, task.videoType);
    if (!fs.existsSync(videoTypeDir)) {
        fs.mkdirSync(videoTypeDir, { recursive: true });
    }

    const outputFilename = `video_${task.id}.mp4`;
    const outputPath = path.join(videoTypeDir, outputFilename);

    // 映射 videoType 到 main.py 期望的类型
    const videoTypeMap = {
        'douyin': 'douyin',
        'fanqie_ai': 'fanqie_ai',
        'anime': 'anime'
    };

    // Prepare generation script
    const mainPyPath = path.join(__dirname, '..', 'main.py');

    // For Windows, use python command
    const pythonProcess = spawn('python', [
        mainPyPath,
        '--novel', task.novelPath,
        '--output', outputPath,
        '--video-type', videoTypeMap[task.videoType] || 'douyin',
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

    pythonProcess.stdout.on('data', async (data) => {
        stdoutData += data.toString();
        // Update progress based on output
        const progressMatch = stdoutData.match(/progress:\s*(\d+)/);
        if (progressMatch) {
            await updateTaskStatus(task.id, { 
                progress: parseInt(progressMatch[1]) 
            });
        }
    });

    pythonProcess.stderr.on('data', (data) => {
        stderrData += data.toString();
    });

    pythonProcess.on('close', async (code) => {
        if (code === 0 && fs.existsSync(outputPath)) {
            // 获取视频文件信息
            const stats = fs.statSync(outputPath);
            const fileSize = stats.size;
            
            // 保存视频记录到数据库
            try {
                await saveVideoRecord({
                    taskId: task.id,
                    videoType: task.videoType,
                    filePath: outputPath,
                    fileSize: fileSize,
                    duration: null,  // 可以通过ffprobe获取，暂时不获取
                    resolution: task.params?.resolution || '1080p'
                });
                console.log(`视频记录已保存到数据库: ${outputPath}`);
            } catch (dbError) {
                console.error('保存视频记录失败:', dbError.message);
            }
            
            await updateTaskStatus(task.id, { 
                status: 'completed', 
                progress: 100,
                outputPath: outputPath,
                outputFilename: outputFilename
            });
        } else {
            await updateTaskStatus(task.id, { 
                status: 'failed',
                error: stderrData || '生成失败'
            });
        }
    });

    pythonProcess.on('error', async (err) => {
        await updateTaskStatus(task.id, { 
            status: 'failed',
            error: err.message
        });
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

// 初始化数据库并启动服务器
async function startServer() {
    // 测试数据库连接
    const connected = await testConnection();
    if (!connected) {
        console.log('⚠️ 数据库连接失败，请检查 MySQL 配置');
        console.log('如需修改配置，请编辑 server/db.js 文件');
        process.exit(1);
    }
    
    // 初始化数据库
    const initialized = await initDatabase();
    if (!initialized) {
        console.log('⚠️ 数据库初始化失败');
        process.exit(1);
    }
    
    // 启动服务器
    app.listen(PORT, () => {
        console.log(`Server running on http://localhost:${PORT}`);
    });
}

startServer().catch(console.error);
