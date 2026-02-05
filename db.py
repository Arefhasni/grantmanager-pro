import mysql.connector
import os
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    """Establishes and returns a database connection."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "grant_system"),
        port=int(os.getenv("DB_PORT", 5222))
    )

def run_query(query, params=None, fetch_all=True, fetch_one=False, commit=False):
    """
    Helper function to run SQL queries.
    Handles connection opening/closing and errors.
    """
    conn = None
    cursor = None
    result = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params)

        if commit:
            conn.commit()
            result = True
        elif fetch_one:
            result = cursor.fetchone()
        elif fetch_all:
            result = cursor.fetchall()
        
        return result
        
    except mysql.connector.Error as err:
        st.error(f"Database Error: {err}")
        return None
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

def get_departments():
    return run_query("SELECT * FROM departments")