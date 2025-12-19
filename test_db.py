import asyncio
import aiomysql
from config import MYSQL_Config
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

async def test_tag_query():
    try:
        logging.info("正在连接数据库...")
        
        # 创建数据库连接池
        pool = await aiomysql.create_pool(**MYSQL_Config.config)
        
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                # 测试标签查询
                logging.info("正在查询标签...")
                sql = """
                SELECT t.*, COUNT(pt.post_id) as post_count
                FROM tags t
                LEFT JOIN post_tags pt ON t.id = pt.tag_id
                GROUP BY t.id
                ORDER BY post_count DESC, t.name
                """
                await cursor.execute(sql)
                tags = await cursor.fetchall()
                
                logging.info(f"查询到 {len(tags)} 个标签")
                for tag in tags:
                    logging.info(f"标签: {tag['id']} - {tag['name']} ({tag['post_count']}篇帖子)")
                
                # 测试直接获取所有标签
                logging.info("\n直接查询所有标签:")
                await cursor.execute("SELECT * FROM tags")
                all_tags = await cursor.fetchall()
                logging.info(f"直接查询到 {len(all_tags)} 个标签")
                for tag in all_tags:
                    logging.info(f"标签: {tag['id']} - {tag['name']} - {tag.get('description', '')}")
                
    except Exception as e:
        logging.error(f"错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'pool' in locals():
            pool.close()
            await pool.wait_closed()

# 运行测试
asyncio.run(test_tag_query())