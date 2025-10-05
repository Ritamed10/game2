from flask import Flask, render_template_string, request, jsonify, session, redirect, url_for
import random
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'multiplayer_game_secret_key_123'

# All 30 questions
QUESTIONS = [
    # 💭 Life & Choices
    {"id": 1, "category": "💭 Life & Choices", "option1": "Live for 100 years loved by no one", "option2": "30 years deeply loved"},
    {"id": 2, "category": "💭 Life & Choices", "option1": "Always know the truth", "option2": "Always believe a comforting lie"},
    {"id": 3, "category": "💭 Life & Choices", "option1": "Be rich and alone", "option2": "Poor and surrounded by love"},
    {"id": 4, "category": "💭 Life & Choices", "option1": "Start life again", "option2": "See your future"},
    {"id": 5, "category": "💭 Life & Choices", "option1": "Have infinite time", "option2": "Infinite money"},
    
    # 💕 Love & Relationships
    {"id": 6, "category": "💕 Love & Relationships", "option1": "Marry your crush", "option2": "Marry your best friend"},
    {"id": 7, "category": "💕 Love & Relationships", "option1": "Be in a long-distance relationship", "option2": "Never be in one at all"},
    {"id": 8, "category": "💕 Love & Relationships", "option1": "Love someone who doesn't love you", "option2": "Be loved by someone you don't love"},
    {"id": 9, "category": "💕 Love & Relationships", "option1": "Have a partner who's loyal but boring", "option2": "Exciting but unpredictable"},
    {"id": 10, "category": "💕 Love & Relationships", "option1": "Argue every day", "option2": "Never communicate deeply again"},
    
    # ⚡ Personality & Morals
    {"id": 11, "category": "⚡ Personality & Morals", "option1": "Be honest and hated", "option2": "Lie and be loved"},
    {"id": 12, "category": "⚡ Personality & Morals", "option1": "Forgive easily", "option2": "Never forget"},
    {"id": 13, "category": "⚡ Personality & Morals", "option1": "Take revenge", "option2": "Move on silently"},
    {"id": 14, "category": "⚡ Personality & Morals", "option1": "Be emotionally strong but cold", "option2": "Emotionally weak but kind"},
    {"id": 15, "category": "⚡ Personality & Morals", "option1": "Save a stranger", "option2": "Save a loved one"},
    
    # 🧠 Career & Ambition
    {"id": 16, "category": "🧠 Career & Ambition", "option1": "Get your dream job but never rest", "option2": "Get a peaceful job but stay average"},
    {"id": 17, "category": "🧠 Career & Ambition", "option1": "Be a genius nobody listens to", "option2": "A fool everyone follows"},
    {"id": 18, "category": "🧠 Career & Ambition", "option1": "Earn 1 crore once", "option2": "1 lakh every month for life"},
    {"id": 19, "category": "🧠 Career & Ambition", "option1": "Work under pressure for success", "option2": "Stay stress-free forever"},
    {"id": 20, "category": "🧠 Career & Ambition", "option1": "Be the boss of a bad team", "option2": "The intern of a great one"},
    
    # 🌍 Adventure & Lifestyle
    {"id": 21, "category": "🌍 Adventure & Lifestyle", "option1": "Travel the world alone", "option2": "Stay home with your soulmate"},
    {"id": 22, "category": "🌍 Adventure & Lifestyle", "option1": "Live in a big city", "option2": "A quiet village"},
    {"id": 23, "category": "🌍 Adventure & Lifestyle", "option1": "Spend a week in the mountains", "option2": "By the ocean"},
    {"id": 24, "category": "🌍 Adventure & Lifestyle", "option1": "Go skydiving", "option2": "Deep-sea diving"},
    {"id": 25, "category": "🌍 Adventure & Lifestyle", "option1": "Never travel again", "option2": "Never have internet again"},
    
    # 🔥 Romantic & Flirty
    {"id": 26, "category": "🔥 Romantic & Flirty", "option1": "Kiss in rain", "option2": "Hug in sunset"},
    {"id": 27, "category": "🔥 Romantic & Flirty", "option1": "Late-night call", "option2": "Early-morning texts"},
    {"id": 28, "category": "🔥 Romantic & Flirty", "option1": "Forehead kiss", "option2": "Tight hug"},
    {"id": 29, "category": "🔥 Romantic & Flirty", "option1": "Eye contact", "option2": "Holding hands"},
    {"id": 30, "category": "🔥 Romantic & Flirty", "option1": "Teasing", "option2": "Deep talks"}
]

