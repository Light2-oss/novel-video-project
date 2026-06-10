const { testConnection, initDatabase } = require('./db');

async function main() {
    console.log('🚀 开始初始化数据库...\n');
    
    // 测试连接
    const connected = await testConnection();
    if (!connected) {
        console.log('\n⚠️ 请检查 MySQL 服务是否启动，以及配置是否正确');
        console.log('默认配置: host=localhost, port=3306, user=root, password=空');
        console.log('如需修改配置，请编辑 server/db.js 文件或使用环境变量');
        process.exit(1);
    }
    
    // 初始化数据库和表
    const initialized = await initDatabase();
    if (!initialized) {
        process.exit(1);
    }
    
    console.log('\n✅ 数据库初始化完成！');
    process.exit(0);
}

main().catch(console.error);
