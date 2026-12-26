SELECT VERSION();
CREATE DATABASE IF NOT EXISTS devpilot_db;

USE devpilot_db;

SELECT DATABASE();
USE devpilot_db;
SELECT DATABASE();
SELECT VERSION();
SHOW TABLES;
USE devpilot_db;
SELECT DATABASE();
SELECT USER();
SELECT @@port;
SELECT VERSION();
SELECT
    DATABASE() AS database_name,
    USER() AS username,
    @@port AS port,
    VERSION() AS mysql_version;
    CREATE USER 'devpilot_user'@'localhost'
IDENTIFIED BY RANDOM PASSWORD;
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, INDEX
ON `devpilot\_db`.*
TO 'devpilot_user'@'localhost';

SHOW GRANTS FOR 'devpilot_user'@'localhost';
SELECT User, Host, account_locked
FROM mysql.user
WHERE User = 'devpilot_user';