# 迁移文件: 002_add_comment_unique_constraint - 为评论表添加用户帖子唯一约束
# 自动生成时间: 2025-12-21 22:49:42

from typing import List
from database.migration import MigrationVersion, MigrationOperation, CustomSQLOperation

# 迁移操作列表
def get_operations() -> List[MigrationOperation]:
    operations = []
    
    # 为顶级评论添加唯一约束（用户+帖子+parent_id为NULL）
    operations.append(CustomSQLOperation(
        'comments',
        up_sql="ALTER TABLE `comments` ADD UNIQUE KEY `uk_user_post_parent` (`user_id`, `post_id`, `parent_id`);",
        down_sql="ALTER TABLE `comments` DROP INDEX `uk_user_post_parent`;",
        description="为顶级评论添加用户+帖子+parent_id唯一约束"
    ))
    
    return operations

# 迁移版本对象
migration_version = MigrationVersion(
    version_id='002_add_comment_unique_constraint',
    name='为评论表添加用户帖子唯一约束',
    operations=get_operations()
)