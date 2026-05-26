-- =====================================================
-- 个人财务记账系统数据库DDL脚本
-- 数据库: MySQL 5.7+
-- =====================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS `finance_db`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE `finance_db`;

-- =====================================================
-- 用户账户表 (accounts)
-- 存储用户登录信息和基本资料
-- =====================================================
CREATE TABLE IF NOT EXISTS `accounts` (
    `id`            BIGINT UNSIGNED     NOT NULL AUTO_INCREMENT   COMMENT '用户唯一标识',
    `username`      VARCHAR(50)         NOT NULL                   COMMENT '用户名，登录用',
    `password_hash` VARCHAR(255)        NOT NULL                   COMMENT '密码哈希值(使用werkzeug加密)',
    `email`         VARCHAR(100)        DEFAULT NULL               COMMENT '邮箱地址',
    `nickname`      VARCHAR(50)         DEFAULT NULL               COMMENT '昵称，用于显示',
    `created_at`    DATETIME            NOT NULL DEFAULT CURRENT_TIMESTAMP    COMMENT '账户创建时间',
    `updated_at`    DATETIME            NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP  COMMENT '账户最后更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_username` (`username`),
    KEY `idx_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户账户表';

-- =====================================================
-- 交易分类表 (categories)
-- 存储收支分类，支持用户自定义
-- =====================================================
CREATE TABLE IF NOT EXISTS `categories` (
    `id`            BIGINT UNSIGNED     NOT NULL AUTO_INCREMENT   COMMENT '分类唯一标识',
    `account_id`    BIGINT UNSIGNED     DEFAULT NULL               COMMENT '所属用户ID，NULL表示系统默认分类',
    `name`          VARCHAR(50)         NOT NULL                   COMMENT '分类名称，如：餐饮、工资',
    `type`          ENUM('income','expense')  NOT NULL            COMMENT '分类类型：income=收入，expense=支出',
    `icon`          VARCHAR(50)         DEFAULT 'folder'           COMMENT '图标标识(emoji或icon名称)',
    `sort_order`    INT                 DEFAULT 0                  COMMENT '排序顺序，数字越小越靠前',
    `is_default`    TINYINT(1)          DEFAULT 0                  COMMENT '是否为默认分类：0=否，1=是',
    `created_at`    DATETIME            NOT NULL DEFAULT CURRENT_TIMESTAMP    COMMENT '分类创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_account_id` (`account_id`),
    KEY `idx_type` (`type`),
    CONSTRAINT `fk_category_account` FOREIGN KEY (`account_id`) REFERENCES `accounts` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='交易分类表';

-- =====================================================
-- 交易记录表 (transactions)
-- 存储每一笔收入或支出的详细信息
-- =====================================================
CREATE TABLE IF NOT EXISTS `transactions` (
    `id`            BIGINT UNSIGNED     NOT NULL AUTO_INCREMENT   COMMENT '交易唯一标识',
    `account_id`    BIGINT UNSIGNED     NOT NULL                   COMMENT '所属用户ID',
    `category_id`   BIGINT UNSIGNED     NOT NULL                   COMMENT '分类ID',
    `amount`        DECIMAL(12,2)       NOT NULL                   COMMENT '交易金额，正数表示收入/支出金额',
    `type`          ENUM('income','expense')  NOT NULL            COMMENT '交易类型：income=收入，expense=支出',
    `transaction_date` DATE             NOT NULL                   COMMENT '交易发生日期',
    `note`          VARCHAR(500)        DEFAULT NULL               COMMENT '交易备注说明',
    `created_at`    DATETIME            NOT NULL DEFAULT CURRENT_TIMESTAMP    COMMENT '记录创建时间',
    `updated_at`    DATETIME            NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP  COMMENT '记录最后更新时间',
    PRIMARY KEY (`id`),
    KEY `idx_account_id` (`account_id`),
    KEY `idx_category_id` (`category_id`),
    KEY `idx_transaction_date` (`transaction_date`),
    KEY `idx_type` (`type`),
    KEY `idx_account_date` (`account_id`, `transaction_date`),
    CONSTRAINT `fk_transaction_account` FOREIGN KEY (`account_id`) REFERENCES `accounts` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_transaction_category` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='交易记录表';

-- =====================================================
-- 月度预算表 (budgets)
-- 存储用户每月各分类的预算金额
-- 联合唯一约束: 每月同一用户同一分类只能有一条预算记录
-- =====================================================
CREATE TABLE IF NOT EXISTS `budgets` (
    `id`            BIGINT UNSIGNED     NOT NULL AUTO_INCREMENT   COMMENT '预算记录唯一标识',
    `account_id`    BIGINT UNSIGNED     NOT NULL                   COMMENT '所属用户ID',
    `category_id`   BIGINT UNSIGNED     NOT NULL                   COMMENT '支出分类ID',
    `year_month`    CHAR(7)             NOT NULL                   COMMENT '预算年月，格式YYYY-MM',
    `budget_amount` DECIMAL(12,2)       NOT NULL DEFAULT 0.00      COMMENT '预算金额',
    `created_at`    DATETIME            NOT NULL DEFAULT CURRENT_TIMESTAMP    COMMENT '记录创建时间',
    `updated_at`    DATETIME            NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP  COMMENT '记录最后更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_account_category_month` (`account_id`, `category_id`, `year_month`)  COMMENT '联合唯一约束：同一用户同一分类每月只能有一条预算',
    KEY `idx_account_id` (`account_id`),
    KEY `idx_category_id` (`category_id`),
    KEY `idx_year_month` (`year_month`),
    CONSTRAINT `fk_budget_account` FOREIGN KEY (`account_id`) REFERENCES `accounts` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_budget_category` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='月度预算表';

-- =====================================================
-- 初始化默认分类数据
-- =====================================================
INSERT INTO `categories` (`account_id`, `name`, `type`, `icon`, `sort_order`, `is_default`) VALUES
(NULL, '餐饮', 'expense', '🍔', 1, 1),
(NULL, '交通', 'expense', '🚗', 2, 1),
(NULL, '购物', 'expense', '🛒', 3, 1),
(NULL, '娱乐', 'expense', '🎮', 4, 1),
(NULL, '医疗', 'expense', '💊', 5, 1),
(NULL, '教育', 'expense', '📚', 6, 1),
(NULL, '住房', 'expense', '🏠', 7, 1),
(NULL, '通讯', 'expense', '📱', 8, 1),
(NULL, '其他支出', 'expense', '📦', 99, 1),
(NULL, '工资', 'income', '💰', 1, 1),
(NULL, '奖金', 'income', '🎁', 2, 1),
(NULL, '投资收益', 'income', '📈', 3, 1),
(NULL, '兼职', 'income', '💼', 4, 1),
(NULL, '其他收入', 'income', '💎', 99, 1);
