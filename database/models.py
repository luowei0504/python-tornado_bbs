from enum import Enum
import logging
from utils.logging import get_database_logger

# 创建日志记录器
logger = get_database_logger()

# 枚举定义
class UserStatus(int, Enum):
    """用户状态枚举"""
    NORMAL = 0  # 正常状态
    DISABLED = 1  # 账号禁用
    DELETED = 2  # 账号注销
class PostStatus(int, Enum):
    """帖子状态枚举"""
    NORMAL = 0  # 正常状态
    HIDDEN = 1  # 帖子隐藏
    DELETED = 2  # 帖子删除
class CommentStatus(int, Enum):
    """评论状态枚举"""
    NORMAL = 0  # 正常状态
    HIDDEN = 1  # 评论隐藏
    DELETED = 2  # 评论删除


# 表管理器-所有表创建sql语句
class TableManager:

    # 获取所有表类
    @classmethod
    def get_all_table_classes(cls):
        return [
            UsersTable,
            PostsTable,
            TagsTable,
            PostTagsTable,
            CommentsTable,
            ScoresTable,
            FavoritesTable,
            LikesTable,
            FollowsTable,
            NotificationsTable,
        ]

    # 生成所有表的创建SQL
    @classmethod
    def generate_all_create_sql(cls):
        return [table.generate_create_sql() for table in cls.get_all_table_classes()]

# 数据库模式生成器-根据sql进行表的创建
class DatabaseSchemaGenerator:
    @staticmethod
    #生成所有表的SQL
    def generate_all_tables_sql():
        return TableManager.generate_all_create_sql()

    @staticmethod
    #删除所有表
    def generate_drop_all_tables_sql():
        tables = [
            'likes',
            'favorites',
            'follows',
            'notifications',
            'scores',
            'comments',
            'post_tags',
            'posts',
            'tags',
            'users',
        ]
        return [f"DROP TABLE IF EXISTS `{table}`;" for table in tables]

# 表结构基类
class BaseTable:
    @classmethod
    # 获取表名
    def get_table_name(cls):
        return cls.__name__.replace('Table', '').lower()

    @classmethod
    # 生成创建表的SQL语句
    def generate_create_sql(cls):
        raise NotImplementedError("子类必须实现此方法")

