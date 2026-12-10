# Repair Shop Telegram Bot 🤖

A telegram bot build with aiogram 3 for managing a repair shop.
It works on top of the repair shop core backend library (SQLAlchemy 2, SQLite) and keeps business logic separated from the bot interface.

## Features

* /start - start the bot and step by step action
* /new_order - create a new repair order step by step
* /orders - list of all repair orders
* /cancel - cancel the bot

## Project structure

```text
repair-shop-telegram-bot/
    bot/
        handlers/orders.py  - Order commands
    config.py               - Env vars and settings     
    db.py                   - DB session context manager
    main.py                 - TGBot entry point
.env.example                - Example env file
requirements.txt            - Dependencies
```

## Setup
```bash
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt
pip install -e ../repair-shop-core

cp .env.example .env
```

## Run
```bash 
python -m bot.main
```

## Info
Business rules, BD and models lives in **repair-shop-core**

![Python](https://img.shields.io/badge/python-3.13-blue.svg)
![aiogram](https://img.shields.io/badge/aiogram-3.x-informational.svg)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-green.svg)