# Game rooms storage
rooms = {
    '1234': {
        'players': [],
        'current_question': 0,
        'votes': {q["id"]: {"votes1": 0, "votes2": 0, "player_votes": {}} for q in QUESTIONS},
        'player_answers': {},
        'compatibility': {},
        'started': False,
        'created_at': datetime.now()
    }
}

# Base HTML template with CSS
BASE_HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
            line-height: 1.6;
        }}

        .navbar {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            padding: 1rem 0;
            box-shadow: 0 2px 20px rgba(0, 0, 0, 0.1);
        }}

        .nav-container {{
            max-width: 1200px;
            margin: 0 auto;
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0 2rem;
        }}

        .nav-logo {{
            color: #667eea;
            font-weight: 700;
            font-size: 1.5rem;
        }}

        .nav-links a {{
            margin-left: 2rem;
            text-decoration: none;
            color: #666;
            font-weight: 500;
            transition: color 0.3s;
        }}

        .nav-links a:hover {{
            color: #667eea;
        }}

        .player-welcome {{
            color: #667eea;
            font-weight: 600;
            margin-left: 2rem;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }}

        /* Home Page */
        .home-container {{
            text-align: center;
            color: white;
            padding: 4rem 2rem;
        }}

        .home-title {{
            font-size: 3.5rem;
            margin-bottom: 1rem;
            font-weight: 700;
        }}

        .home-subtitle {{
            font-size: 1.3rem;
            margin-bottom: 3rem;
            opacity: 0.9;
        }}

        .cta-button {{
            background: white;
            color: #667eea;
            padding: 1.2rem 3rem;
            border-radius: 50px;
            text-decoration: none;
            font-size: 1.2rem;
            font-weight: 600;
            display: inline-block;
            transition: all 0.3s ease;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        }}

        .cta-button:hover {{
            transform: translateY(-3px);
            box-shadow: 0 15px 40px rgba(0, 0, 0, 0.3);
        }}

        /* Join Page */
        .join-container {{
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 70vh;
        }}

        .join-card {{
            background: white;
            border-radius: 20px;
            padding: 3rem;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
            max-width: 500px;
            width: 100%;
            text-align: center;
        }}

        .join-subtitle {{
            color: #666;
            margin-bottom: 2rem;
            font-size: 1.1rem;
        }}

        .join-form {{
            text-align: left;
        }}

        .form-group {{
            margin-bottom: 1.5rem;
        }}

        .form-group label {{
            display: block;
            margin-bottom: 0.5rem;
            font-weight: 600;
            color: #333;
        }}

        .form-group input {{
            width: 100%;
            padding: 1rem;
            border: 2px solid #e9ecef;
            border-radius: 10px;
            font-size: 1rem;
            transition: border-color 0.3s;
        }}

        .form-group input:focus {{
            outline: none;
            border-color: #667eea;
        }}

        .join-btn {{
            width: 100%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 1.2rem;
            border-radius: 50px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            margin-bottom: 2rem;
        }}

        .join-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }}

        .error-message {{
            background: #ffe6e6;
            color: #d63031;
            padding: 1rem;
            border-radius: 10px;
            margin-bottom: 1rem;
            border-left: 4px solid #d63031;
        }}

        /* Game Page */
        .game-container {{
            max-width: 900px;
            margin: 0 auto;
        }}

        .room-header {{
            background: white;
            border-radius: 15px;
            padding: 1.5rem;
            margin-bottom: 2rem;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 1rem;
        }}

        .room-info {{
            display: flex;
            gap: 2rem;
            align-items: center;
        }}

        .room-code {{
            background: #667eea;
            color: white;
            padding: 0.5rem 1rem;
            border-radius: 25px;
            font-weight: 600;
        }}

        .players-online {{
            color: #666;
            font-weight: 500;
        }}

        .progress-bar {{
            flex-grow: 1;
            background: #e9ecef;
            border-radius: 10px;
            height: 20px;
            position: relative;
            max-width: 300px;
            overflow: hidden;
        }}

        .progress-fill {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            transition: width 0.5s ease;
            border-radius: 10px;
        }}

        .progress-text {{
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            color: #333;
            font-size: 0.8rem;
            font-weight: 600;
        }}

        .question-card {{
            background: white;
            border-radius: 20px;
            padding: 3rem;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
            text-align: center;
            margin-bottom: 2rem;
        }}

        .category-badge {{
            background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
            color: white;
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-size: 0.9rem;
            font-weight: 600;
            display: inline-block;
            margin-bottom: 1rem;
        }}

        .question-title {{
            color: #333;
            margin-bottom: 2rem;
            font-size: 2rem;
            font-weight: 600;
        }}

        .options-container {{
            display: grid;
            grid-template-columns: 1fr auto 1fr;
            gap: 2rem;
            align-items: center;
            margin-bottom: 2rem;
        }}

        .option {{
            background: #f8f9fa;
            border-radius: 15px;
            padding: 2rem;
            transition: all 0.3s ease;
            border: 3px solid transparent;
        }}

        .option:hover {{
            transform: translateY(-5px);
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
        }}

        .option-content h3 {{
            font-size: 1.3rem;
            margin-bottom: 1rem;
            color: #333;
            min-height: 3.5rem;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .vote-bar {{
            background: #e9ecef;
            border-radius: 10px;
            height: 8px;
            margin: 1rem 0;
            overflow: hidden;
        }}

        .vote-fill {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            transition: width 0.5s ease;
        }}

        .vote-count {{
            color: #666;
            font-size: 0.9rem;
        }}

        .vs-circle {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            width: 80px;
            height: 80px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: bold;
            font-size: 1.2rem;
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }}

        .vote-btn, .next-btn, .back-btn {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 1rem 2rem;
            border-radius: 50px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            display: inline-block;
            margin-top: 1rem;
        }}

        .vote-btn:hover:not(:disabled), .next-btn:hover:not(:disabled), .back-btn:hover {{
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }}

        .vote-btn:disabled {{
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }}

        .actions {{
            margin-top: 2rem;
        }}

        .players-list {{
            background: white;
            border-radius: 15px;
            padding: 1.5rem;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        }}

        .players-list h4 {{
            margin-bottom: 1rem;
            color: #333;
        }}

        .players-grid {{
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
        }}

        .player-tag {{
            background: #e9ecef;
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-size: 0.9rem;
            color: #666;
        }}

        /* Results Page */
        .results-container {{
            max-width: 1000px;
            margin: 0 auto;
        }}

        .results-header {{
            text-align: center;
            margin-bottom: 3rem;
            color: white;
        }}

        .results-header h1 {{
            font-size: 2.5rem;
            margin-bottom: 1rem;
        }}

        .player-greeting {{
            font-size: 1.2rem;
            opacity: 0.9;
        }}

        .compatibility-section {{
            background: white;
            border-radius: 20px;
            padding: 2rem;
            margin-bottom: 2rem;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        }}

        .compatibility-section h2 {{
            text-align: center;
            margin-bottom: 2rem;
            color: #333;
        }}

        .compatibility-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1.5rem;
        }}

        .compatibility-card {{
            background: #f8f9fa;
            padding: 1.5rem;
            border-radius: 15px;
            text-align: center;
        }}

        .player-match {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
        }}

        .player-name {{
            font-weight: 600;
            color: #333;
        }}

        .match-score {{
            font-weight: 700;
            color: #667eea;
            font-size: 1.2rem;
        }}

        .compatibility-bar {{
            background: #e9ecef;
            border-radius: 10px;
            height: 8px;
            margin-bottom: 1rem;
            overflow: hidden;
        }}

        .compatibility-fill {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            transition: width 1s ease;
        }}

        .match-message {{
            font-size: 0.9rem;
            color: #666;
            font-weight: 500;
        }}

        .results-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 2rem;
            margin-bottom: 2rem;
        }}

        .result-card {{
            background: white;
            border-radius: 15px;
            padding: 2rem;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
            position: relative;
        }}

        .result-category {{
            position: absolute;
            top: -10px;
            left: 50%;
            transform: translateX(-50%);
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 0.3rem 1rem;
            border-radius: 15px;
            font-size: 0.8rem;
            font-weight: 600;
        }}

        .result-card h3 {{
            text-align: center;
            margin-bottom: 1.5rem;
            color: #333;
        }}

        .result-option {{
            margin-bottom: 1rem;
        }}

        .player-choice {{
            background: #fff3cd !important;
            border: 2px solid #ffc107 !important;
            border-radius: 10px;
            padding: 1rem;
        }}

        .player-choice .option-text {{
            font-weight: 700;
            color: #856404;
        }}

        .result-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.5rem;
        }}

        .option-text {{
            font-weight: 600;
            color: #333;
        }}

        .percentage {{
            font-weight: 700;
            color: #667eea;
        }}

        .result-bar {{
            background: #e9ecef;
            border-radius: 10px;
            height: 12px;
            overflow: hidden;
            margin-bottom: 0.5rem;
        }}

        .result-fill {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            height: 100%;
            transition: width 1s ease;
        }}

        .vs-text {{
            text-align: center;
            font-weight: bold;
            color: #666;
            margin: 1rem 0;
            font-size: 1.2rem;
        }}

        .total-votes {{
            text-align: center;
            color: #666;
            font-size: 0.9rem;
            margin-top: 1rem;
            padding-top: 1rem;
            border-top: 1px solid #e9ecef;
        }}

        /* Footer */
        .footer {{
            text-align: center;
            color: white;
            padding: 2rem;
            margin-top: 2rem;
        }}

        /* Responsive Design */
        @media (max-width: 768px) {{
            .options-container {{
                grid-template-columns: 1fr;
                grid-template-rows: auto auto auto;
            }}
            
            .vs-circle {{
                order: -1;
                margin: 0 auto;
            }}
            
            .question-card {{
                padding: 2rem 1rem;
            }}
            
            .room-header {{
                flex-direction: column;
                text-align: center;
            }}
            
            .room-info {{
                flex-direction: column;
                gap: 1rem;
            }}
            
            .progress-bar {{
                max-width: 100%;
            }}
            
            .compatibility-grid {{
                grid-template-columns: 1fr;
            }}
            
            .home-title {{
                font-size: 2.5rem;
            }}
        }}
    </style>