# 用户表 (users)
class UsersTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `users` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户ID',
            `username` VARCHAR(50) NOT NULL COMMENT '用户名',
            `password_hash` VARCHAR(255) NOT NULL COMMENT '密码哈希',
            `email` VARCHAR(100) DEFAULT NULL COMMENT '邮箱',
            `avatar` VARCHAR(255) DEFAULT '' COMMENT '头像URL',
            `score` INT NOT NULL DEFAULT 0 COMMENT '积分',
            `status` TINYINT NOT NULL DEFAULT 0 COMMENT '状态:0=正常,1=禁用,2=注销',
            `last_login_time` DATETIME DEFAULT NULL COMMENT '最后登录时间',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            `deleted_at` DATETIME DEFAULT NULL COMMENT '注销时间',

            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_username` (`username`),
            UNIQUE KEY `uk_email` (`email`),
            INDEX `idx_status` (`status`),
            INDEX `idx_deleted_at` (`deleted_at`),
            INDEX `idx_score` (`score`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';
        """

# 帖子表 (posts)
class PostsTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `posts` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '帖子ID',
            `user_id` INT UNSIGNED NOT NULL COMMENT '用户ID',
            `title` VARCHAR(200) NOT NULL COMMENT '标题',
            `content` LONGTEXT NOT NULL COMMENT '内容',
            `status` TINYINT NOT NULL DEFAULT 0 COMMENT '状态:0=正常,1=隐藏,2=删除',
            `is_passed` BOOLEAN NOT NULL DEFAULT TRUE COMMENT '审核通过',
            `view_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '浏览数',
            `like_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '点赞数',
            `comment_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '评论数',
            `collect_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '收藏数',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            `deleted_at` DATETIME DEFAULT NULL COMMENT '删除时间',

            PRIMARY KEY (`id`),
            INDEX `idx_user_id` (`user_id`),
            INDEX `idx_status` (`status`),
            INDEX `idx_is_passed` (`is_passed`),
            INDEX `idx_created_at` (`created_at`),
            INDEX `idx_comment_count` (`comment_count`),
            INDEX `idx_deleted_at` (`deleted_at`),
            INDEX `idx_user_status_deleted` (`user_id`, `status`, `deleted_at`),
            INDEX `idx_created_deleted_passed` (`created_at`, `deleted_at`, `is_passed`),
            FULLTEXT INDEX `ft_title_content` (`title`, `content`),

            CONSTRAINT `fk_posts_user_id`
                FOREIGN KEY (`user_id`)
                REFERENCES `users` (`id`)
                ON DELETE RESTRICT
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='帖子表';
        """

# 标签表 (tags)
class TagsTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `tags` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '标签ID',
            `name` VARCHAR(50) NOT NULL COMMENT '标签名称',
            `description` VARCHAR(255) DEFAULT NULL COMMENT '描述',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_name` (`name`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='标签表';
        """

# 帖子-标签关联表 (post_tags)
class PostTagsTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `post_tags` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '关联ID',
            `post_id` INT UNSIGNED NOT NULL COMMENT '帖子ID',
            `tag_id` INT UNSIGNED NOT NULL COMMENT '标签ID',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_post_tag` (`post_id`, `tag_id`),
            INDEX `idx_post_id` (`post_id`),
            INDEX `idx_tag_id` (`tag_id`),

            CONSTRAINT `fk_post_tags_post_id`
                FOREIGN KEY (`post_id`)
                REFERENCES `posts` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE,

            CONSTRAINT `fk_post_tags_tag_id`
                FOREIGN KEY (`tag_id`)
                REFERENCES `tags` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='帖子标签关联表';
        """

# 评论表 (comments)
class CommentsTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `comments` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '评论ID',
            `user_id` INT UNSIGNED NOT NULL COMMENT '用户ID',
            `post_id` INT UNSIGNED NOT NULL COMMENT '帖子ID',
            `parent_id` INT UNSIGNED DEFAULT NULL COMMENT '父评论ID',
            `content` TEXT NOT NULL COMMENT '评论内容',
            `like_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '点赞数',
            `status` TINYINT NOT NULL DEFAULT 0 COMMENT '状态:0=正常,1=隐藏,2=删除',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
            `deleted_at` DATETIME DEFAULT NULL COMMENT '删除时间',

            PRIMARY KEY (`id`),
            INDEX `idx_user_id` (`user_id`),
            INDEX `idx_post_id` (`post_id`),
            INDEX `idx_parent_id` (`parent_id`),
            INDEX `idx_status` (`status`),
            INDEX `idx_created_at` (`created_at`),
            INDEX `idx_deleted_at` (`deleted_at`),
            INDEX `idx_post_created` (`post_id`, `created_at`),
            INDEX `idx_parent_status_deleted` (`parent_id`, `status`, `deleted_at`),

            CONSTRAINT `fk_comments_user_id`
                FOREIGN KEY (`user_id`)
                REFERENCES `users` (`id`)
                ON DELETE RESTRICT
                ON UPDATE CASCADE,

            CONSTRAINT `fk_comments_post_id`
                FOREIGN KEY (`post_id`)
                REFERENCES `posts` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE,

            CONSTRAINT `fk_comments_parent_id`
                FOREIGN KEY (`parent_id`)
                REFERENCES `comments` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='评论表';
        """

# 积分表 (scores)
class ScoresTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `scores` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '积分记录ID',
            `user_id` INT UNSIGNED NOT NULL COMMENT '用户ID',
            `value` INT NOT NULL COMMENT '积分值',
            `source_type` VARCHAR(50) NOT NULL COMMENT '来源类型',
            `source_id` INT UNSIGNED DEFAULT NULL COMMENT '来源记录ID',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

            PRIMARY KEY (`id`),
            INDEX `idx_user_id` (`user_id`),
            INDEX `idx_created_at` (`created_at`),
            INDEX `idx_user_created` (`user_id`, `created_at`),

            CONSTRAINT `fk_scores_user_id`
                FOREIGN KEY (`user_id`)
                REFERENCES `users` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='积分表';
        """

# 收藏表 (favorites)
class FavoritesTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `favorites` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '收藏ID',
            `user_id` INT UNSIGNED NOT NULL COMMENT '用户ID',
            `post_id` INT UNSIGNED NOT NULL COMMENT '帖子ID',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_user_post` (`user_id`, `post_id`),
            INDEX `idx_user_id` (`user_id`),
            INDEX `idx_post_id` (`post_id`),
            INDEX `idx_user_created` (`user_id`, `created_at`),
            INDEX `idx_post_created` (`post_id`, `created_at`),

            CONSTRAINT `fk_favorites_user_id`
                FOREIGN KEY (`user_id`)
                REFERENCES `users` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE,

            CONSTRAINT `fk_favorites_post_id`
                FOREIGN KEY (`post_id`)
                REFERENCES `posts` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='收藏表';
        """

# 点赞表 (likes)
class LikesTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `likes` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '点赞ID',
            `user_id` INT UNSIGNED NOT NULL COMMENT '用户ID',
            `post_id` INT UNSIGNED DEFAULT NULL COMMENT '帖子ID',
            `comment_id` INT UNSIGNED DEFAULT NULL COMMENT '评论ID',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_user_post` (`user_id`, `post_id`),
            UNIQUE KEY `uk_user_comment` (`user_id`, `comment_id`),
            INDEX `idx_user_id` (`user_id`),
            INDEX `idx_post_id` (`post_id`),
            INDEX `idx_comment_id` (`comment_id`),
            INDEX `idx_post_user` (`post_id`, `user_id`),
            INDEX `idx_comment_user` (`comment_id`, `user_id`),
            INDEX `idx_user_created` (`user_id`, `created_at`),

            CONSTRAINT `fk_likes_user_id`
                FOREIGN KEY (`user_id`)
                REFERENCES `users` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE,

            CONSTRAINT `fk_likes_post_id`
                FOREIGN KEY (`post_id`)
                REFERENCES `posts` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE,

            CONSTRAINT `fk_likes_comment_id`
                FOREIGN KEY (`comment_id`)
                REFERENCES `comments` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='点赞表';
        """

# 关注表 (follows)
class FollowsTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `follows` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '关注ID',
            `user_id` INT UNSIGNED NOT NULL COMMENT '关注者ID',
            `followed_user_id` INT UNSIGNED NOT NULL COMMENT '被关注者ID',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',

            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_user_followed` (`user_id`, `followed_user_id`),
            INDEX `idx_user_id` (`user_id`),
            INDEX `idx_followed_user_id` (`followed_user_id`),
            INDEX `idx_user_created` (`user_id`, `created_at`),
            INDEX `idx_followed_created` (`followed_user_id`, `created_at`),
            INDEX `idx_user_followed_created` (`user_id`, `followed_user_id`, `created_at`),

            CONSTRAINT `fk_follows_user_id`
                FOREIGN KEY (`user_id`)
                REFERENCES `users` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE,

            CONSTRAINT `fk_follows_followed_user_id`
                FOREIGN KEY (`followed_user_id`)
                REFERENCES `users` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='关注表';
        """


# 通知表 (notifications)
class NotificationsTable(BaseTable):
    @classmethod
    def generate_create_sql(cls):
        return """
        CREATE TABLE IF NOT EXISTS `notifications` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '通知ID',
            `user_id` INT UNSIGNED NOT NULL COMMENT '接收用户ID',
            `sender_id` INT UNSIGNED NOT NULL COMMENT '发送用户ID',
            `type` VARCHAR(50) NOT NULL COMMENT '通知类型',
            `content` VARCHAR(255) NOT NULL COMMENT '通知内容',
            `related_id` INT UNSIGNED DEFAULT NULL COMMENT '关联ID（帖子或评论ID）',
            `related_type` VARCHAR(50) DEFAULT NULL COMMENT '关联类型（post或comment）',
            `is_read` BOOLEAN NOT NULL DEFAULT FALSE COMMENT '是否已读',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

            PRIMARY KEY (`id`),
            INDEX `idx_user_id` (`user_id`),
            INDEX `idx_user_is_read` (`user_id`, `is_read`),
            INDEX `idx_created_at` (`created_at`),
            INDEX `idx_sender_id` (`sender_id`),

            CONSTRAINT `fk_notifications_user_id`
                FOREIGN KEY (`user_id`)
                REFERENCES `users` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE,

            CONSTRAINT `fk_notifications_sender_id`
                FOREIGN KEY (`sender_id`)
                REFERENCES `users` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='通知表';
        """
