-- init.sql
CREATE DATABASE IF NOT EXISTS task_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE task_db;

-- Таблица задач
CREATE TABLE IF NOT EXISTS tasks (
    id VARCHAR(36) PRIMARY KEY DEFAULT (UUID()),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    status ENUM('OPEN', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED') DEFAULT 'OPEN',
    priority ENUM('LOW', 'MEDIUM', 'HIGH') DEFAULT 'MEDIUM',
    assignee VARCHAR(255),
    due_date DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_status (status),
    INDEX idx_priority (priority),
    INDEX idx_assignee (assignee),
    INDEX idx_due_date (due_date),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci ROW_FORMAT=DYNAMIC;

-- Таблица для аудита (опционально)
CREATE TABLE IF NOT EXISTS task_audit_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_id VARCHAR(36) NOT NULL,
    action VARCHAR(50) NOT NULL,
    changed_by VARCHAR(255),
    old_values JSON,
    new_values JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_task_id (task_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Создаем пользователя и даем права
CREATE USER IF NOT EXISTS 'task_user'@'%' IDENTIFIED BY 'task_password';
GRANT ALL PRIVILEGES ON task_db.* TO 'task_user'@'%';
FLUSH PRIVILEGES;

-- Вставляем тестовые данные (опционально)
INSERT INTO tasks (id, title, description, status, priority, assignee) VALUES
(UUID(), 'Настроить мониторинг', 'Настроить Jaeger, Prometheus и Grafana', 'OPEN', 'HIGH', 'admin'),
(UUID(), 'Написать документацию', 'Документировать API сервиса', 'IN_PROGRESS', 'MEDIUM', 'developer'),
(UUID(), 'Протестировать производительность', 'Провести нагрузочное тестирование', 'OPEN', 'HIGH', 'tester')
ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP;