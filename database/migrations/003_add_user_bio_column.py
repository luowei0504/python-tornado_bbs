# 迁移文件: 003_add_user_bio_column - 为用户表添加个人简介字段
# 自动生成时间: 2025-12-22 23:59:59

from typing import List
from database.migration import MigrationVersion, MigrationOperation, AddColumnOperation

# 迁移操作列表
def get_operations() -> List[MigrationOperation]:
    operations = []
    
    # 为用户表添加个人简介字段
    operations.append(AddColumnOperation(
        table_name='users',
        column_name='bio',
        column_type='TEXT',
        nullable=True,
        default=None
    ))
    
    return operations

# 迁移版本对象
migration_version = MigrationVersion(
    version_id='003_add_user_bio_column',
    name='为用户表添加个人简介字段',
    operations=get_operations()
)