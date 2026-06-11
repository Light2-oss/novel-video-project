const mysql = require('mysql2/promise');
require('dotenv').config();

// 数据库配置
const dbConfig = {
    host: process.env.DB_HOST || 'localhost',
    port: process.env.DB_PORT || 3306,
    user: process.env.DB_USER || 'root',
    password: process.env.DB_PASSWORD || '',
    database: process.env.DB_NAME || 'novel_video_db',
    waitForConnections: true,
    connectionLimit: 10,
    queueLimit: 0,
    enableKeepAlive: true,
    keepAliveInitialDelay: 0,
    // MySQL 8.0 认证插件兼容
    authSwitchHandler: ({ pluginName, pluginData }, cb) => {
        if (pluginName === 'caching_sha2_password') {
            // 使用默认的 caching_sha2_password 处理
            cb(null, Buffer.from(''));
        } else if (pluginName === 'mysql_native_password') {
            cb(null, Buffer.from(''));
        } else {
            cb(new Error(`Unsupported auth plugin: ${pluginName}`));
        }
    }
};

// 创建连接池
const pool = mysql.createPool(dbConfig);

// 测试连接（不指定数据库，仅验证MySQL服务是否可用）
async function testConnection() {
    try {
        const tempPool = mysql.createPool({
            host: dbConfig.host,
            port: dbConfig.port,
            user: dbConfig.user,
            password: dbConfig.password,
            waitForConnections: true,
            connectionLimit: 1
        });
        const connection = await tempPool.getConnection();
        console.log('✅ MySQL 数据库连接成功');
        connection.release();
        await tempPool.end();
        return true;
    } catch (error) {
        console.error('❌ MySQL 数据库连接失败:', error.message);
        return false;
    }
}

// 初始化数据库
async function initDatabase() {
    try {
        // 创建数据库（如果不存在）
        const tempPool = mysql.createPool({
            host: dbConfig.host,
            port: dbConfig.port,
            user: dbConfig.user,
            password: dbConfig.password,
            waitForConnections: true,
            connectionLimit: 2
        });

        await tempPool.execute(`CREATE DATABASE IF NOT EXISTS ${dbConfig.database} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci`);
        console.log(`✅ 数据库 ${dbConfig.database} 已创建或已存在`);
        await tempPool.end();

        // 创建表
        const connection = await pool.getConnection();
        
        // 任务表
        await connection.execute(`
            CREATE TABLE IF NOT EXISTS tasks (
                id VARCHAR(36) PRIMARY KEY,
                filename VARCHAR(255) NOT NULL,
                novel_path VARCHAR(500) NOT NULL,
                video_type VARCHAR(50) NOT NULL DEFAULT 'short',
                segment_length INT DEFAULT 150,
                image_style VARCHAR(100) DEFAULT '唯美插画',
                voice_type VARCHAR(100) DEFAULT '女声温柔',
                speed DECIMAL(3,1) DEFAULT 1.0,
                bg_music VARCHAR(100) DEFAULT '轻音乐',
                volume INT DEFAULT 80,
                resolution VARCHAR(50) DEFAULT '1080p',
                status VARCHAR(50) NOT NULL DEFAULT 'pending',
                progress INT DEFAULT 0,
                output_path VARCHAR(500),
                output_filename VARCHAR(255),
                error TEXT,
                duration INT DEFAULT NULL COMMENT '耗时(秒)',
                logs LONGTEXT COMMENT '生成日志',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                INDEX idx_status (status),
                INDEX idx_created_at (created_at)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        `);
        console.log('✅ tasks 表已创建');

        // 小说文件表
        await connection.execute(`
            CREATE TABLE IF NOT EXISTS novels (
                id INT AUTO_INCREMENT PRIMARY KEY,
                filename VARCHAR(255) NOT NULL UNIQUE,
                original_name VARCHAR(255),
                file_path VARCHAR(500) NOT NULL,
                file_size BIGINT,
                status VARCHAR(50) DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_filename (filename)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        `);
        console.log('✅ novels 表已创建');

        // 视频输出表
        await connection.execute(`
            CREATE TABLE IF NOT EXISTS videos (
                id INT AUTO_INCREMENT PRIMARY KEY,
                task_id VARCHAR(36) NOT NULL,
                video_type VARCHAR(50) NOT NULL,
                file_path VARCHAR(500) NOT NULL,
                file_size BIGINT,
                duration INT,
                resolution VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
                INDEX idx_task_id (task_id),
                INDEX idx_video_type (video_type)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        `);
        console.log('✅ videos 表已创建');

        connection.release();
        console.log('✅ 数据库初始化完成');
        return true;
    } catch (error) {
        console.error('❌ 数据库初始化失败:', error.message);
        return false;
    }
}

module.exports = {
    pool,
    testConnection,
    initDatabase
};
