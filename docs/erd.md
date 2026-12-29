# Expense Tracker – Entity Relationship Diagram (ERD)

## 1. Overview

This document defines the Entity Relationship Diagram (ERD) for the Expense Tracker application. The database is named `expense_tracker` (MySQL) and consists of two core tables: `users` and `expenses`, connected by a One-to-Many (`1:N`) relationship.

## 2. Entity Relationship Diagram

```mermaid
erDiagram
    users ||--o{ expenses : "owns"

    users {
        INT id PK "Auto Increment"
        VARCHAR(100) name "NOT NULL"
        VARCHAR(150) email UK "NOT NULL"
        VARCHAR(255) password "NOT NULL, Hashed"
        VARCHAR(255) mfa_secret "NULL, Encrypted TOTP Secret"
        TIMESTAMP created_at "DEFAULT CURRENT_TIMESTAMP"
    }

    expenses {
        INT id PK "Auto Increment"
        INT user_id FK "NOT NULL, References users.id"
        VARCHAR(150) title "NOT NULL"
        DECIMAL amount "NOT NULL, DECIMAL(10,2)"
        VARCHAR(100) category "NOT NULL"
        DATE expense_date "NOT NULL"
        TIMESTAMP created_at "DEFAULT CURRENT_TIMESTAMP"
    }
```

## 3. Table & Attribute Descriptions

### 3.1 `users` Table

Stores account credentials, profile information, and Multi-Factor Authentication (MFA) configuration for registered users.

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | `INT` | `PRIMARY KEY`, `AUTO_INCREMENT` | Unique identifier for each user. |
| `name` | `VARCHAR(100)` | `NOT NULL` | Full name or display name of the user. |
| `email` | `VARCHAR(150)` | `UNIQUE`, `NOT NULL` | Unique email address used for login. |
| `password` | `VARCHAR(255)` | `NOT NULL` | Securely hashed user password (never stored in plaintext). |
| `mfa_secret` | `VARCHAR(255)` | `NULL` | TOTP secret key for 6-digit authenticator verification; must be encrypted at rest and securely protected; nullable until MFA is enabled. |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Timestamp of when the user account was created. |

### 3.2 `expenses` Table

Stores individual expense records created by users.

| Attribute | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | `INT` | `PRIMARY KEY`, `AUTO_INCREMENT` | Unique identifier for each expense record. |
| `user_id` | `INT` | `FOREIGN KEY`, `NOT NULL` | References `users(id)` to associate the expense with its owner. |
| `title` | `VARCHAR(150)` | `NOT NULL` | Short description or title of the expense. |
| `amount` | `DECIMAL(10,2)` | `NOT NULL` | Monetary value of the expense with 2 decimal places. |
| `category` | `VARCHAR(100)` | `NOT NULL` | Category label (e.g., Food, Transport, Utilities). |
| `expense_date` | `DATE` | `NOT NULL` | Date when the expense occurred. |
| `created_at` | `TIMESTAMP` | `DEFAULT CURRENT_TIMESTAMP` | Timestamp of when the expense record was created. |

## 4. Relationship & Referential Integrity

- **Cardinality (One-to-Many / `1:N`)**: One user in `users` can own zero or many records in `expenses`, while each record in `expenses` belongs to exactly one user.
- **Referential Integrity**:
  - `expenses.user_id` is a Foreign Key referencing `users.id`.
  - Every expense must reference an existing, valid user (`NOT NULL`).
  - Orphaned expense records are prevented by the foreign key constraint.
  - Deleting a user account should either cascade-delete their associated expenses (`ON DELETE CASCADE`) or be restricted until expenses are handled, ensuring no dangling references remain.

## 5. User Data Isolation

- Every row in `expenses` is scoped to a specific `user_id`.
- Application queries for viewing, updating, or deleting expenses must always filter by both the expense `id` and the authenticated user's `user_id` (e.g., `WHERE id = ? AND user_id = ?`).
- This guarantees that users can only read or modify their own financial records and cannot access another user's data.
