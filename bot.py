import telebot
from telebot import types
import os

TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN')
bot = telebot.TeleBot(TOKEN)

waiting_for_details = {}

RESPONSES = {
    'option1': '白丁的个人TG频道是：https://t.me/+OR0p90jfXxMwMDZl',
    'option2': '白丁的完整视频都在侃胡姬发布，地址是：https://www.kanhuji.com/panel/baiding/',
    'option3': '很抱歉，个人喜好不同，女S的受众也不同，这个…还是不要问了，我想你可以通过看白丁帖子里的视频真实感受那场TJ，得出自己的答案。',
    'option4': '当然可以，其实白丁的视频帖子里都附有女S最直接的联系方式，还有专属优惠，建议你可以去侃胡姬购买一下。当然，如果你很着急，可以带着目标女主的名字+一个88的口令红包，直接私信白丁本丁（@baidingKHJ），他会帮你转达，记得这个门槛是可以抵课费的哈。',
    'option5': '请你详细说一下，如有必要，我会转发给他。'
}

def create_menu():
    markup = types.InlineKeyboardMarkup(row_width=1)
    
    buttons = [
        types.InlineKeyboardButton("1. 我想订阅白丁的TG频道", callback_data='option1'),
        types.InlineKeyboardButton("2. 我想询问完整视频的购买地址", callback_data='option2'),
        types.InlineKeyboardButton("3. 我想预约某S，提前咨询一下", callback_data='option3'),
        types.InlineKeyboardButton("4. 我想在这里直接过某S的门槛跟她取得联系", callback_data='option4'),
        types.InlineKeyboardButton("5. 以上都不是，我有其他事情找他", callback_data='option5'),
    ]
    
    for button in buttons:
        markup.add(button)
    
    return markup

@bot.message_handler(commands=['start'])
def send_welcome(message):
    welcome_text = "hi，这里是白丁🤖，你可以简单的将你的诉求告诉我，我想我可以为你提供帮助"
    
    user_id = message.from_user.id
    if user_id in waiting_for_details:
        del waiting_for_details[user_id]
    
    bot.send_message(message.chat.id, welcome_text, reply_markup=create_menu())

@bot.message_handler(func=lambda message: message.text and '补充' in message.text)
def handle_supplement(message):
    user_id = message.from_user.id
    if user_id in waiting_for_details:
        del waiting_for_details[user_id]
    
    bot.send_message(message.chat.id, "请选择您需要补充的事项：", reply_markup=create_menu())

@bot.callback_query_handler(func=lambda call: True)
def handle_button_click(call):
    user_id = call.from_user.id
    option = call.data
    
    response_text = RESPONSES[option]
    bot.send_message(call.message.chat.id, response_text)
    
    if option in ['option1', 'option2', 'option3', 'option4']:
        follow_up = "\n\n如果还有其他问题，可以发送\"补充\"，我们的对话将继续下去。"
        bot.send_message(call.message.chat.id, follow_up)
    
    elif option == 'option5':
        waiting_for_details[user_id] = True
        bot.send_message(call.message.chat.id, "请详细说明您的事情，我将转发给白丁：")
    
    bot.answer_callback_query(call.id)

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    
    if user_id in waiting_for_details and waiting_for_details[user_id]:
        user_info = f"来自用户: @{message.from_user.username or '无用户名'} (ID: {user_id})"
        user_message = message.text
        
        forward_text = f"【来自机器人转发的消息】\n\n{user_info}\n\n用户留言：\n{user_message}"
        
        try:
            bot.send_message('@baidingKHJ', forward_text)
            bot.send_message(message.chat.id, "✓ 已转发给白丁，他会尽快回复您。")
        except Exception as e:
            bot.send_message(message.chat.id, f"转发失败，请直接联系 @baidingKHJ。错误：{str(e)}")
        
        del waiting_for_details[user_id]
        
        bot.send_message(message.chat.id, "如果还有其他问题，可以发送\"补充\"。", reply_markup=create_menu())

if __name__ == '__main__':
    print("白丁机器人启动成功！")
    bot.polling(none_stop=True)