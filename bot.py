from telebot import TeleBot , types
import telebot
import db_query
import os 
from dotenv import load_dotenv
from datetime import date
import time
import flask
from flask import request
from schema import db_tables

load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')

bot = TeleBot(BOT_TOKEN)
app = flask.Flask(__name__)


user_state = {}
markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
markup.add('➕Add Plans' , '📋Show List', '✏Edit Plans',row_width=2)


@bot.message_handler(commands=['start'])
def welcome(message):
    bot.send_message(message.chat.id , 'WELCOME! to to_do \nhere you can organize and manage all your plans.\nnow what do you want to do? ',reply_markup=markup)

# FIRST BUTTON (add plans)
@bot.message_handler(func= lambda m : m.text == '➕Add Plans')
def add_handler(message):
    bot.send_message(message.chat.id, '📌write plan name :')
    user_id = message.from_user.id
    user_state[user_id]={'step':'NAME','infos':{}}


# SECOND BUTTON (show list)
@bot.message_handler(func= lambda m : m.text == '📋Show List')
def show_list_handler(message):
    markup2 = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup2.add('Todays List' , 'General List')
    bot.send_message(message.chat.id , 'OK\nbut first, do you want to see general or just todays plan? ',reply_markup=markup2)
    
show_plans_state = {}

@bot.message_handler(func = lambda m : m.text == 'General List')
def general_list(message):
    user_id = message.from_user.id
    show_plans_state[user_id] = {'plan_type' : 'General List'}
    db_query.delete_past_plans(user_id)
    plans_list = db_query.show_plans_general(user_id)
    buttions_list = []
    if plans_list:
        inline_markup = types.InlineKeyboardMarkup(row_width=2)
        message_text = 'General Plans \n\n'

        for i ,(plan_id, name ,date, _time) in enumerate(plans_list , start=1):
            message_text += f'{i}. [{name}]  on  [{date}]  at  [{_time}]\n\n'
            btn_text = types.InlineKeyboardButton(text = i , callback_data = f'plan_{plan_id}' )
            buttions_list.append(btn_text)
        message_text +='if you done any of them :'
        inline_markup.add(*buttions_list)     
        btn_text = types.InlineKeyboardButton(text = 'nothing' , callback_data = 'plan_nothing' )
        inline_markup.add(btn_text)     
        bot.send_message(message.chat.id , message_text,reply_markup=inline_markup)    
    else:
        bot.send_message(message.chat.id , 'you haven’t set a plan yet',reply_markup=markup) 


@bot.message_handler(func = lambda m : m.text == 'Todays List')
def todays_list(message):
    user_id = message.from_user.id
    show_plans_state[user_id] = {'plan_type' : 'Todays List'}
    today_date = date.today().isoformat()
    db_query.delete_past_plans(user_id)
    plans_list = db_query.show_plans_today(user_id , today_date)
    buttions_list = []

    if plans_list:
        inline_markup = types.InlineKeyboardMarkup(row_width=2)
        message_text = 'Today plans \n\n'

        for i , (plan_id ,name , _time) in enumerate(plans_list , start=1):
            message_text += f'{i}. [{name}]  at  [{_time}]\n\n'
            btn_text = types.InlineKeyboardButton(text = i , callback_data = f'plan_{plan_id}' )
            buttions_list.append(btn_text)  
        message_text +='if you done any of them :'
        inline_markup.add(*buttions_list)    
        btn_text = types.InlineKeyboardButton(text = 'nothing' , callback_data = 'plan_nothing' ) 
        inline_markup.add(btn_text)  
        bot.send_message(message.chat.id , message_text,reply_markup=inline_markup)
    else :
        bot.send_message(message.chat.id , 'you haven’t set a plan for today.',reply_markup=markup)        


# handle auto today_date
@bot.callback_query_handler(func = lambda call : call.data == 'auto')
def auto_date(call):
    user_id = call.from_user.id

    user_state[user_id]['infos']['date'] = date.today().isoformat()
    user_state[user_id]['step'] = 'TIME'
    bot.answer_callback_query(call.id , 'Auto date selected🔄')
    bot.send_message(call.message.chat.id, 'and time (HH:MM):')
    
    
