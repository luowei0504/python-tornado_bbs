import asyncio
import logging
from services.post_service import PostService
from database import init_database

# 设置日志
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_create_post():
    try:
        logger.info("=== 开始创建测试文章 ===")
        
        # 初始化数据库连接
        await init_database()
        logger.info("数据库初始化完成")
        
        # 使用刚刚创建的测试用户ID
        user_id = 18
        title = "测试文章标题"
        content = "这是一篇测试文章的内容，用于验证编辑按钮的功能。"
        
        logger.info(f"使用用户ID {user_id} 创建文章: {title}")
        
        # 创建文章
        post = await PostService.create_post(
            user_id=user_id,
            title=title,
            content=content,
            tags=None  # 暂时不添加标签
        )
        
        if post:
            logger.info(f"文章创建成功！文章信息: {post}")
            logger.info(f"文章ID: {post['id']}")
            logger.info(f"文章标题: {post['title']}")
            logger.info(f"文章作者ID: {post['user_id']}")
        else:
            logger.error("文章创建失败")
        
        logger.info("\n=== 创建测试文章完成 ===")
        
    except Exception as e:
        logger.error(f"测试过程中发生错误: {e}", exc_info=True)

if __name__ == "__main__":
    asyncio.run(test_create_post())