from flask import Flask, render_template, request, jsonify, send_file
import torch
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
import os
import io
import base64
from werkzeug.utils import secure_filename
import logging

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for model (loaded once at startup)
model = None
processor = None

def load_model():
    """Load the CLIP model and processor"""
    global model, processor
    try:
        logger.info("Loading CLIP model...")
        model = CLIPModel.from_pretrained("openai/clip-vit-base-patch16")
        processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch16")
        logger.info("Model loaded successfully!")
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        raise e

def load_images(image_dir):
    """Load images from a directory"""
    images = []
    image_names = []
    if not os.path.exists(image_dir):
        logger.warning(f"Directory '{image_dir}' does not exist.")
        return images, image_names

    for filename in os.listdir(image_dir):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            img_path = os.path.join(image_dir, filename)
            try:
                img = Image.open(img_path).convert("RGB")
                images.append(img)
                image_names.append(filename)
            except Exception as e:
                logger.error(f"Error loading image {filename}: {e}")
    return images, image_names

def search_images_by_name(query, image_names, image_dir):
    """Search images by filename"""
    query = query.strip().lower()
    image_names_lower = [name.lower() for name in image_names]

    if query in image_names_lower:
        index = image_names_lower.index(query)
        return os.path.join(image_dir, image_names[index])
    return None

def search_images_by_content(query, images, image_names, image_dir):
    """Search images by content using CLIP"""
    try:
        # Process the text query
        text_inputs = processor(text=[query], return_tensors="pt", padding=True)
        
        # Process all images
        image_inputs = processor(images=images, return_tensors="pt")
        
        # Get embeddings
        with torch.no_grad():
            text_features = model.get_text_features(**text_inputs)
            image_features = model.get_image_features(**image_inputs)
            
            # Normalize features
            text_features = text_features / text_features.norm(dim=-1, keepdim=True)
            image_features = image_features / image_features.norm(dim=-1, keepdim=True)
            
            # Compute similarity
            similarity = torch.matmul(text_features, image_features.T)
            
            # Get the most similar image
            best_match_idx = similarity.argmax().item()
            similarity_score = similarity[0, best_match_idx].item()
            
            if similarity_score > 0.2:  # Threshold for relevance
                return os.path.join(image_dir, image_names[best_match_idx]), similarity_score
            else:
                return None, similarity_score
                
    except Exception as e:
        logger.error(f"Error in content search: {e}")
        return None, 0

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def search():
    """API endpoint for image search"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        search_type = data.get('type', 'name')  # 'name' or 'content'
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Load images from the images directory
        image_dir = 'images'
        images, image_names = load_images(image_dir)
        
        if not images:
            return jsonify({'error': 'No images found in the directory'}), 404
        
        result = None
        similarity_score = 0
        
        if search_type == 'name':
            result = search_images_by_name(query, image_names, image_dir)
        else:  # content search
            result, similarity_score = search_images_by_content(query, images, image_names, image_dir)
        
        if result and os.path.exists(result):
            # Convert image to base64 for web display
            with open(result, 'rb') as img_file:
                img_data = base64.b64encode(img_file.read()).decode('utf-8')
                img_ext = os.path.splitext(result)[1].lower()
                img_mime = f'image/{img_ext[1:]}'
                img_base64 = f'data:{img_mime};base64,{img_data}'
            
            return jsonify({
                'success': True,
                'image_path': result,
                'image_data': img_base64,
                'similarity_score': similarity_score,
                'search_type': search_type
            })
        else:
            return jsonify({
                'success': False,
                'message': 'No matching image found',
                'similarity_score': similarity_score
            })
            
    except Exception as e:
        logger.error(f"Error in search API: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/images')
def list_images():
    """API endpoint to list available images"""
    try:
        image_dir = 'images'
        images, image_names = load_images(image_dir)
        
        return jsonify({
            'success': True,
            'images': image_names,
            'count': len(image_names)
        })
    except Exception as e:
        logger.error(f"Error listing images: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'model_loaded': model is not None})

if __name__ == '__main__':
    # Create images directory if it doesn't exist
    os.makedirs('images', exist_ok=True)
    
    # Load the model
    load_model()
    
    # Run the app
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
