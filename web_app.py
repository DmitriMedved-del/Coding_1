from flask import Flask, render_template, request, jsonify, session
import os
from game_logic import get_user_game
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)


@app.route('/')
def index():
    """Главная страница игры"""
    return render_template('game.html')


@app.route('/api/new_game', methods=['POST'])
def new_game():
    """Создает новую игру"""
    data = request.json
    user_id = data.get('user_id', session.get('user_id'))

    if not user_id:
        user_id = str(secrets.randbelow(1000000))
        session['user_id'] = user_id

    game = get_user_game(user_id)
    width = data.get('width', 31)
    min_height = data.get('min_height', 4)
    max_height = data.get('max_height', 14)

    success = game.generate_world(width, min_height, max_height)

    if success:
        game_state = game.get_game_state()
        # Добавляем мир в состояние для отрисовки
        game_state['world'] = game.world
        return jsonify({
            'success': True,
            'game_state': game_state,
            'user_id': user_id
        })
    else:
        return jsonify({'success': False, 'message': 'Ошибка создания мира'}), 400


@app.route('/api/move', methods=['POST'])
def move():
    """Перемещает игрока"""
    data = request.json
    user_id = data.get('user_id', session.get('user_id'))
    direction = data.get('direction')

    if not user_id or user_id not in user_games:
        return jsonify({'success': False, 'message': 'Игра не найдена'}), 404

    game = user_games[user_id]
    success, message = game.move(direction)

    if success:
        game_state = game.get_game_state()
        game_state['world'] = game.world
        return jsonify({
            'success': True,
            'message': message,
            'game_state': game_state
        })
    else:
        return jsonify({'success': False, 'message': message})


@app.route('/api/mine', methods=['POST'])
def mine():
    """Добывает блок"""
    data = request.json
    user_id = data.get('user_id', session.get('user_id'))

    if not user_id or user_id not in user_games:
        return jsonify({'success': False, 'message': 'Игра не найдена'}), 404

    game = user_games[user_id]
    success, message = game.mine()

    if success:
        game_state = game.get_game_state()
        game_state['world'] = game.world
        return jsonify({
            'success': True,
            'message': message,
            'game_state': game_state
        })
    else:
        return jsonify({'success': False, 'message': message})


@app.route('/api/game_state', methods=['GET'])
def game_state():
    """Получает состояние игры"""
    user_id = request.args.get('user_id', session.get('user_id'))

    if not user_id or user_id not in user_games:
        return jsonify({'success': False, 'message': 'Игра не найдена'}), 404

    game = user_games[user_id]
    game_state = game.get_game_state()
    game_state['world'] = game.world

    return jsonify({
        'success': True,
        'game_state': game_state
    })


# Глобальный словарь для хранения игр пользователей
from game_logic import user_games

if __name__ == '__main__':
    app.run(debug=True, port=5000)