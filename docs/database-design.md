# Expense Tracker – Database Design

## 1. Introduction

This document describes the database structure of the Expense Tracker application. MySQL will be used to store user accounts and their personal expense records.

## 2. Database Name

`expense_tracker`

## 3. Users Table

Stores registered user information.

| Column | Data Type | Constraint | Description |
|---|---|---|---|
| id | INT | Primary Key, Auto Increment | Unique user ID |
| name | VARCHAR(100) | NOT NULL | User name |
| email | VARCHAR(150) | UNIQUE, NOT NULL | User email |
| password | VARCHAR(255) | NOT NULL | Hashed password |
| mfa_secret | VARCHAR(255) | NULL | MFA secret |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Account creation time |

## 4. Expenses Table

Stores expenses belonging to individual users.

| Column | Data Type | Constraint | Description |
|---|---|---|---|
| id | INT | Primary Key, Auto Increment | Unique expense ID |
| user_id | INT | Foreign Key, NOT NULL | Owner of expense |
| title | VARCHAR(150) | NOT NULL | Expense title |
| amount | DECIMAL(10,2) | NOT NULL | Expense amount |
| category | VARCHAR(100) | NOT NULL | Expense category |
| expense_date | DATE | NOT NULL | Expense date |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Record creation time |

## 5. Relationships

- One user can have multiple expenses.
- Each expense belongs to one user.
- `expenses.user_id` references `users.id`.
- Relationship: One-to-Many (1:N).

## 6. Security

- Passwords will be stored as secure hashes.
- MFA will add an extra authentication layer.
- Users can only access their own expense records.
- Foreign keys will maintain data integrity.

## 7. Database Technology

MySQL