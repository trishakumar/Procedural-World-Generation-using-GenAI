# app.py
import os
import random
import json
import logging
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

# --- CUSTOM MODEL IMPORTS ---
import pickle
import numpy as np
from sklearn.preprocessing import LabelEncoder
# ----------------------------

# Try to import modern OpenAI SDK
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except Exception:
    OPENAI_AVAILABLE = False

# Load environment variables from .env
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Basic logging setup
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
# Reduce werkzeug HTTP request noise if desired
logging.getLogger('werkzeug').setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder="static", static_url_path="/static")

# Initialize OpenAI client globally if available
client = None
if OPENAI_API_KEY and OPENAI_AVAILABLE:
    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        logger.info("OpenAI client initialized with API Key.")
    except Exception as e:
        logger.error(f"Failed to initialize OpenAI client: {e}")
        client = None
else:
    logger.warning("OpenAI SDK or API Key is missing. AI generation will use fallbacks.")

# --- CUSTOM MODEL LOADING ---
CUSTOM_MODEL = None
LABEL_ENCODER = None
try:
    with open('asset_difficulty_model.pkl', 'rb') as f:
        CUSTOM_MODEL = pickle.load(f)
    with open('rarity_label_encoder.pkl', 'rb') as f:
        LABEL_ENCODER = pickle.load(f)
    logger.info("Custom Scikit-learn model loaded successfully.")
except FileNotFoundError:
    logger.warning("Custom ML model files not found. Run train_model.py first.")
except Exception as e:
    logger.error(f"Error loading custom ML model: {e}")
# ----------------------------

# --- CORS headers (simple) ---
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

# Serve static index
@app.route('/')
def serve_index():
    return send_from_directory('static', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)

@app.route('/favicon.ico')
def favicon():
    return send_from_directory('static', 'favicon.ico')

# -------------------------
# Fallback (random) generators 
# -------------------------
def fallback_generate_asset(theme, size):
    if theme == 'fantasy':
        asset_types = ['Sword', 'Shield', 'Potion', 'Amulet', 'Staff', 'Bow', 'Armor']
        prefixes = ['Ancient', 'Enchanted', 'Divine', 'Mystic', 'Cursed', 'Heroic', 'Dragon']
        suffixes = ['Power', 'Wisdom', 'Flames', 'Light', 'Shadows', 'Justice', 'Destruction']
        properties = ['Strength', 'Intelligence', 'Agility', 'Defense', 'Magic', 'Health', 'Mana']
    elif theme == 'sci-fi':
        asset_types = ['Blaster', 'Armor', 'Implant', 'Device', 'Tool', 'Grenade', 'Drone']
        prefixes = ['Advanced', 'Quantum', 'Neural', 'Plasma', 'Cyber', 'Nano', 'Energy']
        suffixes = ['Accuracy', 'Efficiency', 'Power', 'Speed', 'Control', 'Defense', 'Attack']
        properties = ['Attack', 'Defense', 'Speed', 'Energy', 'Tech', 'Systems', 'Processing']
    else:
        asset_types = ['Sword', 'Shield', 'Potion', 'Amulet', 'Staff']
        prefixes = ['Ancient', 'Enchanted', 'Divine']
        suffixes = ['Power', 'Wisdom', 'Flames']
        properties = ['Strength', 'Health', 'Mana']

    value_mods = {'small': 100, 'medium': 500, 'large': 1000}
    base_value = value_mods.get(size, 500)

    asset_type = random.choice(asset_types)
    prefix = random.choice(prefixes)
    suffix = random.choice(suffixes)
    property_ = random.choice(properties)
    value = base_value + random.randint(0, 200)
    bonus = random.randint(5, 15)

    return {
        'name': f"{prefix} {asset_type} of {suffix}",
        'type': asset_type,
        'value': value,
        'property': property_,
        'bonus': bonus,
        'theme': theme,
        'rarity': size
    }

def fallback_generate_quest(theme, size):
    if theme == 'fantasy':
        types = ['Retrieve', 'Defeat', 'Explore', 'Escort', 'Deliver']
        locations = ['Dark Forest', 'Dragon Mountain', 'Ancient Ruins', 'Enchanted Lake', 'Haunted Castle']
        rewards = ['500 gold', 'rare weapon', 'magic potion', 'enchanted armor', 'unique spell']
    else:
        types = ['Secure', 'Investigate', 'Rescue', 'Collect', 'Transport']
        locations = ['Outpost', 'Research Lab', 'Ruined City', 'Orbital Station', 'Hidden Vault']
        rewards = ['credits', 'upgrade module', 'rare component', 'data shard']

    title = random.choice(types) + " Quest"
    location = random.choice(locations)
    reward = random.choice(rewards)
    difficulty = random.choice(['Easy','Medium','Hard'])
    description = f"A procedurally generated {theme} quest: {title.lower()} at {location.lower()}."

    return {
        'title': title,
        'objective': f"{title.split()[0]} the objective",
        'location': location,
        'reward': reward,
        'difficulty': difficulty,
        'description': description
    }

def fallback_generate_map(theme, size):
    terrains = ['grass', 'water', 'mountain', 'forest', 'town']
    grid_sizes = {'small': 16, 'medium': 25, 'large': 36}
    num_cells = grid_sizes.get(size, 25)
    return [random.choice(terrains) for _ in range(num_cells)]

