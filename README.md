# 🎬 AI Video Generator - InfiniteTalk

A beautiful, modern web application for AI-powered video generation using RunPod's serverless InfiniteTalk API. Create stunning talking head videos with synchronized lip movements and facial animations driven by audio input.

## ✨ Features

- **🎤 Audio-Driven Generation**: Generate talking head videos from image and audio input
- **🚀 Serverless Architecture**: Lightning-fast video generation using RunPod's serverless API
- **⏱️ Asynchronous Processing**: Long video generation with real-time status updates
- **🎬 Video Player**: Professional Video.js player with full controls
- **⚙️ Advanced Controls**: Customize video dimensions, steps, CFG, shift, FPS, and frame count
- **📱 Responsive Design**: Modern UI that works on all devices
- **🔒 Secure**: Environment-based credential management
- **🎵 Audio Support**: MP3, WAV, M4A, OGG, FLAC audio file support

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- RunPod account with serverless endpoint
- Basic knowledge of AI video generation

### Installation

1. **Clone or download the project**
   ```bash
   git clone <your-repo-url>
   cd serverless app
   ```

2. **Create and activate virtual environment (Recommended)**
   
   This helps avoid dependency conflicts with other Python projects:
   
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate it (Windows)
   venv\Scripts\activate
   
   # Activate it (Linux/Mac)
   source venv/bin/activate
   ```
   
   **Note**: If you prefer not to use a virtual environment, you can skip this step and install dependencies directly.

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example file
   copy .env.example .env
   ```
   
   Edit `.env` and add your RunPod serverless credentials:
   ```env
   # RunPod Serverless Configuration
   SERVERLESS_API_ID=your_serverless_api_id_here
   API_KEY=your_runpod_api_key_here
   
   # Optional: Flask Configuration
   FLASK_DEBUG=True
   FLASK_HOST=0.0.0.0
   FLASK_PORT=5000
   ```

5. **Create required directories**
   ```bash
   mkdir uploads outputs
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Open your browser**
   Navigate to `http://localhost:5000`