# handle plans callbacks
@bot.callback_query_handler(func= lambda call : call.data.startswith('plan_'))
def plans_check(call):
    if call.data == 'plan_nothing':
        bot.answer_callback_query(call.id , text = 'ok.')
        bot.send_message(call.message.chat.id,'.',reply_markup=markup)
        
        return
    plan_id = int(call.data.split('_')[1])
    db_query.delete_plans(plan_id)
    bot.answer_callback_query(call.id , text = 'plan checked✅')
    user_id = call.from_user.id
    if show_plans_state[user_id]['plan_type'] == 'General List' : 
        user_id = call.from_user.id
        plans_list = db_query.show_plans_general(user_id)
        buttions_list = []
        if plans_list:
            inline_markup = types.InlineKeyboardMarkup(row_width=2)
            message_text = 'General Plans \n\n'

            for i ,(plan_id, name ,_date, _time) in enumerate(plans_list , start=1):
                message_text += f'{i}. [{name}]  on  [{_date}]  at  [{_time}]\n\n'
                btn_text = types.InlineKeyboardButton(text = i , callback_data = f'plan_{plan_id}' )
                buttions_list.append(btn_text)
            message_text +='if you done any of them :'
            inline_markup.add(*buttions_list)     
            btn_text = types.InlineKeyboardButton(text = 'nothing' , callback_data = 'plan_nothing' )
            inline_markup.add(btn_text)     
            bot.edit_message_text(message_text , call.message.chat.id , call.message.message_id , reply_markup=inline_markup)    
        else:
            try:
                bot.delete_message(call.message.chat.id, call.message.message_id)
                bot.send_message(call.message.chat.id, 'Congrats All plans are done 🎉' , reply_markup=markup)
            except telebot.apihelper.ApiTelegramException:
                    pass

    elif show_plans_state[user_id]['plan_type'] == 'Todays List' :
            user_id = call.from_user.id
    show_plans_state[user_id] = {'plan_type' : 'Todays List'}
    today_date = date.today().isoformat()
    plans_list = db_query.show_plans_today(user_id , today_date)
    buttions_list = []

    if plans_list:
        inline_markup = types.InlineKeyboardMarkup(row_width=2)
        message_text = 'Today plans \n\n'

        for i , (plan_id ,name , _time) in enumerate(plans_list , start=1):
            message_text += f'{i}. [{name}]  at  [{_time}]\n\n'
            btn_text = types.InlineKeyboardButton(text = i , callback_data = f'plan_{plan_id}' )
            buttions_list.append(btn_text)  
        message_text +='if you done any of them :'
        inline_markup.add(*buttions_list)    
        btn_text = types.InlineKeyboardButton(text = 'nothing' , callback_data = 'plan_nothing' ) 
        inline_markup.add(btn_text)  
        bot.edit_message_text(message_text , call.message.chat.id , call.message.message_id , reply_markup=inline_markup)    
    else:
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
            bot.send_message(call.message.chat.id, 'Congrats All plans are done 🎉' , reply_markup=markup)
        except telebot.apihelper.ApiTelegramException:
                    pass

# THIRD BUTTON (edit plans)
@bot.message_handler(func= lambda m : m.text == '✏Edit Plans')
def edit_plans(message):
    user_id = message.from_user.id
    plans_list = db_query.show_plans_general(user_id)
    buttons_list = []
    if plans_list:
        inline_markup = types.InlineKeyboardMarkup(row_width=2)
        message_text = 'General Plans \n\n'

        for i ,(plan_id, name ,date, _time) in enumerate(plans_list , start=1):
            message_text += f'{i}. [{name}]  on  [{date}]  at  [{_time}]\n\n'
            btn_text = types.InlineKeyboardButton(text = f'edit {i}' , callback_data = f'chosen_{plan_id}' )
            buttons_list.append(btn_text)
        inline_markup.add(*buttons_list)    
        btn_text = types.InlineKeyboardButton(text = '<- back' , callback_data = 'chosen_back' )
        inline_markup.add(btn_text)     
        bot.send_message(message.chat.id , message_text,reply_markup=inline_markup)    
    else:
        bot.send_message(message.chat.id , 'you have no plan to edit',reply_markup=markup)    


markup3 = types.InlineKeyboardMarkup(row_width=3)
btn_name = types.InlineKeyboardButton(text = 'name' , callback_data= 'edit_name')
btn_date = types.InlineKeyboardButton(text = 'date' , callback_data= 'edit_date')
btn_time = types.InlineKeyboardButton(text = 'time' , callback_data= 'edit_time')
btn_back = types.InlineKeyboardButton(text = '<- back', callback_data='edit_back')
markup3.add(btn_name, btn_date, btn_time , btn_back)

user_edit_state ={}

