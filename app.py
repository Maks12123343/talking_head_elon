from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import os
import base64
import uuid
import time
import requests
import json
from dotenv import load_dotenv
from PIL import Image
import io
import subprocess

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure upload and output folders
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

# Load serverless configuration from environment
SERVERLESS_API_ID = os.getenv('SERVERLESS_API_ID')
API_KEY = os.getenv('API_KEY')

if not all([SERVERLESS_API_ID, API_KEY]):
    raise ValueError("Missing required environment variables. Please check your .env file for SERVERLESS_API_ID and API_KEY.")

# RunPod Serverless API endpoint
SERVERLESS_URL = f"https://api.runpod.ai/v2/{SERVERLESS_API_ID}/runsync"

print(f"🚀 Using RunPod Serverless API: {SERVERLESS_URL}")
print(f"🔑 API Key: {'*' * (len(API_KEY) - 4) + API_KEY[-4:] if len(API_KEY) > 4 else '****'}")

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp', 'mp4', 'mov', 'avi', 'webm'}

def allowed_audio_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'mp3', 'wav', 'm4a', 'ogg', 'flac'}

def audio_to_base64(audio_path):
    """Convert audio file to base64 string"""
    with open(audio_path, 'rb') as audio_file:
        return base64.b64encode(audio_file.read()).decode('utf-8')

def image_to_base64(image_path):
    """Convert image file to base64 string"""
    with open(image_path, 'rb') as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def base64_to_video(base64_data, output_path):
    """Convert base64 data to video file directly"""
    try:
        # Decode base64 to binary
        video_data = base64.b64decode(base64_data)
        
        # Write to video file
        with open(output_path, 'wb') as f:
            f.write(video_data)
        
        print(f"✅ Video saved successfully: {output_path}")
        return True
    except Exception as e:
        print(f"Error converting base64 to video: {e}")
        return False