## 🔧 Environment Configuration

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `SERVERLESS_API_ID` | Your RunPod serverless endpoint ID | `2a32vm5bz2dywb` |
| `API_KEY` | Your RunPod API key | `rpa_XXXXX...` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_DEBUG` | Enable Flask debug mode | `True` |
| `FLASK_HOST` | Flask server host | `0.0.0.0` |
| `FLASK_PORT` | Flask server port | `5000` |

### Getting RunPod Credentials

1. **Create a RunPod Account**: Sign up at [runpod.io](https://runpod.io)
2. **Create Serverless Endpoint**: 
   - Go to Serverless → My Endpoints
   - Create a new endpoint with ComfyUI template
   - Copy your endpoint ID
3. **Get API Key**:
   - Go to Settings → API Keys
   - Create a new API key
   - Copy the key (starts with `rpa_`)

## 📖 Usage Guide

### Workflow

1. **Upload Image**:
   - Upload a portrait image (PNG, JPG, JPEG, GIF, BMP, WEBP)
   - Recommended: 480x832 or similar portrait aspect ratio
   - The image will be automatically scaled to your specified dimensions

2. **Upload Audio**:
   - Upload an audio file (MP3, WAV, M4A, OGG, FLAC)
   - The audio will drive the lip movements and facial animations
   - Longer audio = longer video generation time

3. **Enter Video Settings**:
   - **Width & Height**: Video dimensions (default: 480x832)
   - **Steps**: Number of diffusion steps (default: 6)
   - **CFG**: Classifier-free guidance scale (default: 1.0)
   - **Shift**: Sampling shift parameter (default: 11.0)
   - **FPS**: Frames per second (default: 25)
   - **Number of Frames**: Total frames to generate (default: 1000)

4. **Customize Prompts**:
   - **Prompt**: Describe the video you want to generate (e.g., "a man is talking")
   - **Negative Prompt**: Describe what to avoid
   - **Seed**: For reproducible results (leave empty for random)

5. **Generate**: Click "Generate Video" and wait for results (10+ minutes)

6. **View & Download**: Watch your video with synchronized audio and download as MP4

### Settings Guide

- **Width/Height (320-1024)**: Higher resolution = better quality, longer generation
  - Default: 480x832 (portrait aspect ratio works best for talking heads)
- **Steps (1-20)**: More steps = better quality, longer generation (default: 6)
- **CFG (0.5-5.0)**: Higher CFG = stronger prompt adherence (default: 1.0)
- **Shift (1-20)**: Controls sampling behavior (default: 11.0)
- **FPS (15-30)**: Higher FPS = smoother animation (default: 25)
- **Number of Frames (100-5000)**: More frames = longer video (default: 1000)
  - 1000 frames at 25 FPS = ~40 seconds of video
- **Seed**: Use the same seed with identical settings for reproducible results

### Pro Tips

- Use clear, high-quality portrait images for best results
- Audio quality matters - use clear, well-recorded audio files
- Start with default settings (480x832, 6 steps) for good quality/speed balance
- For longer videos, increase the number of frames accordingly
- The audio length determines the video duration (trim_to_audio is enabled)
- Use descriptive prompts that match the audio content
- Portrait aspect ratios (taller than wide) work best for talking head videos

## 🏗️ Project Structure

```
serverless app/
├── app.py                 # Flask backend with InfiniteTalk API integration
├── requirements.txt       # Python dependencies
├── .env                  # Your credentials (not in git)
├── .gitignore           # Git ignore rules
├── templates/
│   └── index.html       # Main web interface
├── static/
│   └── js/
│       └── app.js       # Frontend JavaScript with Video.js
├── uploads/             # Temporary image and audio files
└── outputs/             # Generated MP4 videos
```

## 🔧 Video Generation Customization

### InfiniteTalk Workflow

This app uses the InfiniteTalk workflow which includes:

- **WanVideo Model Loader**: Loads the base video generation model
- **LoRA Support**: Applies LoRA weights for enhanced quality
- **MultiTalk Model**: Handles audio-driven lip sync
- **CLIP Vision Encoding**: Processes the input image
- **Wav2Vec Embedding**: Converts audio to embeddings for lip sync
- **Video Combine**: Merges generated frames with audio into final MP4

### Workflow Parameters

The workflow supports these customizable parameters:

- **Image Scaling**: Automatically scales input image to specified dimensions
- **Frame Window Size**: 81 frames (fixed in workflow)
- **Motion Frame**: 25 (fixed in workflow)
- **Mode**: "infinitetalk" for audio-driven generation
- **VAE Decoding**: Converts latent space to video frames
- **Audio Sync**: Automatically trims video to audio length

### Video Format Support

- **MP4 (H.264)**: Primary output format with audio
- **Audio Formats**: MP3, WAV, M4A, OGG, FLAC input support
- **Image Formats**: PNG, JPG, JPEG, GIF, BMP, WEBP input support

### Customizing the Workflow

To modify the workflow:

1. **Update Model Files**: Change model names in `app.py` workflow nodes
2. **Adjust Parameters**: Modify steps, CFG, shift, and other generation parameters
3. **Change Dimensions**: Update width/height in the ImageScale node
4. **Modify Audio Processing**: Adjust num_frames, fps, and audio settings

### Testing Your Changes

1. Test in ComfyUI with InfiniteTalk workflow first
2. Export the workflow JSON
3. Update the workflow structure in `app.py`
4. Test with your image and audio files using the web interface
5. Check the browser console and server logs for any errors

## 🔍 Troubleshooting

### Common Issues

**"Missing required environment variables"**
- Check your `.env` file exists and has correct variable names
- Ensure no extra spaces around the `=` signs

**"API request failed"**
- Verify your RunPod serverless endpoint is running
- Check your API key is correct and has proper permissions
- Ensure your serverless endpoint has the required WAN API workflow

**"Video generation timeout"**
- This is normal for long video generation (10+ minutes)
- Use the manual job check feature to monitor progress
- Check RunPod dashboard for job status

**"No video found in response"**
- Check your workflow has a VHS_VideoCombine node
- Verify the workflow completes without errors
- Check the serverless logs in RunPod console
- Ensure both image and audio files were uploaded correctly

**"Video not displaying"**
- Check browser console for errors
- Ensure MP4 format is supported in your browser
- Try downloading the video file directly
- Verify the video file was generated successfully in the outputs folder

**"No audio file provided"**
- Make sure you upload both an image AND an audio file
- Check that the audio file format is supported (MP3, WAV, M4A, OGG, FLAC)
- Verify the audio file is not corrupted

**"Audio file is too large"**
- Maximum audio file size is 50MB
- Compress or trim your audio file if needed
- Consider using MP3 format for smaller file sizes

### Debug Mode

Enable debug mode in `.env`:
```env
FLASK_DEBUG=True
```

This will show detailed error messages and automatically reload the server when you make changes.

## 📦 Dependencies

- **Flask**: Web framework for the backend server
- **Flask-CORS**: Cross-origin resource sharing support
- **python-dotenv**: Environment variable management
- **requests**: HTTP client for RunPod API calls
- **Pillow**: Image processing library
- **Werkzeug**: WSGI utilities for Flask

All dependencies are listed in `requirements.txt` and can be installed with:
```bash
pip install -r requirements.txt
```

## 🔒 Security

- Environment variables keep credentials secure
- Image and audio files are validated and size-limited (10MB images, 50MB audio)
- Temporary files are stored locally and can be cleaned up manually
- No credentials are logged or exposed in the UI
- Asynchronous processing prevents server timeouts
- File type validation prevents malicious uploads

## 📄 License

This project is open source. Feel free to modify and distribute according to your needs.

## 🆘 Support

For issues:
1. Check the troubleshooting section above
2. Enable debug mode to see detailed error messages
3. Check your serverless endpoint logs in RunPod console
4. Verify your InfiniteTalk workflow works in ComfyUI directly first
5. Use the manual job check feature for long-running generations
6. Ensure both image and audio files are valid and not corrupted
7. Check that your RunPod endpoint has all required models installed

## 🎯 Key Differences from Standard I2V

This InfiniteTalk workflow differs from standard image-to-video:

- **Requires Audio**: Audio file is mandatory for lip sync generation
- **Audio-Driven**: Lip movements and facial animations are driven by audio
- **Longer Videos**: Supports up to 5000 frames (vs typical 81-200 frames)
- **Audio Sync**: Video is automatically trimmed to match audio length
- **Portrait Format**: Optimized for portrait aspect ratios (talking heads)
- **MultiTalk Model**: Uses specialized model for audio-visual synchronization 