# -------------------------
# AI-powered generators (MODERN OpenAI calls)
# -------------------------
def ai_generate_asset(theme, size):
    if client is None:
        raise RuntimeError("OpenAI client not initialized.")

    prompt = (
        f"Generate one game asset as JSON with keys: name, type, value (int), property (short string), "
        f"bonus (int), theme, rarity.\nTheme: {theme}\nRarity/size: {size}\nReturn only the JSON object."
    )

    resp = client.chat.completions.create(
        model="gpt-3.5-turbo-1106",
        messages=[
            {"role": "system", "content": "You are a helpful generator that outputs EXACT JSON for game assets."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=200,
        temperature=0.8,
        response_format={"type": "json_object"}
    )

    text = resp.choices[0].message.content.strip()
    return json.loads(text)

def ai_generate_quest(theme, size):
    if client is None:
        raise RuntimeError("OpenAI client not initialized.")

    prompt = (
        f"Generate a QUEST as a JSON object with keys: title, objective, location, reward, difficulty, description.\n"
        f"Theme: {theme}\nSize: {size}\nReturn only valid JSON."
    )
    resp = client.chat.completions.create(
        model="gpt-3.5-turbo-1106",
        messages=[
            {"role": "system", "content": "You are a concise quest generator that only outputs JSON."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=300,
        temperature=0.8,
        response_format={"type": "json_object"}
    )
    text = resp.choices[0].message.content.strip()
    return json.loads(text)

def ai_generate_map(theme, size):
    if client is None:
        raise RuntimeError("OpenAI client not initialized.")

    prompt = (
        f"Return a JSON array of terrain tokens for a map. Terrain tokens should be one of: grass, water, mountain, forest, town.\n"
        f"Theme: {theme}, size: {size}. Return only a JSON array, length appropriate to the size (small=16, medium=25, large=36)."
    )
    resp = client.chat.completions.create(
        model="gpt-3.5-turbo-1106",
        messages=[
            {"role": "system", "content": "You are a map generator that returns only a JSON array of terrain tokens."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=300,
        temperature=0.6,
        response_format={"type": "json_object"}
    )
    
    text = resp.choices[0].message.content.strip()
    
    # Attempt to parse as a simple list, or a list inside a dict
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        data = json.loads(text)
        for key in data:
            if isinstance(data[key], list):
                return data[key]
        raise ValueError("Could not extract map list from AI response.")


# -------------------------
# API endpoints 
# -------------------------
@app.route('/api/generate-map', methods=['POST','OPTIONS'])
def generate_map():
    if request.method == 'OPTIONS':
        return jsonify({}), 200
        
    print("--- ROUTE HIT: generate-map ---") 
    
    data = request.get_json(silent=True) or {}
    theme = data.get('theme','fantasy')
    size = data.get('size','medium')

    source = "fallback"
    try:
        if client:
            map_data = ai_generate_map(theme, size)
            source = "ai"
            logger.info("ai: generated map")
        else:
            raise RuntimeError("AI not available or client failed initialization")
    except Exception as e:
        logger.warning("AI map generation failed: %s. Using fallback.", str(e))
        map_data = fallback_generate_map(theme, size)

    return jsonify({'map': map_data, 'theme': theme, 'size': size, 'source': source, 'status':'success'})

@app.route('/api/generate-quest', methods=['POST','OPTIONS'])
def generate_quest():
    if request.method == 'OPTIONS':
        return jsonify({}), 200
        
    print("--- ROUTE HIT: generate-quest ---")
    
    data = request.get_json(silent=True) or {}
    theme = data.get('theme','fantasy')
    size = data.get('size','medium')

    source = "fallback"
    try:
        if client:
            quest = ai_generate_quest(theme, size)
            source = "ai"
            logger.info("ai: generated quest")
        else:
            raise RuntimeError("AI not available or client failed initialization")
    except Exception as e:
        logger.warning("AI quest generation failed: %s. Using fallback.", str(e))
        quest = fallback_generate_quest(theme, size)

    quest['source'] = source
    return jsonify(quest)

@app.route('/api/generate-asset', methods=['POST','OPTIONS'])
def generate_asset():
    if request.method == 'OPTIONS':
        return jsonify({}), 200
        
    print("--- ROUTE HIT: generate-asset ---")
    
    data = request.get_json(silent=True) or {}
    theme = data.get('theme','fantasy')
    size = data.get('size','medium')

    source = "fallback"
    try:
        if client:
            asset = ai_generate_asset(theme, size)
            source = "ai"
            logger.info("ai: generated asset")
        else:
            raise RuntimeError("AI not available or client failed initialization")
    except Exception as e:
        logger.warning("AI asset generation failed: %s. Using fallback.", str(e))
        asset = fallback_generate_asset(theme, size)

    # --- CUSTOM ML PREDICTION STEP ---
    if CUSTOM_MODEL and 'value' in asset and 'bonus' in asset:
        try:
            # Prepare features for the small custom model
            features = np.array([[asset['value'], asset['bonus']]])
            # Predict the encoded rarity
            predicted_rarity_encoded = CUSTOM_MODEL.predict(features)[0]
            # Decode the rarity label
            predicted_rarity = LABEL_ENCODER.inverse_transform([predicted_rarity_encoded])[0]
            
            # Override the rarity provided by the LLM/Fallback with the prediction
            asset['rarity'] = predicted_rarity
            asset['prediction_source'] = 'Custom_ML'
            logger.info(f"Custom ML model predicted rarity: {predicted_rarity}")
        except Exception as e:
            logger.warning(f"Custom ML prediction failed: {e}")
            asset['prediction_source'] = 'Custom_ML_Failed'
    # ---------------------------------
    
    asset['source'] = source
    return jsonify(asset)

if __name__ == '__main__':
    logger.info("Starting Flask server (production mode).")
    app.run(debug=False, use_reloader=False, host='0.0.0.0', port=5000)