def save_base64_image(base64_string, filename):
    """Save base64 image to outputs folder"""
    try:
        # Remove data URL prefix if present
        if base64_string.startswith('data:image'):
            base64_string = base64_string.split(',')[1]
        
        image_data = base64.b64decode(base64_string)
        output_path = os.path.join(OUTPUT_FOLDER, filename)
        
        with open(output_path, 'wb') as f:
            f.write(image_data)
        
        return output_path
    except Exception as e:
        print(f"Error saving image: {e}")
        return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate_video():
    try:
        # Get parameters from form
        prompt = request.form.get('prompt', 'a man is talking')
        negative_prompt = request.form.get('negative_prompt', 'bright tones, overexposed, static, blurred details, subtitles, style, works, paintings, images, static, overall gray, worst quality, low quality, JPEG compression residue, ugly, incomplete, extra fingers, poorly drawn hands, poorly drawn faces, deformed, disfigured, misshapen limbs, fused fingers, still picture, messy background, three legs, many people in the background, walking backwards')
        width = int(request.form.get('width', 480))
        height = int(request.form.get('height', 832))
        steps = int(request.form.get('steps', 6))
        cfg = float(request.form.get('cfg', 1.0))
        shift = float(request.form.get('shift', 11.0))
        fps = int(request.form.get('fps', 25))
        seed = int(request.form.get('seed', -1))
        num_frames = int(request.form.get('num_frames', 1000))
        
        # Get uploaded image
        image_file = request.files.get('image')
        if not image_file or image_file.filename == '':
            return jsonify({'error': 'No image file provided'}), 400
        
        # Check if file is allowed
        if not allowed_file(image_file.filename):
            return jsonify({'error': 'Invalid file type. Please upload PNG, JPG, JPEG, GIF, BMP, or WEBP'}), 400
        
        # Get uploaded audio
        audio_file = request.files.get('audio')
        if not audio_file or audio_file.filename == '':
            return jsonify({'error': 'No audio file provided'}), 400
        
        # Check if audio file is allowed
        if not allowed_audio_file(audio_file.filename):
            return jsonify({'error': 'Invalid audio file type. Please upload MP3, WAV, M4A, OGG, or FLAC'}), 400
        
        # Generate random seed if not provided
        if seed == -1:
            seed = int(time.time() * 1000) % (2**32)
        
        # Create task ID
        task_id = f"task_{int(time.time() * 1000)}"
        
        # Save uploaded image and convert to base64
        image_filename = f"{task_id}_input.png"
        image_path = os.path.join(UPLOAD_FOLDER, image_filename)
        image_file.save(image_path)
        
        # Convert image to base64
        image_base64 = image_to_base64(image_path)
        
        # Save uploaded audio and convert to base64
        audio_filename = f"{task_id}_audio.mp3"
        audio_path = os.path.join(UPLOAD_FOLDER, audio_filename)
        audio_file.save(audio_path)
        
        # Convert audio to base64
        audio_base64 = audio_to_base64(audio_path)
        
        # Create serverless payload using InfiniteTalk workflow
        payload = {
            "input": {
                "workflow": {
                    "5": {
                        "inputs": {
                            "model": "wan2.1-i2v-14b-480p-Q4_0.gguf",
                            "base_precision": "fp16_fast",
                            "quantization": "disabled",
                            "load_device": "offload_device",
                            "attention_mode": "sdpa",
                            "rms_norm_function": "default",
                            "lora": ["6", 0],
                            "multitalk_model": ["7", 0]
                        },
                        "class_type": "WanVideoModelLoader",
                        "_meta": {
                            "title": "WanVideo Model Loader"
                        }
                    },
                    "6": {
                        "inputs": {
                            "lora": "lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors",
                            "strength": 1,
                            "low_mem_load": False,
                            "merge_loras": False
                        },
                        "class_type": "WanVideoLoraSelect",
                        "_meta": {
                            "title": "WanVideo Lora Select"
                        }
                    },
                    "7": {
                        "inputs": {
                            "model": "Wan2_1-InfiniteTalk_Single_Q8.gguf"
                        },
                        "class_type": "MultiTalkModelLoader",
                        "_meta": {
                            "title": "Multi/InfiniteTalk Model Loader"
                        }
                    },
                    "10": {
                        "inputs": {
                            "clip_name": "clip_vision_h.safetensors"
                        },
                        "class_type": "CLIPVisionLoader",
                        "_meta": {
                            "title": "Load CLIP Vision"
                        }
                    },
                    "11": {
                        "inputs": {
                            "strength_1": 1,
                            "strength_2": 1,
                            "crop": "center",
                            "combine_embeds": "average",
                            "force_offload": True,
                            "tiles": 0,
                            "ratio": 0.5,
                            "clip_vision": ["10", 0],
                            "image_1": ["14", 0]
                        },
                        "class_type": "WanVideoClipVisionEncode",
                        "_meta": {
                            "title": "WanVideo ClipVision Encode"
                        }
                    },
                    "12": {
                        "inputs": {
                            "image": "Inifinte Talk Input Man.jpg"
                        },
                        "class_type": "LoadImage",
                        "_meta": {
                            "title": "Load Image"
                        }
                    },
                    "13": {
                        "inputs": {
                            "width": ["15", 0],
                            "height": ["15", 1],
                            "frame_window_size": 81,
                            "motion_frame": 25,
                            "force_offload": False,
                            "colormatch": "disabled",
                            "tiled_vae": False,
                            "mode": "infinitetalk",
                            "output_path": "",
                            "vae": ["22", 0],
                            "start_image": ["14", 0],
                            "clip_embeds": ["11", 0]
                        },
                        "class_type": "WanVideoImageToVideoMultiTalk",
                        "_meta": {
                            "title": "WanVideo Long I2V Multi/InfiniteTalk"
                        }
                    },
                    "14": {
                        "inputs": {
                            "upscale_method": "lanczos",
                            "width": width,
                            "height": height,
                            "crop": "disabled",
                            "image": ["12", 0]
                        },
                        "class_type": "ImageScale",
                        "_meta": {
                            "title": "Upscale Image"
                        }
                    },
                    "15": {
                        "inputs": {
                            "image": ["14", 0]
                        },
                        "class_type": "GetImageSize",
                        "_meta": {
                            "title": "Get Image Size"
                        }
                    },
                    "16": {
                        "inputs": {
                            "steps": steps,
                            "cfg": cfg,
                            "shift": shift,
                            "seed": seed,
                            "force_offload": True,
                            "scheduler": "dpm++_sde",
                            "riflex_freq_index": 0,
                            "denoise_strength": 1,
                            "batched_cfg": False,
                            "rope_function": "comfy",
                            "start_step": 0,
                            "end_step": -1,
                            "add_noise_to_samples": True,
                            "model": ["5", 0],
                            "image_embeds": ["13", 0],
                            "text_embeds": ["17", 0],
                            "multitalk_embeds": ["18", 0]
                        },
                        "class_type": "WanVideoSampler",
                        "_meta": {
                            "title": "WanVideo Sampler"
                        }
                    },
                    "17": {
                        "inputs": {
                            "model_name": "umt5-xxl-enc-bf16.safetensors",
                            "precision": "bf16",
                            "positive_prompt": prompt,
                            "negative_prompt": negative_prompt,
                            "quantization": "disabled",
                            "use_disk_cache": False,
                            "device": "gpu"
                        },
                        "class_type": "WanVideoTextEncodeCached",
                        "_meta": {
                            "title": "WanVideo TextEncode Cached"
                        }
                    },
                    "18": {
                        "inputs": {
                            "normalize_loudness": True,
                            "num_frames": num_frames,
                            "fps": fps,
                            "audio_scale": 1,
                            "audio_cfg_scale": 1,
                            "multi_audio_type": "para",
                            "wav2vec_model": ["28", 0],
                            "audio_1": ["19", 0]
                        },
                        "class_type": "MultiTalkWav2VecEmbeds",
                        "_meta": {
                            "title": "Multi/InfiniteTalk Wav2vec2 Embeds"
                        }
                    },
                    "19": {
                        "inputs": {
                            "audio": "man voice 1.mp3",
                            "audioUI": ""
                        },
                        "class_type": "LoadAudio",
                        "_meta": {
                            "title": "LoadAudio"
                        }
                    },
                    "21": {
                        "inputs": {
                            "enable_vae_tiling": False,
                            "tile_x": 272,
                            "tile_y": 272,
                            "tile_stride_x": 144,
                            "tile_stride_y": 128,
                            "normalization": "default",
                            "vae": ["22", 0],
                            "samples": ["16", 0]
                        },
                        "class_type": "WanVideoDecode",
                        "_meta": {
                            "title": "WanVideo Decode"
                        }
                    },
                    "22": {
                        "inputs": {
                            "model_name": "wan_2.1_vae.safetensors",
                            "precision": "bf16"
                        },
                        "class_type": "WanVideoVAELoader",
                        "_meta": {
                            "title": "WanVideo VAE Loader"
                        }
                    },
                    "23": {
                        "inputs": {
                            "frame_rate": fps,
                            "loop_count": 0,
                            "filename_prefix": "Video",
                            "format": "video/h264-mp4",
                            "pix_fmt": "yuv420p",
                            "crf": 19,
                            "save_metadata": True,
                            "trim_to_audio": True,
                            "pingpong": False,
                            "save_output": True,
                            "images": ["21", 0],
                            "audio": ["18", 1]
                        },
                        "class_type": "VHS_VideoCombine",
                        "_meta": {
                            "title": "Video Combine 🎥🅥🅗🅢"
                        }
                    },
                    "28": {
                        "inputs": {
                            "model": "wav2vec2-chinese-base_fp16.safetensors",
                            "base_precision": "fp16",
                            "load_device": "main_device"
                        },
                        "class_type": "Wav2VecModelLoader",
                        "_meta": {
                            "title": "Wav2vec2 Model Loader"
                        }
                    }
                },
                "images": [
                    {
                        "name": "Inifinte Talk Input Man.jpg",
                        "image": f"data:image/png;base64,{image_base64}"
                    }
                ],
                "audio": [
                    {
                        "name": "man voice 1.mp3",
                        "audio": f"data:audio/mpeg;base64,{audio_base64}"
                    }
                ]
            }
        }
        
        # Headers for serverless API
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }
        
        print(f"🎬 Starting InfiniteTalk video generation with task ID: {task_id}")
        print(f"📝 Prompt: {prompt}")
        print(f"🎯 Width: {width}, Height: {height}, Steps: {steps}, CFG: {cfg}, Shift: {shift}, FPS: {fps}, Seed: {seed}")
        print(f"🎵 Audio file: {audio_filename}")
        
        # Send request to serverless API to start generation (async)
        print(f"🚀 Starting video generation request...")
        try:
            # Use async endpoint instead of runsync for long video generation
            async_url = f"https://api.runpod.ai/v2/{SERVERLESS_API_ID}/run"
            response = requests.post(async_url, headers=headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                print(f"📥 Received initial response: {result}")
                
                # Async API returns job ID directly
                job_id = result.get('id')
                if job_id:
                    print(f"🔄 Job started with ID: {job_id}")
                    return jsonify({
                        'status': 'processing',
                        'task_id': task_id,
                        'job_id': job_id,
                        'message': 'Video generation started. This may take 10+ minutes. Please wait...'
                    })
                else:
                    return jsonify({'error': 'No job ID received from RunPod'}), 500
            else:
                error_msg = f"API request failed with status {response.status_code}: {response.text}"
                print(f"❌ API Error: {error_msg}")
                return jsonify({'error': error_msg}), 500
                
        except requests.exceptions.Timeout:
            print("⏰ Request timed out - this shouldn't happen with async API")
            return jsonify({'error': 'Request timed out. Please try again.'}), 500
        
    except Exception as e:
        print(f"❌ Error in generate_video: {str(e)}")
        return jsonify({'error': f'Internal server error: {str(e)}'})

def _handle_completed_generation(result, task_id):
    """Handle completed generation result"""
    output_data = result.get('output')
    
    print(f"🔍 Processing output data: {type(output_data)}")
    
    if output_data:
        # RunPod returns the base64 data directly in 'output' for video generation
        video_data = None
        
        if isinstance(output_data, str):
            # Direct base64 string
            video_data = output_data
            print(f"📦 Found direct base64 string, length: {len(video_data)}")
        elif isinstance(output_data, dict):
            # Look for base64 data in common keys
            for key in ['images', 'video', 'data', 'output']:
                if key in output_data:
                    data = output_data[key]
                    if isinstance(data, str) and len(data) > 1000:
                        video_data = data
                        print(f"📦 Found base64 in key '{key}', length: {len(video_data)}")
                        break
                    elif isinstance(data, list) and len(data) > 0:
                        # Check if it's a list of strings (base64 data)
                        if isinstance(data[0], str) and len(data[0]) > 1000:
                            video_data = data[0]
                            print(f"📦 Found base64 in list '{key}', length: {len(video_data)}")
                            break
                        # Check if it's a list of dicts with base64 data
                        elif isinstance(data[0], dict) and 'data' in data[0]:
                            video_data = data[0]['data']
                            print(f"📦 Found base64 in dict list '{key}', length: {len(video_data)}")
                            break
        
        if video_data and isinstance(video_data, str):
            # Convert base64 to video file directly
            output_filename = f"{task_id}_output.mp4"
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            
            print(f"🎬 Converting base64 to video: {output_filename}")
            if base64_to_video(video_data, output_path):
                print(f"✅ Video generation completed: {output_filename}")
                return jsonify({
                    'status': 'completed',
                    'task_id': task_id,
                    'video_url': f'/outputs/{output_filename}',
                    'message': 'Video generated successfully!'
                })
            else:
                return jsonify({'error': 'Failed to convert base64 to video file'}), 500
        else:
            print(f"❌ No valid video data found. Output keys: {list(output_data.keys()) if isinstance(output_data, dict) else 'Not a dict'}")
            return jsonify({'error': 'Could not find valid video data in response'}), 500
    else:
        return jsonify({'error': 'No output data found in response'}), 500

@app.route('/api/status/<job_id>', methods=['GET'])
def check_job_status(job_id):
    """Check the status of a RunPod job"""
    try:
        # Poll the RunPod API for job status
        status_url = f"https://api.runpod.ai/v2/{SERVERLESS_API_ID}/status/{job_id}"
        headers = {
            "Authorization": f"Bearer {API_KEY}"
        }
        
        response = requests.get(status_url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            status = result.get('status')
            
            print(f"📊 Job {job_id} status: {status}")
            print(f"📋 Full response: {result}")
            
            if status == 'COMPLETED':
                # Get the output - RunPod returns the actual data in 'output'
                output_data = result.get('output')
                if output_data:
                    print(f"📦 Output data type: {type(output_data)}")
                    print(f"📦 Output keys: {list(output_data.keys()) if isinstance(output_data, dict) else 'Not a dict'}")
                    
                    # Extract task_id from the job or use a default
                    task_id = f"job_{job_id}"
                    return _handle_completed_generation(result, task_id)
                else:
                    return jsonify({'error': 'No output data found'}), 500
            elif status == 'FAILED':
                error_msg = result.get('error', 'Job failed')
                print(f"❌ Job failed: {error_msg}")
                return jsonify({'error': f'Job failed: {error_msg}'}), 500
            elif status in ['IN_QUEUE', 'IN_PROGRESS']:
                return jsonify({
                    'status': 'processing',
                    'job_id': job_id,
                    'message': 'Video generation in progress...'
                })
            else:
                return jsonify({
                    'status': 'unknown',
                    'job_id': job_id,
                    'message': f'Unknown status: {status}'
                })
        else:
            error_msg = f"Status check failed with status {response.status_code}: {response.text}"
            print(f"❌ Status check error: {error_msg}")
            return jsonify({'error': error_msg}), 500
            
    except Exception as e:
        print(f"❌ Error checking job status: {str(e)}")
        return jsonify({'error': f'Error checking job status: {str(e)}'}), 500

@app.route('/outputs/<filename>')
def serve_output(filename):
    return send_from_directory(app.config['OUTPUT_FOLDER'], filename)

if __name__ == '__main__':
    debug = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    print(f"🌐 Starting Flask server on {host}:{port}")
    app.run(debug=debug, host=host, port=port) 