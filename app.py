from flask import Flask, render_template, jsonify, request, redirect, url_for # <-- Added request, redirect, url_for
import os
import json
from werkzeug.utils import secure_filename # <-- New import

app = Flask(__name__)

MEME_FOLDER = os.path.join('static', 'memes')
MEME_JSON = 'memes.json'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'} # <-- New variable

# Ensure the upload folder exists
os.makedirs(MEME_FOLDER, exist_ok=True)

# Helper function to check allowed file extensions
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def index_memes():
    memes = []
    for filename in os.listdir(MEME_FOLDER):
        if allowed_file(filename): # <-- Use allowed_file to filter
            # Check if meme already in JSON to preserve existing descriptions/tags
            existing_meme_data = {}
            try:
                with open(MEME_JSON, 'r') as f:
                    existing_memes = json.load(f)
                    for m in existing_memes:
                        if m['filename'] == filename:
                            existing_meme_data = m
                            break
            except (FileNotFoundError, json.JSONDecodeError):
                pass # No existing JSON or empty/invalid

            memes.append({
                'filename': filename,
                'path': f'memes/{filename}',
                'description': existing_meme_data.get('description', '$FWOG meme by @groowut: Community vibes! 🐸'), # Preserve existing or use default
                'tags': existing_meme_data.get('tags', ['fwog', 'solana', '@groowut', 'crypto', 'meme']) # Preserve existing or use default
            })
    with open(MEME_JSON, 'w') as f:
        json.dump(memes, f, indent=4)
    return memes

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/memes')
def get_memes():
    # Always re-index on request to get latest memes if new ones were added outside of /upload
    # For performance on a very busy site, you might want to optimize this.
    # For now, it ensures consistency.
    index_memes()
    with open(MEME_JSON, 'r') as f:
        memes = json.load(f)
    return jsonify(memes)

@app.route('/stats')
def get_stats():
    """Get statistics about the meme collection"""
    try:
        with open(MEME_JSON, 'r') as f:
            memes = json.load(f)

        # Collect tag frequencies
        tag_counts = {}
        for meme in memes:
            for tag in meme.get('tags', []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

        # Sort tags by frequency
        popular_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:10]

        stats = {
            'total_memes': len(memes),
            'total_tags': len(tag_counts),
            'popular_tags': [{'tag': tag, 'count': count} for tag, count in popular_tags]
        }
        return jsonify(stats)
    except (FileNotFoundError, json.JSONDecodeError):
        return jsonify({'total_memes': 0, 'total_tags': 0, 'popular_tags': []})

# New route for uploading memes
@app.route('/upload', methods=['POST'])
def upload_meme():
    # Check if request wants JSON response
    wants_json = request.headers.get('Accept') == 'application/json'

    if 'meme_image' not in request.files:
        if wants_json:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        return redirect(url_for('home'))

    file = request.files['meme_image']

    if file.filename == '':
        if wants_json:
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        return redirect(url_for('home'))

    if not allowed_file(file.filename):
        if wants_json:
            return jsonify({'success': False, 'error': 'Invalid file type. Allowed: png, jpg, jpeg, gif'}), 400
        return redirect(url_for('home'))

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file.save(os.path.join(MEME_FOLDER, filename))

        # Update memes index with the new meme's details
        description = request.form.get('description', '')
        tags_raw = request.form.get('tags', '')
        tags = [tag.strip() for tag in tags_raw.split(',') if tag.strip()]
        if not tags:
            tags = ['fwog', 'meme', 'community']

        # Reload existing memes, add new one, save
        try:
            with open(MEME_JSON, 'r') as f:
                memes = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            memes = []

        new_meme = {
            'filename': filename,
            'path': f'memes/{filename}',
            'description': description,
            'tags': tags,
        }
        memes.append(new_meme)

        with open(MEME_JSON, 'w') as f:
            json.dump(memes, f, indent=4)

        if wants_json:
            return jsonify({'success': True, 'meme': new_meme}), 200

    return redirect(url_for('home'))


if __name__ == '__main__':
    if not os.path.exists(MEME_JSON):
        index_memes()
    app.run(host='0.0.0.0', port=8080)