</head>
<body>
    <nav class="navbar">
        <div class="nav-container">
            <h1 class="nav-logo">This or That</h1>
            <div class="nav-links">
                <a href="/">Home</a>
                {nav_links}
            </div>
        </div>
    </nav>

    <main class="container">
        {content}
    </main>

    <footer class="footer">
        <p>Made with ❤️ - This or That Multiplayer</p>
    </footer>

    {scripts}
</body>
</html>
'''

def render_page(title, content, nav_links="", scripts=""):
    """Helper function to render pages with the base template"""
    return BASE_HTML.format(
        title=title,
        content=content,
        nav_links=nav_links,
        scripts=scripts
    )

# Routes
@app.route('/')
def index():
    nav_links = ''
    if session.get('player_name'):
        nav_links = f'''
            <a href="/game">Game</a>
            <a href="/results">Results</a>
            <span class="player-welcome">Hello, {session['player_name']}!</span>
        '''
    
    content = '''
    <div class="home-container">
        <h1 class="home-title">This or That</h1>
        <p class="home-subtitle">Multiplayer Edition - Discover your compatibility with friends!</p>
        <a href="/join" class="cta-button">Start Playing</a>
        
        <div style="margin-top: 4rem; color: white; text-align: left; max-width: 600px; margin-left: auto; margin-right: auto;">
            <h3>How to Play:</h3>
            <ul style="list-style: none; margin-top: 1rem;">
                <li style="margin-bottom: 0.5rem;">🎯 Join with room code: <strong>1234</strong></li>
                <li style="margin-bottom: 0.5rem;">👥 Invite friends to the same room</li>
                <li style="margin-bottom: 0.5rem;">💭 Answer 30 "This or That" questions</li>
                <li style="margin-bottom: 0.5rem;">💝 See your compatibility scores</li>
                <li>🏆 Discover who thinks like you!</li>
            </ul>
        </div>
    </div>
    '''
    
    return render_page("This or That Multiplayer", content, nav_links)

@app.route('/join', methods=['GET', 'POST'])
def join_room():
    if request.method == 'POST':
        room_code = request.form.get('room_code')
        player_name = request.form.get('player_name')
        
        if room_code in rooms:
            session['room_code'] = room_code
            session['player_name'] = player_name
            
            # Add player to room if not already there
            if player_name not in rooms[room_code]['players']:
                rooms[room_code]['players'].append(player_name)
                rooms[room_code]['player_answers'][player_name] = {}
            
            return redirect('/game')
        else:
            error_content = '''
            <div class="join-container">
                <div class="join-card">
                    <h1>Join Game Room</h1>
                    <p class="join-subtitle">Enter the room code and your name to start playing</p>
                    
                    <div class="error-message">
                        Invalid room code! Use code: <strong>1234</strong>
                    </div>
                    
                    <form method="POST" class="join-form">
                        <div class="form-group">
                            <label for="room_code">Room Code</label>
                            <input type="text" id="room_code" name="room_code" value="1234" required>
                            <small>Use code: <strong>1234</strong></small>
                        </div>
                        
                        <div class="form-group">
                            <label for="player_name">Your Name</label>
                            <input type="text" id="player_name" name="player_name" required>
                        </div>
                        
                        <button type="submit" class="join-btn">Join Room</button>
                    </form>
                </div>
            </div>
            '''
            return render_page("Join Room - This or That", error_content)
    
    content = '''
    <div class="join-container">
        <div class="join-card">
            <h1>Join Game Room</h1>
            <p class="join-subtitle">Enter the room code and your name to start playing</p>
            
            <form method="POST" class="join-form">
                <div class="form-group">
                    <label for="room_code">Room Code</label>
                    <input type="text" id="room_code" name="room_code" value="1234" required>
                    <small>Use code: <strong>1234</strong></small>
                </div>
                
                <div class="form-group">
                    <label for="player_name">Your Name</label>
                    <input type="text" id="player_name" name="player_name" required>
                </div>
                
                <button type="submit" class="join-btn">Join Room</button>
            </form>
            
            <div style="background: #f8f9fa; padding: 1.5rem; border-radius: 10px; text-align: left;">
                <h3 style="margin-bottom: 1rem; color: #333;">How to Play:</h3>
                <ul style="list-style: none; padding: 0;">
                    <li style="margin-bottom: 0.5rem; padding-left: 1.5rem; position: relative;">📱 Share the room code with friends</li>
                    <li style="margin-bottom: 0.5rem; padding-left: 1.5rem; position: relative;">💭 Answer 30 "This or That" questions</li>
                    <li style="margin-bottom: 0.5rem; padding-left: 1.5rem; position: relative;">💝 See your compatibility with other players</li>
                    <li style="padding-left: 1.5rem; position: relative;">🎯 Discover who thinks like you!</li>
                </ul>
            </div>
        </div>
    </div>
    '''
    return render_page("Join Room - This or That", content)

@app.route('/game')
def game_room():
    if 'room_code' not in session or 'player_name' not in session:
        return redirect('/join')
    
    room_code = session['room_code']
    player_name = session['player_name']
    
    if room_code not in rooms:
        return redirect('/join')
    
    room = rooms[room_code]
    current_q_index = room['current_question']
    
    if current_q_index >= len(QUESTIONS):
        return redirect('/results')
    
    question = QUESTIONS[current_q_index]
    
    nav_links = f'''
        <a href="/game">Game</a>
        <a href="/results">Results</a>
        <span class="player-welcome">Hello, {player_name}!</span>
    '''
    
    content = f'''
    <div class="game-container">
        <div class="room-header">
            <div class="room-info">
                <span class="room-code">Room: {room_code}</span>
                <span class="players-online">{len(room['players'])} player(s) online</span>
            </div>
            <div class="progress-bar">
                <div class="progress-fill" style="width: {(current_q_index + 1) / len(QUESTIONS) * 100}%"></div>
                <span class="progress-text">Question {current_q_index + 1} of {len(QUESTIONS)}</span>
            </div>
        </div>

        <div class="question-card">
            <div class="category-badge">{question['category']}</div>
            <h2 class="question-title">Would you rather...</h2>
            
            <div class="options-container">
                <div class="option option-left">
                    <div class="option-content">
                        <h3>{question['option1']}</h3>
                        <div class="vote-bar">
                            <div class="vote-fill" id="voteFill1" style="width: {(room['votes'][question['id']]['votes1']/(room['votes'][question['id']]['votes1'] + room['votes'][question['id']]['votes2'])*100) if (room['votes'][question['id']]['votes1'] + room['votes'][question['id']]['votes2']) > 0 else 0}%"></div>
                        </div>
                        <p class="vote-count" id="voteCount1">{room['votes'][question['id']]['votes1']} votes</p>
                    </div>
                    <button class="vote-btn" onclick="vote({question['id']}, 'option1')" id="voteBtn1">
                        Choose This
                    </button>
                </div>

                <div class="vs-circle">
                    <span>VS</span>
                </div>

                <div class="option option-right">
                    <div class="option-content">
                        <h3>{question['option2']}</h3>
                        <div class="vote-bar">
                            <div class="vote-fill" id="voteFill2" style="width: {(room['votes'][question['id']]['votes2']/(room['votes'][question['id']]['votes1'] + room['votes'][question['id']]['votes2'])*100) if (room['votes'][question['id']]['votes1'] + room['votes'][question['id']]['votes2']) > 0 else 0}%"></div>
                        </div>
                        <p class="vote-count" id="voteCount2">{room['votes'][question['id']]['votes2']} votes</p>
                    </div>
                    <button class="vote-btn" onclick="vote({question['id']}, 'option2')" id="voteBtn2">
                        Choose That
                    </button>
                </div>
            </div>

            <div class="actions">
                <button class="next-btn" onclick="nextQuestion()" id="nextBtn" disabled>
                    Next Question →
                </button>
            </div>
        </div>

        <div class="players-list">
            <h4>Players in Room:</h4>
            <div class="players-grid">
    '''
    
    for player in room['players']:
        content += f'<div class="player-tag">{player}</div>'
    
    content += '''
            </div>
        </div>
    </div>
    '''
    
    scripts = '''
    <script>
    let hasVoted = false;

    function vote(questionId, choice) {
        if (hasVoted) return;
        
        fetch('/vote', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                question_id: questionId,
                choice: choice
            })
        })
        .then(response => response.json())
        .then(data => {
            const totalVotes = data.votes1 + data.votes2;
            const percent1 = totalVotes > 0 ? (data.votes1 / totalVotes) * 100 : 0;
            const percent2 = totalVotes > 0 ? (data.votes2 / totalVotes) * 100 : 0;

            document.getElementById('voteFill1').style.width = percent1 + '%';
            document.getElementById('voteFill2').style.width = percent2 + '%';
            
            document.getElementById('voteCount1').textContent = data.votes1 + ' votes';
            document.getElementById('voteCount2').textContent = data.votes2 + ' votes';

            document.getElementById('voteBtn1').disabled = true;
            document.getElementById('voteBtn2').disabled = true;
            document.getElementById('voteBtn1').textContent = 'Voted!';
            document.getElementById('voteBtn2').textContent = 'Voted!';

            document.getElementById('nextBtn').disabled = false;
            hasVoted = true;
        });
    }

    function nextQuestion() {
        fetch('/next_question', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.finished) {
                window.location.href = '/results';
                return;
            }
            location.reload(); // Reload to get the next question
        });
    }
    </script>
    '''
    
    return render_page("Game Room - This or That", content, nav_links, scripts)

@app.route('/vote', methods=['POST'])
def vote():
    if 'room_code' not in session or 'player_name' not in session:
        return jsonify({'error': 'Not in room'}), 400
    
    room_code = session['room_code']
    player_name = session['player_name']
    data = request.get_json()
    
    question_id = data.get('question_id')
    choice = data.get('choice')
    
    room = rooms[room_code]
    
    # Record player's vote
    room['player_answers'][player_name][question_id] = choice
    
    if choice == 'option1':
        room['votes'][question_id]["votes1"] += 1
    elif choice == 'option2':
        room['votes'][question_id]["votes2"] += 1
    
    # Calculate compatibility with other players
    calculate_compatibility(room_code, player_name)
    
    return jsonify({
        'votes1': room['votes'][question_id]["votes1"],
        'votes2': room['votes'][question_id]["votes2"]
    })

def calculate_compatibility(room_code, player_name):
    room = rooms[room_code]
    player_answers = room['player_answers'][player_name]
    
    compatibility_scores = {}
    
    for other_player in room['players']:
        if other_player != player_name and other_player in room['player_answers']:
            other_answers = room['player_answers'][other_player]
            
            # Calculate matching answers
            common_questions = set(player_answers.keys()) & set(other_answers.keys())
            if common_questions:
                matches = sum(1 for q in common_questions if player_answers[q] == other_answers[q])
                score = (matches / len(common_questions)) * 100
                compatibility_scores[other_player] = round(score, 1)
    
    room['compatibility'][player_name] = compatibility_scores

@app.route('/next_question', methods=['POST'])
def next_question():
    if 'room_code' not in session:
        return jsonify({'error': 'Not in room'}), 400
    
    room_code = session['room_code']
    room = rooms[room_code]
    
    # Move to next question
    room['current_question'] += 1
    
    if room['current_question'] >= len(QUESTIONS):
        return jsonify({'finished': True})
    
    return jsonify({'next': True})

@app.route('/results')
def results():
    if 'room_code' not in session or 'player_name' not in session:
        return redirect('/join')
    
    room_code = session['room_code']
    player_name = session['player_name']
    
    if room_code not in rooms:
        return redirect('/join')
    
    room = rooms[room_code]
    
    nav_links = f'''
        <a href="/game">Game</a>
        <a href="/results">Results</a>
        <span class="player-welcome">Hello, {player_name}!</span>
    '''
    
    # Prepare results content
    content = f'''
    <div class="results-container">
        <div class="results-header">
            <h1>Game Results</h1>
            <p class="player-greeting">Hello, {player_name}! Here's how you matched with others.</p>
        </div>
    '''
    
    # Compatibility section
    compatibility = room['compatibility'].get(player_name, {})
    if compatibility:
        content += '''
        <div class="compatibility-section">
            <h2>💝 Compatibility Scores</h2>
            <div class="compatibility-grid">
        '''
        
        for other_player, score in compatibility.items():
            message = "Soulmate alert! 💕" if score >= 80 else "Great match! 😊" if score >= 60 else "Pretty compatible! 👍" if score >= 40 else "Interesting differences! 🤔"
            content += f'''
            <div class="compatibility-card">
                <div class="player-match">
                    <span class="player-name">{other_player}</span>
                    <span class="match-score">{score}%</span>
                </div>
                <div class="compatibility-bar">
                    <div class="compatibility-fill" style="width: {score}%"></div>
                </div>
                <div class="match-message">
                    {message}
                </div>
            </div>
            '''
        
        content += '''
            </div>
        </div>
        '''
    else:
        content += '''
        <div class="compatibility-section">
            <h2>💝 Compatibility Scores</h2>
            <p style="text-align: center; color: #666;">Play more questions with other players to see compatibility scores!</p>
        </div>
        '''
    
    # Detailed results
    content += '''
        <div class="detailed-results">
            <h2 style="text-align: center; color: white; margin-bottom: 2rem;">📊 Question by Question Results</h2>
            <div class="results-grid">
    '''
    
    for question in QUESTIONS:
        votes = room['votes'][question["id"]]
        total_votes = votes["votes1"] + votes["votes2"]
        
        if total_votes > 0:
            percent1 = (votes["votes1"] / total_votes) * 100
            percent2 = (votes["votes2"] / total_votes) * 100
        else:
            percent1 = percent2 = 0
        
        player_choice = room['player_answers'][player_name].get(question["id"])
        
        content += f'''
        <div class="result-card">
            <div class="result-category">{question['category']}</div>
            <h3>Would you rather...</h3>
            
            <div class="result-option {'player-choice' if player_choice == 'option1' else ''}">
                <div class="result-header">
                    <span class="option-text">{question['option1']}</span>
                    <span class="percentage">{round(percent1, 1)}%</span>
                </div>
                <div class="result-bar">
                    <div class="result-fill" style="width: {percent1}%"></div>
                </div>
                <p class="vote-count">{votes['votes1']} votes</p>
            </div>

            <div class="vs-text">VS</div>

            <div class="result-option {'player-choice' if player_choice == 'option2' else ''}">
                <div class="result-header">
                    <span class="option-text">{question['option2']}</span>
                    <span class="percentage">{round(percent2, 1)}%</span>
                </div>
                <div class="result-bar">
                    <div class="result-fill" style="width: {percent2}%"></div>
                </div>
                <p class="vote-count">{votes['votes2']} votes</p>
            </div>

            <div class="total-votes">
                Total votes: {total_votes}
        '''
        
        if player_choice:
            player_choice_text = question['option1'] if player_choice == 'option1' else question['option2']
            content += f''' • Your choice: <strong>{player_choice_text}</strong>'''
        
        content += '''
            </div>
        </div>
        '''
    
    content += '''
            </div>
        </div>

        <div class="actions" style="text-align: center;">
            <a href="/" class="back-btn">🏠 Play Again</a>
        </div>
    </div>
    '''
    
    return render_page("Results - This or That", content, nav_links)

if __name__ == '__main__':
    app.run(debug=True)