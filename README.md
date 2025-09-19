# VLM Image Search - Deploy to Render

This is a Vision Language Model (VLM) image search application built with CLIP and Flask, designed to be deployed on Render.

## Features

- **AI-Powered Content Search**: Search images by content using OpenAI's CLIP model
- **Filename Search**: Traditional filename-based image search
- **Web Interface**: Beautiful, responsive web UI
- **Real-time Results**: Instant search results with similarity scores
- **Image Preview**: View found images directly in the browser

## Project Structure

```
PROJECT_INTEL/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── render.yaml           # Render deployment configuration
├── templates/
│   └── index.html        # Web interface
├── images/               # Directory for your images
│   ├── Banana.jpg
│   └── cat.jpg
└── README.md            # This file
```

## How to Deploy to Render

### Step 1: Prepare Your Repository

1. **Push to GitHub**: Upload your project to a GitHub repository
   ```bash
   git init
   git add .
   git commit -m "Initial VLM project setup"
   git branch -M main
   git remote add origin https://github.com/yourusername/your-repo-name.git
   git push -u origin main
   ```

### Step 2: Deploy on Render

1. **Sign up/Login**: Go to [render.com](https://render.com) and sign up or login

2. **Create New Web Service**:
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select your VLM project repository

3. **Configure Deployment**:
   - **Name**: `vlm-image-search` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Plan**: Choose "Starter" (free tier) or higher

4. **Environment Variables** (Optional):
   - `PYTHON_VERSION`: `3.11.0`

5. **Deploy**: Click "Create Web Service"

### Step 3: Add Your Images

1. **Upload Images**: Add your images to the `images/` directory in your repository
2. **Supported Formats**: `.jpg`, `.jpeg`, `.png`
3. **Commit and Push**: 
   ```bash
   git add images/
   git commit -m "Add images"
   git push
   ```

### Step 4: Access Your Application

Once deployed, Render will provide you with a URL like:
`https://vlm-image-search.onrender.com`

## Local Development

To run the application locally:

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**:
   ```bash
   python app.py
   ```

3. **Access**: Open `http://localhost:5000` in your browser

## API Endpoints

- `GET /` - Main web interface
- `POST /api/search` - Search for images
  - Body: `{"query": "search term", "type": "content|name"}`
- `GET /api/images` - List available images
- `GET /health` - Health check

## Usage

1. **Content Search**: Enter descriptive text (e.g., "a yellow fruit", "cute animal")
2. **Filename Search**: Enter exact or partial filename (e.g., "banana.jpg", "cat")
3. **View Results**: See matching images with similarity scores

## Troubleshooting

### Common Issues

1. **Model Loading Time**: The first request may take longer as the CLIP model loads
2. **Memory Usage**: CLIP model requires significant memory; consider upgrading Render plan if needed
3. **Image Upload**: Ensure images are in the `images/` directory and properly committed to git

### Render-Specific Notes

- **Cold Starts**: Free tier has cold starts; paid plans have better performance
- **Memory Limits**: Free tier has 512MB RAM; CLIP model needs ~1GB
- **Build Time**: First deployment may take 5-10 minutes due to model download

## Upgrading for Production

For production use, consider:

1. **Upgrade Render Plan**: Use "Starter" or higher for better performance
2. **Add Caching**: Implement Redis for model caching
3. **Image Storage**: Use cloud storage (AWS S3, etc.) for large image collections
4. **Load Balancing**: Use multiple instances for high traffic

## Support

If you encounter issues:

1. Check Render logs in the dashboard
2. Verify all dependencies are in `requirements.txt`
3. Ensure images are properly uploaded to the `images/` directory
4. Check that the Flask app starts successfully locally

## License

This project is open source and available under the MIT License.
