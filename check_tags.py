import asyncio
import logging
import traceback
import pymysql

# 设置日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def check_tags():
    try:
        # 直接使用pymysql连接数据库
        logger.info("正在连接数据库...")
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='123456',
            database='tornado_bbs',
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        
        try:
            with connection.cursor() as cursor:
                # 执行查询
                logger.info("正在查询标签表...")
                sql = "SELECT * FROM tags"
                cursor.execute(sql)
                tags = cursor.fetchall()
                logger.info(f"查询到的标签: {tags}")
                
                # 如果标签表为空，插入测试标签
                if not tags:
                    logger.info("标签表为空，正在插入测试标签...")
                    test_tags = ["Python", "Tornado", "Web开发", "数据库", "编程"]
                    for tag_name in test_tags:
                        sql = "INSERT INTO tags (name) VALUES (%s)"
                        cursor.execute(sql, (tag_name,))
                    connection.commit()
                    logger.info("测试标签插入完成")
                    
                    # 再次查询
                    cursor.execute("SELECT * FROM tags")
                    tags = cursor.fetchall()
                    logger.info(f"插入后查询到的标签: {tags}")
                
        finally:
            connection.close()
            logger.info("数据库连接已关闭")
            
    except Exception as e:
        logger.error(f"检查标签时发生错误: {e}")
        logger.error(traceback.format_exc())

if __name__ == "__main__":
    asyncio.run(check_tags())
