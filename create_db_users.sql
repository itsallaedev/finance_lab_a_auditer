-- Dedicated, least-privilege MariaDB accounts for the Finance Lab API
-- Run as root: sudo mariadb < create_db_users.sql

CREATE USER IF NOT EXISTS 'finance_lecteur'@'localhost' IDENTIFIED BY 'CHANGE_ME_LECTEUR';
GRANT SELECT ON finance_lab.clients TO 'finance_lecteur'@'localhost';
GRANT SELECT ON finance_lab.comptes TO 'finance_lecteur'@'localhost';
GRANT SELECT ON finance_lab.transactions TO 'finance_lecteur'@'localhost';

CREATE USER IF NOT EXISTS 'finance_gestionnaire'@'localhost' IDENTIFIED BY 'CHANGE_ME_GESTIONNAIRE';
GRANT SELECT, INSERT, UPDATE ON finance_lab.clients TO 'finance_gestionnaire'@'localhost';
GRANT SELECT, INSERT, UPDATE ON finance_lab.comptes TO 'finance_gestionnaire'@'localhost';
GRANT SELECT, INSERT ON finance_lab.transactions TO 'finance_gestionnaire'@'localhost';

CREATE USER IF NOT EXISTS 'finance_admin'@'localhost' IDENTIFIED BY 'CHANGE_ME_ADMIN';
GRANT ALL PRIVILEGES ON finance_lab.* TO 'finance_admin'@'localhost';

FLUSH PRIVILEGES;
