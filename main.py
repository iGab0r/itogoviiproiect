
from flask import Flask, render_template, request, jsonify, session
import random

app = Flask(__name__)
app.secret_key = 'super-secret-key'

words_by_level = {
    "easy": {
        "кот": "cat",
        "собака": "dog",
        "яблоко": "apple",
        "молоко": "milk",
        "музыка": "music",
        "дом": "house",
        "стол": "table",
        "вода": "water",
        "солнце": "sun",
        "мама": "mother"
    },
    "medium": {
        "банан": "banana",
        "школа": "school",
        "другой": "another",
        "окно": "window",
        "жёлтый": "yellow",
        "компьютер": "computer",
        "телефон": "telephone",
        "машина": "car",
        "дерево": "tree",
        "улица": "street"
    },
    "hard": {
        "технология": "technology",
        "университет": "university",
        "информация": "information",
        "произношение": "pronunciation",
        "воображение": "imagination",
        "правительство": "government",
        "возможность": "opportunity",
        "исследование": "research",
        "производство": "production",
        "человечество": "humanity"
    },
    "superhard": {
        "сельский": "rural",
        "очередь": "queue",
        "редко": "rarely",
        "хотя": "although",
        "роскошь": "luxury",
        "достопримечательность": "sightseeing",
        "действительно": "indeed",
        "следовательно": "therefore",
        "преимущество": "advantage",
        "недостаток": "disadvantage"
    }
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dictionary')
def dictionary():
    return jsonify(words_by_level)

@app.route('/start', methods=['POST'])
def start_game():
    data = request.get_json()
    level = data.get('level', 'easy').lower()
    if level not in words_by_level:
        return jsonify({'error': 'Неверный уровень'}), 400
    
    words = list(words_by_level[level].keys())
    random.shuffle(words)
    session['words'] = words
    session['level'] = level
    session['score'] = 0
    session['errors'] = 0
    session['current_index'] = 0
    return jsonify({'message': f'Уровень {level} начат!', 'total_words': len(words)})

@app.route('/next_word', methods=['GET'])
def next_word():
    if 'words' not in session:
        return jsonify({'error': 'Игра не начата'}), 400
    
    idx = session.get('current_index', 0)
    words = session['words']
    if idx >= len(words):
        return jsonify({'game_over': True, 'score': session['score'], 'errors': session['errors']})
    
    return jsonify({'word': words[idx]})

@app.route('/check', methods=['POST'])
def check():
    if 'words' not in session:
        return jsonify({'error': 'Игра не начата'}), 400
    
    data = request.get_json()
    user_text = data.get('text', '').strip().lower()
    idx = session['current_index']
    word = session['words'][idx]
    level = session['level']
    
    correct = words_by_level[level][word].lower().strip()

    # Убираем артикли из того, что сказал пользователь
    user_words = user_text.split()
    if user_words and user_words[0] in ['a', 'an', 'the']:
        user_text = ' '.join(user_words[1:])

    if user_text and user_text == correct:
        session['score'] += 1
        result = 'correct'
        msg = 'Правильно!'
    else:
        session['errors'] += 1
        result = 'wrong'
        msg = f'Ошибка. Вы сказали: {user_text if user_text else "ничего"}'

    session['current_index'] += 1
    
    game_over = False
    if session['errors'] >= 3 or session['current_index'] >= len(session['words']):
        game_over = True

    return jsonify({
        'result': result,
        'message': msg,
        'correct_answer': correct,
        'score': session['score'],
        'errors': session['errors'],
        'game_over': game_over
    })

if __name__ == '__main__':
    app.run(debug=True)