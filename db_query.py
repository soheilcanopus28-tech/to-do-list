import psycopg2
from schema import db_dir
from datetime import date
def connect():
    conn = psycopg2.connect(db_dir)
    cursor = conn.cursor()
    return conn , cursor


# insert plans 
def insert_plans(user_id, slot_name, slot_date, slot_time='....'):
    conn , cursor = connect()
    cursor.execute('INSERT INTO slots (user_id, slot_name, slot_date, slot_time) VALUES (%s,%s,%s,%s)',(user_id, slot_name, slot_date, slot_time))
    conn.commit()
    conn.close()    



# select plans
def show_plans_general(user_id):
    conn , cursor = connect()
    cursor.execute('SELECT id , slot_name , slot_date , slot_time FROM slots WHERE user_id = %s ORDER BY slot_date ASC',(user_id,))
    plans = cursor.fetchall()
    conn.close()
    return plans
    

def show_plans_today(user_id , today_date):
    conn , cursor = connect()
    cursor.execute('SELECT id , slot_name , slot_time FROM slots WHERE user_id = %s AND slot_date = %s ORDER BY slot_date ASC',(user_id , today_date))
    plans = cursor.fetchall()
    conn.close()
    return plans



# delete plans
def delete_plans(plan_id):
    conn , cursor = connect()
    cursor.execute('DELETE FROM slots WHERE id = %s',(plan_id,))
    conn.commit()
    conn.close()
    

# selecting edit needed plan
def show_edit_needed_plan (plan_id):
    conn , cursor = connect()
    cursor.execute('SELECT slot_name , slot_date , slot_time FROM slots WHERE id = %s',(plan_id,))
    edit_needed_plan = cursor.fetchall()
    conn.close()
    return edit_needed_plan



# selecting edit needed plan
def edit_needed(plan_id, field ,new_value):
    conn , cursor = connect()
    if field == 'NAME':
        cursor.execute('UPDATE slots SET slot_name = %s WHERE id = %s',(new_value, plan_id))
    elif field == 'DATE':
        cursor.execute('UPDATE slots SET slot_date = %s WHERE id = %s' ,(new_value, plan_id))
    elif field == 'TIME':
        cursor.execute('UPDATE slots SET slot_time = %s WHERE id = %s' ,(new_value, plan_id))        
    conn.commit()
    conn.close()


# show edited plan 
def show_edited_plan(plan_id):
    conn , cursor = connect()
    cursor.execute('SELECT slot_name , slot_date , slot_time FROM slots WHERE id = %s',(plan_id,))
    edited_plan = cursor.fetchall()
    conn.close()
    return edited_plan


# delet_past_plans
def delete_past_plans(user_id):
    conn , cursor = connect()
    today = date.today().isoformat()
    cursor.execute('DELETE FROM slots WHERE user_id = %s AND slot_date < %s',(user_id , today))
    conn.commit()
    conn.close()
