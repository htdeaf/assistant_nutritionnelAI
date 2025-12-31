#!/usr/bin/env python3
"""
Script to check the contents of the nutrition database
"""
import sqlite3
import os

def check_database():
    db_path = 'nutrition.db'

    if not os.path.exists(db_path):
        print('[ERROR] Database file not found')
        return

    print(f'[OK] Database file found at: {os.path.abspath(db_path)}')

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Check total count
        cursor.execute('SELECT COUNT(*) FROM recipes')
        count = cursor.fetchone()[0]
        print(f'[INFO] Total recipes in database: {count}')

        if count > 0:
            print('\n[INFO] First 3 recipes:')
            cursor.execute('SELECT id, title, calories, protein, fat, carbs FROM recipes LIMIT 3')
            recipes = cursor.fetchall()
            for recipe in recipes:
                print(f'  ID: {recipe[0]}, Title: {recipe[1]}')
                print(f'  Nutrition: {recipe[2]} cal, {recipe[3]}g protein, {recipe[4]}g fat, {recipe[5]}g carbs')
                print()

        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f'[INFO] Tables in database: {[table[0] for table in tables]}')

        conn.close()

    except Exception as e:
        print(f'[ERROR] Error accessing database: {e}')

if __name__ == '__main__':
    check_database()