@bot.callback_query_handler(func = lambda call : call.data.startswith('chosen_'))
def edit_callback_handler(call):
    bot.delete_message(call.message.chat.id ,call.message.message_id)
    user_id = call.from_user.id
    if call.data == 'chosen_back':
        bot.send_message(call.message.chat.id , '.',reply_markup=markup)
        return
    plan_id = int(call.data.split('_')[1])
    user_edit_state[user_id] = {'plan_id': plan_id, 'type':None}
    edit_needed_plan = db_query.show_edit_needed_plan(plan_id)
    edit_message_text = 'this one you mentioned :\n\n'

    for name , date , _time in edit_needed_plan:
        edit_message_text += f'[{name}]  on  [{date}]  at  [{_time}]\n\n .' 

    bot.send_message(call.message.chat.id , edit_message_text )
    bot.send_message(call.message.chat.id, 'which part do you want to edit?',reply_markup=markup3)


@bot.callback_query_handler(func = lambda call : call.data.startswith('edit_'))
def edit_plan_types_selection(call):
    bot.delete_message(call.message.chat.id , call.message.message_id)
    user_id = call.from_user.id
    edit_type = call.data.split('_')[1].upper()
    user_edit_state[user_id]['type'] = edit_type
    bot.send_message(call.message.chat.id , 'send new value:')


# third button main structure
@bot.message_handler(func = lambda msg : msg.from_user.id in user_edit_state)
def apply_edit(message):
    user_id = message.from_user.id

    edit_type = user_edit_state[user_id]['type']
    new_value = message.text


    '''
    user_edit_state = {
                        'user_id': {

                                    'plan_id' : plan_id,
                                    'type' : 'NAME',
                                    'infos': {

                                            'name' : "",
                                            'date' : "",
                                            'time' : ""
                                    }
                        }
    }
    '''
    
    plan_id = user_edit_state[user_id]['plan_id']
    db_query.edit_needed(plan_id , edit_type ,new_value )
    msg = bot.send_message(message.chat.id , '🔹 Updating...')
    time.sleep(1.5)
    bot.edit_message_text('edited successfuly✅',message.chat.id , msg.message_id)
    user_edit_state.pop(user_id)

    show_edited = db_query.show_edited_plan(plan_id)
    show_edited_message = '✨ here you go\n\n'

    for name , date , _time in show_edited:
        show_edited_message += f'. [{name}]  on  [{date}]  at  [{_time}]' 
    bot.send_message(message.chat.id, show_edited_message , reply_markup=markup)    


# first button main structure
@bot.message_handler(func= lambda m : True)
def infos_handle(message):
    user_id = message.from_user.id
    state = user_state.get(user_id)
    today_inline = types.InlineKeyboardMarkup(row_width=1)
    td_btn = types.InlineKeyboardButton(text = 'Today date', callback_data='auto')
    today_inline.add(td_btn)

    if not state:
        return

    elif user_state[user_id]['step'] == 'NAME':
        user_state[user_id]['infos']['name'] = message.text
        user_state[user_id]['step'] = 'DATE'
        bot.send_message(message.chat.id , '📆 Write your date in Gregorian calendar (YYYY-MM-DD):',reply_markup=today_inline)
        

    elif user_state[user_id]['step'] == 'DATE':  
        user_state[user_id]['infos']['date'] = message.text
        user_state[user_id]['step'] = 'TIME'
        bot.send_message(message.chat.id , '⌛ and time (HH:MM):')

    elif user_state[user_id]['step'] == 'TIME':
        user_state[user_id]['infos']['time'] = message.text
        
        slot_name = user_state[user_id]['infos']['name']
        slot_date = user_state[user_id]['infos']['date']
        slot_time = user_state[user_id]['infos']['time']

        db_query.insert_plans(user_id, slot_name, slot_date, slot_time)
        bot.send_message(message.chat.id, 'plan saved successfuly👌',reply_markup=markup) 
        user_state.pop(user_id)


'''
user_state{
           'user_id':{
                    'step':'WAITING_FOR_DATE',
                    'infos':{
                        name : ""
                        date : ""
                        time : ""
                    }
            }
}

'''

@app.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    raw = request.get_data().decode("utf-8")
    print(f"📦 Raw update: {raw}")  # Log the full payload
    update = types.Update.de_json(raw)
    print(f"✅ Parsed update: {update}")  # Log the parsed object
    bot.process_new_updates([update])
    return "OK", 200


@app.route("/")
def index():
    return "Bot is running!", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
