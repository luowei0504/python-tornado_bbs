# 迁移文件: 001_initial - 创建初始表结构
            # 自动生成时间: 2025-12-29 00:59:58

from typing import List
from database.migration import MigrationVersion, MigrationOperation, CreateTableOperation

# 迁移操作列表
def get_operations() -> List[MigrationOperation]:
    operations = []

    # 创建表 users
    operations.append(CreateTableOperation('users', '''
        CREATE TABLE IF NOT EXISTS `users` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'用户ID\',
            `username` VARCHAR(50) NOT NULL COMMENT \'用户名\',
            `password_hash` VARCHAR(255) NOT NULL COMMENT \'密码哈希\',
            `email` VARCHAR(100) DEFAULT NULL COMMENT \'邮箱\',
            `avatar` VARCHAR(255) DEFAULT \'\' COMMENT \'头像URL\',
            `score` INT NOT NULL DEFAULT 0 COMMENT \'积分\',
            `status` TINYINT NOT NULL DEFAULT 0 COMMENT \'状态:0=正常,1=禁用,2=注销\',
            `last_login_time` DATETIME DEFAULT NULL COMMENT \'最后登录时间\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT \'更新时间\',
            `deleted_at` DATETIME DEFAULT NULL COMMENT \'注销时间\',

            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_username` (`username`),
            UNIQUE KEY `uk_email` (`email`),
            INDEX `idx_status` (`status`),
            INDEX `idx_deleted_at` (`deleted_at`),
            INDEX `idx_score` (`score`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'用户表\';
        '''))
    # 创建表 posts
    operations.append(CreateTableOperation('posts', '''
        CREATE TABLE IF NOT EXISTS `posts` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'帖子ID\',
            `user_id` INT UNSIGNED NOT NULL COMMENT \'用户ID\',
            `title` VARCHAR(200) NOT NULL COMMENT \'标题\',
            `content` LONGTEXT NOT NULL COMMENT \'内容\',
            `status` TINYINT NOT NULL DEFAULT 0 COMMENT \'状态:0=正常,1=隐藏,2=删除\',
            `is_passed` BOOLEAN NOT NULL DEFAULT TRUE COMMENT \'审核通过\',
            `view_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT \'浏览数\',
            `like_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT \'点赞数\',
            `comment_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT \'评论数\',
            `collect_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT \'收藏数\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT \'更新时间\',
            `deleted_at` DATETIME DEFAULT NULL COMMENT \'删除时间\',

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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'帖子表\';
        '''))
    # 创建表 tags
    operations.append(CreateTableOperation('tags', '''
        CREATE TABLE IF NOT EXISTS `tags` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'标签ID\',
            `name` VARCHAR(50) NOT NULL COMMENT \'标签名称\',
            `description` VARCHAR(255) DEFAULT NULL COMMENT \'描述\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT \'更新时间\',

            PRIMARY KEY (`id`),
            UNIQUE KEY `uk_name` (`name`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'标签表\';
        '''))
    # 创建表 post_tags
    operations.append(CreateTableOperation('post_tags', '''
        CREATE TABLE IF NOT EXISTS `post_tags` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'关联ID\',
            `post_id` INT UNSIGNED NOT NULL COMMENT \'帖子ID\',
            `tag_id` INT UNSIGNED NOT NULL COMMENT \'标签ID\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT \'更新时间\',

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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'帖子标签关联表\';
        '''))
    # 创建表 comments
    operations.append(CreateTableOperation('comments', '''
        CREATE TABLE IF NOT EXISTS `comments` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'评论ID\',
            `user_id` INT UNSIGNED NOT NULL COMMENT \'用户ID\',
            `post_id` INT UNSIGNED NOT NULL COMMENT \'帖子ID\',
            `parent_id` INT UNSIGNED DEFAULT NULL COMMENT \'父评论ID\',
            `content` TEXT NOT NULL COMMENT \'评论内容\',
            `like_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT \'点赞数\',
            `status` TINYINT NOT NULL DEFAULT 0 COMMENT \'状态:0=正常,1=隐藏,2=删除\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT \'更新时间\',
            `deleted_at` DATETIME DEFAULT NULL COMMENT \'删除时间\',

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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'评论表\';
        '''))
    # 创建表 scores
    operations.append(CreateTableOperation('scores', '''
        CREATE TABLE IF NOT EXISTS `scores` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'积分记录ID\',
            `user_id` INT UNSIGNED NOT NULL COMMENT \'用户ID\',
            `value` INT NOT NULL COMMENT \'积分值\',
            `source_type` VARCHAR(50) NOT NULL COMMENT \'来源类型\',
            `source_id` INT UNSIGNED DEFAULT NULL COMMENT \'来源记录ID\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT \'更新时间\',

            PRIMARY KEY (`id`),
            INDEX `idx_user_id` (`user_id`),
            INDEX `idx_created_at` (`created_at`),
            INDEX `idx_user_created` (`user_id`, `created_at`),

            CONSTRAINT `fk_scores_user_id`
                FOREIGN KEY (`user_id`)
                REFERENCES `users` (`id`)
                ON DELETE CASCADE
                ON UPDATE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'积分表\';
        '''))
    # 创建表 favorites
    operations.append(CreateTableOperation('favorites', '''
        CREATE TABLE IF NOT EXISTS `favorites` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'收藏ID\',
            `user_id` INT UNSIGNED NOT NULL COMMENT \'用户ID\',
            `post_id` INT UNSIGNED NOT NULL COMMENT \'帖子ID\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',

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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'收藏表\';
        '''))
    # 创建表 likes
    operations.append(CreateTableOperation('likes', '''
        CREATE TABLE IF NOT EXISTS `likes` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'点赞ID\',
            `user_id` INT UNSIGNED NOT NULL COMMENT \'用户ID\',
            `post_id` INT UNSIGNED DEFAULT NULL COMMENT \'帖子ID\',
            `comment_id` INT UNSIGNED DEFAULT NULL COMMENT \'评论ID\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',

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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'点赞表\';
        '''))
    # 创建表 follows
    operations.append(CreateTableOperation('follows', '''
        CREATE TABLE IF NOT EXISTS `follows` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'关注ID\',
            `user_id` INT UNSIGNED NOT NULL COMMENT \'关注者ID\',
            `followed_user_id` INT UNSIGNED NOT NULL COMMENT \'被关注者ID\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',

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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'关注表\';
        '''))
    # 创建表 notifications
    operations.append(CreateTableOperation('notifications', '''
        CREATE TABLE IF NOT EXISTS `notifications` (
            `id` INT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT \'通知ID\',
            `user_id` INT UNSIGNED NOT NULL COMMENT \'接收用户ID\',
            `sender_id` INT UNSIGNED NOT NULL COMMENT \'发送用户ID\',
            `type` VARCHAR(50) NOT NULL COMMENT \'通知类型\',
            `content` VARCHAR(255) NOT NULL COMMENT \'通知内容\',
            `related_id` INT UNSIGNED DEFAULT NULL COMMENT \'关联ID（帖子或评论ID）\',
            `related_type` VARCHAR(50) DEFAULT NULL COMMENT \'关联类型（post或comment）\',
            `is_read` BOOLEAN NOT NULL DEFAULT FALSE COMMENT \'是否已读\',
            `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT \'创建时间\',
            `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT \'更新时间\',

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
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT=\'通知表\';
        '''))

    return operations

# 迁移版本对象
migration_version = MigrationVersion(
    version_id='001_initial',
    name='创建初始表结构',
    operations=get_operations()
)
