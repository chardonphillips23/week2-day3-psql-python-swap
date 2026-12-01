# Week 2 Day 3 — PSQL Python Swap

## Application Idea
A daily wellness check-in and habit tracking setup that separates daily check-in records from habit logging across two PostgreSQL databases.

## Database Schema & Relationships
- **`wellness_daily`**
  - `users` (`id` SERIAL PRIMARY KEY, `name` TEXT, `goal` TEXT)
  - `check_ins` (`id` SERIAL PRIMARY KEY, `user_id` INTEGER REFERENCES `users(id)` ON DELETE CASCADE, `mood_score` INTEGER, `notes` TEXT) — `check_ins.user_id` references `users.id` (many check-ins per user).
- **`wellness_habits`**
  - `habits` (`id` SERIAL PRIMARY KEY, `name` TEXT, `category` TEXT)
  - `habit_logs` (`id` SERIAL PRIMARY KEY, `habit_id` INTEGER REFERENCES `habits(id)` ON DELETE CASCADE, `completed` BOOLEAN, `log_date` DATE) — `habit_logs.habit_id` references `habits.id` (many logs per habit).

## Challenges & How They Were Addressed
- Installed `psycopg[binary]` (`3.3.9`) in Python and verified connectivity against local PostgreSQL 17.12.
- Enabled `autocommit = True` on the initial PostgreSQL connection before running `CREATE DATABASE`, while using explicit `conn.commit()` for table creation and CRUD write operations.

## Partner Feedback
- [Add any specific notes or suggestions from testing your partner's script, or drop their `.py` script into this folder and commit it as well.]
